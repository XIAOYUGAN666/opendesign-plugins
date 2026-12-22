"""OpenDesign's local process entry using the official RFEM MCP registration."""

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Literal
from uuid import UUID, uuid4

from fastmcp.exceptions import ToolError
from fastmcp.server.middleware import Middleware
from fastmcp.tools.tool import ToolResult
from mcp.types import TextContent
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from dlubal_mcp.core.config import DlubalMCPSettings
from dlubal_mcp.core.logging_config import setup_logging
from dlubal_mcp.core.product_execution import execution_response, read_application_info
from dlubal_mcp.core.server import build_stdio_mcp
from dlubal_mcp.rfem.config import ManagedRFEMConfig
from dlubal_mcp.rfem.diagnostics import public_text
from dlubal_mcp.rfem.session import RFEMSession
from dlubal_mcp.sdk import activate_sdk, service_version_matches
from dlubal_mcp.setup import bound_installation, diagnose_rpc_failure

_OPTIONAL_ID = {"run_rfem_script", "write_rfem_model", "calculate_rfem_model"}
_WRITES = _OPTIONAL_ID | {"edit_rfem_objects", "open_rfem_model", "save_rfem_model"}


def _canonical_id(value: object) -> str | None:
    if isinstance(value, str):
        try:
            return str(UUID(value))
        except ValueError:
            pass
    return None


def _refusal(tool: str, operation: str | None, reason: str, **details):
    return execution_response(
        {
            **details,
            "tool": tool,
            "state": "rejected",
            "mutation_attempted": False,
            "error": reason,
            **({"execution_id": operation} if operation else {}),
        }
    )


