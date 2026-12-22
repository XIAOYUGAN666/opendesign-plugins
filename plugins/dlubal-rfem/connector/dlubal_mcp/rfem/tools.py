"""RFEM MCP tools."""

import hashlib
import json
import logging
import math
import platform
import time
import uuid
from contextlib import contextmanager, nullcontext
from pathlib import Path
from typing import Annotated

from fastmcp import FastMCP
from fastmcp.tools.tool import ToolResult
from mcp.types import TextContent
from pydantic import Field

from dlubal_mcp.core import rpc_deadline
from dlubal_mcp.core.off_loop import off_event_loop
from dlubal_mcp.core.product_execution import execution_response
from dlubal_mcp.core.sandbox import compile_script, run_compiled_script, script_builtins
from dlubal_mcp.rfem.config import ManagedRFEMConfig
from dlubal_mcp.rfem.diagnostics import diagnostic, public_text
from dlubal_mcp.rfem.execution import ExecutionManager, default_state_path, fingerprint
from dlubal_mcp.rfem.model_binding import (
    BoundApplication,
    bound_connection,
    canonical_guid,
)
from dlubal_mcp.rfem.results import ResultKind, RFEMResultResponse, read_results
from dlubal_mcp.rfem.session import RFEMSession

logger = logging.getLogger("dlubal_mcp.rfem")


_ORIENTATION_PREAMBLE = """\
def refresh_orientation():
    global z_up, gravity_sign
    try:
        orientation = app.get_base_data().general_settings.global_axes_orientation
        axes = rfem.BaseData.GeneralSettings
        if orientation not in (axes.GLOBAL_AXES_ORIENTATION_ZUP, axes.GLOBAL_AXES_ORIENTATION_ZDOWN):
            raise ValueError("Unknown orientation")
        z_up = orientation == axes.GLOBAL_AXES_ORIENTATION_ZUP
    except Exception:
        z_up = gravity_sign = None
        print("[Z-axis unavailable. Verify the model and call refresh_orientation().]")
        return
    gravity_sign = -1 if z_up else 1
    print("[Z-axis: " + ("UP" if z_up else "DOWN") + ", gravity_sign=" + str(gravity_sign) + "]")

def z(height):
    if z_up is None:
        raise RuntimeError("Verify the model and call refresh_orientation() before using z().")
    return height if z_up else -height

refresh_orientation()
"""


