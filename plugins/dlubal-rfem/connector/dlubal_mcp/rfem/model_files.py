"""Explicit RFEM file operations for authorized local project targets."""

import json
from pathlib import Path
from typing import Literal

from fastmcp.tools.tool import ToolResult

from dlubal_mcp.core.off_loop import off_event_loop
from dlubal_mcp.core.product_execution import execution_response
from dlubal_mcp.rfem.execution import ExecutionUncertain, fingerprint
from dlubal_mcp.rfem.model_binding import canonical_guid
from dlubal_mcp.rfem.project_target import _native_path


def transfer(app, model, target, action, results, mark):
    models = list(app.get_model_list().model_info)
    previous = canonical_guid(model) if model is not None else None
    initial = {canonical_guid(info) for info in models}
    if target.suffix.lower() != ".rf6" or target.is_symlink():
        raise ValueError("Invalid RFEM target")
    if action == "open":
        if not target.is_file() or any(
            info.path and Path(info.path) == target for info in models
        ):
            raise ValueError("Expected a closed, existing project file")
        mark()
        model = app.open_model(path=str(target))
    else:
        current = next(
            (info for info in models if canonical_guid(info) == canonical_guid(model)),
            None,
        )
        if current is None:
            raise ValueError("Model no longer open")
        if action == "update":
            if not current.path or Path(current.path) != target or not target.is_file():
                raise ValueError("Current model target mismatch")
        elif (
            action not in ("create", "save_as")
            or target.exists()
            or bool(current.path) != (action == "save_as")
        ):
            raise ValueError("Incompatible save target")
        if results and not app.has_results(model_id=model).value:
            raise ValueError("No computed results to preserve")
        mark()
        app.save_model(model_id=model, path=str(target), results=results)
    matches = [canonical_guid(info) for info in app.get_model_list().model_info
               if info.path and Path(info.path) == target]
    if len(matches) != 1 or not target.is_file():
        raise ExecutionUncertain("Check native model binding and disk state before retrying")
    guid = matches[0]
    if guid != canonical_guid(model) and (
        action not in ("create", "save_as") or guid in initial
    ):
        raise ExecutionUncertain("Unexpected target identity after file operation")
    return {
        "previous_guid": previous,
        "model_guid": guid,
        "action": action,
        "written": action != "open",
        "reopened": action == "open",
        "results_requested": results,
        "results_verified": False,
        "isolation_verified": False,
    }


def register_file_tools(mcp, session, manager):
    def submit(ticket, action, execution_id, context_id, guid=None, results=False):
        from dlubal.api import common

        try:
            target = Path(_native_path(ticket, ".rf6"))
            guid = canonical_guid(guid) if guid else None
            if not execution_id or (action != "open" and not guid):
                raise ValueError("Missing identity")
        except (ValueError, TypeError):
            return execution_response(
                {"state": "rejected", "error": "Invalid project target or identity"}
            )

        def work(capture, record):
            with session.connection() as app:
                model = common.ModelId(guid=guid) if guid else None
                try:
                    receipt = transfer(
                        app, model, target, action, results, record.mutated
                    )
                    record(receipt["model_guid"])
                    capture.print(json.dumps(receipt))
                except Exception:  # noqa: BLE001 - SDK errors can contain private native paths
                    if record.mutation_attempted:
                        raise ExecutionUncertain(
                            "Check RFEM and disk before retrying"
                        ) from None
                    raise ValueError(
                        "RFEM target, state or result requirement unavailable"
                    ) from None

        key = fingerprint(json.dumps(["project", str(target), action, results]), guid)
        tool = "open_rfem_model" if action == "open" else "save_rfem_model"
        return execution_response(
            manager.submit(execution_id, context_id, key, work, details={"tool": tool})
        )

    @mcp.tool(
        description="Open a closed /workspace/ .rf6 file. Verify contents and results separately."
    )
    @off_event_loop
    def open_rfem_model(
        file_path: str, execution_id: str, context_id: str = ""
    ) -> ToolResult:
        return submit(file_path, "open", execution_id, context_id)

    @mcp.tool(
        description="Save a bound RFEM model to an explicit /workspace/ target. Check execution and reopen before claiming result retention."
    )
    @off_event_loop
    def save_rfem_model(
        model_guid: str,
        file_path: str,
        action: Literal["create", "update", "save_as"],
        include_results: bool,
        execution_id: str,
        context_id: str = "",
    ) -> ToolResult:
        return submit(
            file_path, action, execution_id, context_id, model_guid, include_results
        )

    return ["open_rfem_model", "save_rfem_model"]