class ConnectionSettings(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    address: Literal["127.0.0.1", "localhost"] = Field(
        "127.0.0.1", title="RFEM API 地址"
    )
    port: int = Field(9000, ge=1, le=65535, title="RFEM API 端口")


def read_connection_settings() -> ConnectionSettings:
    return ConnectionSettings.model_validate_json(
        os.environ.get("PLUGIN_CONFIGURATION", "{}")
    )


class ConnectionGate(Middleware):
    def __init__(
        self,
        metadata: bool,
        build: str | None,
        key: str,
        connection: ConnectionSettings,
        *,
        allow_scripts: bool,
    ):
        self.metadata = metadata
        self.build = build
        self.key = key
        self.connection = connection
        self.allow_scripts = allow_scripts
        self.verified = False
        self._verification = asyncio.Lock()

    async def _check_connection(self, name: str) -> None:
        if self.metadata:
            raise ToolError("metadataOnly")
        if name == "run_rfem_script" and not self.allow_scripts:
            raise ToolError("scriptsDisabled")
        if name in {"health_check", "get_rfem_execution"}:
            return
        if self.build is None:
            raise ToolError("softwarePreparationRequired")
        if name == "inspect_rfem_api":
            return
        if not self.key:
            raise ToolError("credentialMissing")
        if name != "get_rfem_application_info" and not self.verified:
            await self._verify_endpoint()

    async def on_call_tool(self, context, call_next):
        name = context.message.name
        args = context.message.arguments or {}
        if name not in _WRITES:
            await self._check_connection(name)
            if name == "get_rfem_execution":
                operation = args.get("execution_id")
                if (
                    not operation
                    or operation == self.key
                    or _canonical_id(operation) != operation
                ):
                    raise ToolError(
                        "Use the exact canonical execution_id from the receipt."
                    )
            result = await call_next(context)
            if name == "get_rfem_application_info":
                self._verified_version(result.structured_content)
            return result

        operation = args.get("execution_id")
        if operation is None and name in _OPTIONAL_ID:
            operation = str(uuid4())
            context = context.copy(
                message=context.message.model_copy(
                    update={"arguments": {**args, "execution_id": operation}}
                )
            )
        # The host compares opaque identifiers byte for byte. Never dispatch an
        # alias and return a different identifier after native work has begun.
        canonical = _canonical_id(operation)
        if not canonical or canonical != operation or operation == self.key:
            return _refusal(
                name,
                operation
                if isinstance(operation, str)
                and canonical
                and operation != self.key
                and len(operation) in (32, 36)
                else None,
                "execution_id must be a lowercase, hyphenated UUID.",
            )
        guid = args.get("model_guid")
        if guid is not None and (guid == self.key or _canonical_id(guid) != guid):
            return _refusal(name, operation, "Use the exact canonical model_guid.")
        binding = args.get("context_id", "")
        if (
            not isinstance(binding, str)
            or len(binding) > 128
            or (binding and binding == self.key)
        ):
            return _refusal(
                name, operation, "Use a context_id of at most 128 characters."
            )
        try:
            await self._check_connection(name)
        except ToolError as error:
            return _refusal(name, operation, str(error))
        try:
            result = await call_next(context)
        except ValidationError as error:
            # FastMCP validates the tool's declared arguments before its body.
            # Raw validation messages can contain private argument values.
            reason = error.errors(include_input=False, include_context=False)[0]["type"]
            return _refusal(name, operation, f"Invalid tool arguments ({reason}).")
        receipt = result.structured_content
        if isinstance(receipt, dict) and receipt.get("state") == "rejected":
            return _refusal(
                name,
                operation,
                public_text(receipt.get("error", "Invalid input"), self.key),
                **{
                    field: receipt[field]
                    for field in (
                        "program_sha256",
                        "application_build",
                        "runtime",
                        "sdk_version",
                        "diagnostic",
                    )
                    if field in receipt
                },
            )
        # Upstream CALC treats its own wait expiry as a TimeoutError. Here the
        # managed caller has a durable, queryable operation and no transport error.
        if isinstance(receipt, dict) and receipt.get("state") == "running":
            return ToolResult(
                content=[
                    TextContent(
                        type="text", text=json.dumps(receipt, ensure_ascii=False)
                    )
                ],
                structured_content=receipt,
            )
        return result

    async def _verify_endpoint(self) -> None:
        async with self._verification:
            if self.verified:
                return
            session = RFEMSession(
                "", self.key, self.connection.address, self.connection.port
            )
            try:
                info = await asyncio.to_thread(read_application_info, session, "rfem")
            except Exception as error:  # noqa: BLE001 - return only known service categories
                raise ToolError(diagnose_rpc_failure(error)["reason"]) from None
            self._verified_version(info)

    def _verified_version(self, info) -> None:
        if (
            self.build is None
            or not info
            or not service_version_matches(self.build, info.get("version", ""))
        ):
            self.verified = False
            raise ToolError("unsupportedSoftwareVersion")
        self.verified = True


class _StdioOutput:
    """Keep the SDK's text messages off the MCP byte stream."""

    def __init__(self, protocol, diagnostics):
        self.buffer = protocol.buffer
        self._diagnostics = diagnostics

    def __getattr__(self, name):
        return getattr(self._diagnostics, name)


def build_plugin_server(data: Path, *, metadata: bool = False):
    connection = read_connection_settings()
    key = "" if metadata else os.environ.get("PLUGIN_RFEM_API_KEY", "")
    binding = None if metadata else bound_installation(data)
    if binding is not None:
        activate_sdk(data)
    data.mkdir(parents=True, exist_ok=True)
    config = ManagedRFEMConfig(
        url=connection.address,
        api_port=connection.port,
        exe_path=binding["executable"] if binding else "",
        build=binding["build"] if binding else None,
        sdk_version=binding["sdkVersion"] if binding else None,
        # Value-only SDK authentication. The gate refuses calls without a real key.
        api_key=key or "unavailable",
        api_key_name="",
        execution_state_file=str(data / "executions.sqlite3"),
    )
    settings = DlubalMCPSettings(transport="stdio", products="rfem")
    setup_logging(
        level=settings.log_level, json_output=settings.log_json, stream=sys.stderr
    )
    server = build_stdio_mcp(settings, configs={"rfem": config})
    server.add_middleware(
        ConnectionGate(
            metadata,
            config.build,
            key,
            connection,
            allow_scripts=settings.allow_scripts,
        )
    )
    return server


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--metadata", action="store_true")
    args = parser.parse_args()
    data = Path(os.environ["PLUGIN_DATA"])
    sys.stdout = _StdioOutput(sys.stdout, sys.stderr)  # type: ignore[assignment]
    build_plugin_server(data, metadata=args.metadata).run(
        transport="stdio", show_banner=False
    )


if __name__ == "__main__":
    main()