def register_tools(
    mcp: FastMCP, session: RFEMSession, config, control=None
) -> list[str]:
    """Register RFEM tools on the shared FastMCP instance. Returns list of registered tool names."""

    managed = isinstance(config, ManagedRFEMConfig)
    executions = ExecutionManager(
        Path(config.execution_state_file)
        if config.execution_state_file
        else default_state_path(),
        endpoint=f"{getattr(config, 'url', '127.0.0.1')}:{getattr(config, 'api_port', 9000)}",
        control=control,
        # Return a journal reference well before the host's 120-second transport
        # deadline. This wait never cancels a solve or releases its connection.
        initial_wait=1 if managed else 120,
        secret=config.api_key if managed else None,
    )

    @mcp.tool(
        annotations={"readOnlyHint": True, "destructiveHint": False},
        description="Read the durable status and bounded output of an RFEM execution by execution_id. A successful lookup can return state=failed with the original error and model_guid. Does not connect to RFEM, wait for the session lock, or repeat a script. running is not a completed calculation; unknown requires operator inspection before further scripts.",
    )
    @off_event_loop
    def get_rfem_execution(execution_id: str) -> ToolResult:
        result = executions.status(execution_id)
        return ToolResult(
            content=[
                TextContent(type="text", text=json.dumps(result, ensure_ascii=False))
            ],
            structured_content=result,
        )

    @mcp.tool(
        annotations={"readOnlyHint": False, "destructiveHint": True},
        description="""Run an authorized Python program through the installed RFEM 6 SDK in the connector. Treat as a potential write, including probes. No automatic rollback or OS isolation. Use inspect_rfem_api for installed fields, enums and method signatures. Use get_rfem_application_info to check the live endpoint.

Available objects: app (bound Application), rfem, common, math and restricted builtins. No imports, file builtins or private attributes. This is not desktop JavaScript. Use print for bounded output. For project files use open_rfem_model and save_rfem_model.

Pass the exact model_guid or reuse a previously bound context_id. With no target, inspect app.get_model_list().model_info or explicitly create a new authorized model in a fresh context. Do not switch an existing bound model or close the session. Verify the returned model_guid, then read actual objects and results separately.

Use a unique execution_id (UUID) for one operation. Changed input is rejected for the same ID. A running receipt requires get_rfem_execution with that ID. Do not replay unknown or partially applied writes. For busy use active_execution_id. Earlier changes can persist after failure.

Use integer lists for nodes and members, full enum labels and SDK SI units. Cross-section writes report stored fields and differences. Never substitute a different size or type without permission.""",
    )
    @off_event_loop
    def run_rfem_script(
        code: str,
        execution_id: str | None = None,
        context_id: str = "",
        model_guid: str | None = None,
    ) -> ToolResult:
        from dlubal_mcp.core.logging_config import log_tool_call

        start = time.monotonic()
        details = {
            "tool": "run_rfem_script",
            "program_sha256": hashlib.sha256(code.encode()).hexdigest(),
            "runtime": f"Python {platform.python_version()}",
        }
        if managed:
            details.update(
                sdk_version=config.sdk_version, application_build=config.build
            )

        def work(capture, record):
            from dlubal.api import common, rfem

            # The worker owns the connection until completion, including after a
            # running receipt. Never infer a managed write target from the UI.
            guid = model_guid or executions.binding(context_id)
            with bound_connection(
                session, common, guid, record, capture.print, managed_script=managed
            ) as bound:
                if managed and guid:
                    bound._model()  # Fail closed before even a pure script on a stale target.
                run_compiled_script(
                    compiled,
                    {
                        "__builtins__": script_builtins(capture.print),
                        "rfem": rfem,
                        "common": common,
                        "app": bound,
                        "math": math,
                    },
                    preamble=_ORIENTATION_PREAMBLE,
                )

        operation_id = None
        try:
            if execution_id or (managed and execution_id is not None):
                operation_id = str(uuid.UUID(execution_id))
            if model_guid is not None:
                model_guid = canonical_guid(model_guid)
            compiled = compile_script(code, available_objects="app, rfem, common, math")
            key = fingerprint(
                "run_rfem_script:" + code if managed else code, model_guid
            )
            result = executions.submit(
                operation_id, context_id, key, work, details=details
            )
        except (SyntaxError, ValueError) as error:
            text = error.msg if isinstance(error, SyntaxError) else str(error)
            result = {
                **details,
                "state": "rejected",
                "error": public_text(text, config.api_key if managed else None),
                "mutation_attempted": False,
                "diagnostic": diagnostic(error, text),
            }
            if operation_id:
                result["execution_id"] = operation_id
        log_tool_call(
            "run_rfem_script",
            "server",
            (time.monotonic() - start) * 1000,
            result["state"] == "succeeded",
        )
        return execution_response(result)

    @mcp.tool(
        annotations={"readOnlyHint": True, "destructiveHint": False},
        description="""Look up the EXACT RFEM API field names, types, enum values, AND app method signatures from the INSTALLED RFEM build — copy them verbatim into run_rfem_script. Deterministic and version-exact; works even when RFEM is NOT running (no connection needed).

Use this to find the precise identifier/signature to type. The Dlubal API documentation describes how to use those fields and methods.

Query forms:
- Object:            inspect_rfem_api("LoadCase")              -> fields with types, enums, relations
- Object (filtered): inspect_rfem_api("LoadCase weight")       -> only fields matching the term(s)
- Field family:      inspect_rfem_api("LoadCase wind_*")       -> only fields starting with the prefix
- Enum (filtered):   inspect_rfem_api("ActionCategory office") -> matching enum value names (never dumps all 400+)
- Method:            inspect_rfem_api("set_base_data")         -> the app.* method signature (e.g. keyword-only args)
- Keyword search:    inspect_rfem_api("concrete addon")        -> ranked matches across classes/fields/enums/methods
- More of a list:    inspect_rfem_api("ActionCategory", offset=15) -> the next page of whatever the answer listed

When an answer ends with "... (+N more; call with offset=X)", repeat the SAME query with that offset
to continue the list — do not rephrase the query to try to see the rest. offset/limit page whichever
list the answer is made of (fields, enum values, or ranked matches); limit can only narrow a page,
never widen it past the built-in cap.

Examples that prevent common mistakes:
- inspect_rfem_api("concrete addon")  -> base_data.addons.concrete_design_active
- inspect_rfem_api("stress")          -> stress_strain_analysis_active  (NOT stress_analysis_active)
- inspect_rfem_api("set_base_data")   -> set_base_data(*, base_data=..., ...) — base_data is KEYWORD-only
- inspect_rfem_api("ActionCategory office") -> the exact enum value to assign to LoadCase.action_category
""",
    )
    @off_event_loop
    def inspect_rfem_api(
        query: str,
        offset: Annotated[
            int,
            Field(
                ge=0,
                description="Skip this many entries of the list the answer shows.",
            ),
        ] = 0,
        limit: Annotated[
            int,
            Field(
                ge=0,
                le=40,
                description="Max entries to show; 0 uses the default page size.",
            ),
        ] = 0,
    ) -> str:
        from dlubal_mcp.core import introspection
        from dlubal_mcp.core.logging_config import log_tool_call

        start = time.monotonic()
        try:
            result = introspection.inspect("rfem", query, offset, limit)
            log_tool_call(
                "inspect_rfem_api", "server", (time.monotonic() - start) * 1000, True
            )
            return result
        except Exception as exc:
            logger.debug("RFEM tool failed", exc_info=True)
            log_tool_call(
                "inspect_rfem_api", "server", (time.monotonic() - start) * 1000, False
            )
            return f"inspect_rfem_api error: {exc}"

    @mcp.tool(
        annotations={"readOnlyHint": True, "destructiveHint": False},
        description="""Reads a bounded, typed RFEM 6 result summary without executing caller-supplied Python and without changing or recalculating the model.

Allowed result types only: calculation_status, member_internal_forces, node_deformations, stability_critical_load_factors, steel_member_design_ratios, timber_member_design_ratios, nodal_support_reactions, modal_mass_participation, calculation_diagnostics. Request calculation_diagnostics with exactly one LC at a time. Continue with next_cursor on the identical request. Coverage concerns returned rows only.
Result queries require explicit object_nos (except stability, modal participation and diagnostics) and loadings (LC/CO/RC/DS identifiers). They are allowlist-validated and verified again against every returned row. Results are capped at 100 rows, sorted by the governing numeric value, carry units and a canonical result_hash, and omit model paths, object names, raw warnings and raw exceptions.

Pass model_guid whenever the caller is bound to a specific model. The reader resolves that exact GUID from RFEM's open-model list without changing the active model and fails closed when it is not open. Omitting model_guid retains active-model behavior for interactive compatibility.

Use calculation_status first when you only need to know whether the bound model has results. A no_results or unavailable status is not a successful engineering check and must never be treated as completed.

error_code rfem_timeout means RFEM did not answer within 120 s, typically because a dialog is open in RFEM or RFEM is still busy with another task: ask the user to check RFEM, then retry.""",
    )
    @off_event_loop
    def read_rfem_results(
        result_type: ResultKind,
        object_nos: Annotated[
            list[Annotated[int, Field(ge=1)]],
            Field(max_length=100),
        ]
        | None = None,
        loadings: Annotated[list[str], Field(max_length=50)] | None = None,
        limit: Annotated[int, Field(ge=1, le=100)] = 20,
        model_guid: Annotated[
            str,
            Field(
                pattern=r"^(?:\{[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\}|[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12})$",
                description="GUID of the exact open RFEM model to read",
            ),
        ]
        | None = None,
        context_id: str = "",
        cursor: str | None = None,
    ) -> RFEMResultResponse:
        from dlubal_mcp.core.logging_config import log_tool_call

        start = time.monotonic()

        class ContextSession:
            @contextmanager
            def connection(self):
                from dlubal.api import common

                with session.connection() as active_app:
                    bound = BoundApplication(
                        active_app,
                        common,
                        model_guid or executions.binding(context_id),
                        lambda guid: executions.bind(context_id, guid),
                    )
                    # Capture the first read's model while still holding the
                    # session lock, before any subsequent script can enter.
                    bound._model()
                    yield bound

        with (
            rpc_deadline.time_limit(rpc_deadline.RESULT_READ_SECONDS),
            control.reading() if control else nullcontext(),
        ):
            response = read_results(
                session=ContextSession() if context_id else session,
                result_type=result_type,
                cursor=cursor,
                object_nos=object_nos,
                loadings=loadings,
                limit=limit,
                model_guid=model_guid,
            )
        log_tool_call(
            "read_rfem_results",
            "server",
            (time.monotonic() - start) * 1000,
            response.status in {"ok", "no_results"},
        )
        return response

    from dlubal_mcp.rfem.model_files import register_file_tools
    from dlubal_mcp.rfem.model_operations import register_model_operations

    model_tools = register_model_operations(mcp, session, executions, control, managed=managed)
    return [
        *model_tools,
        *register_file_tools(mcp, session, executions),
        "run_rfem_script",
        "get_rfem_execution",
        "inspect_rfem_api",
        "read_rfem_results",
    ]
