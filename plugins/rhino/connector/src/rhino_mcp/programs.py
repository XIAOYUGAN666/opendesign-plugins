"""Rhino in-process execution gates and feedback for MCP clients."""

import hashlib
import json
import os
from typing import Any

from mcp.types import CallToolResult, TextContent
from pydantic import Field

from rhino_mcp.bridge import BridgeError, EngineeringTarget


PROGRAM_SWITCHES = {
    "execute_rhinoscript_python_code": "RHINO_MCP_ENABLE_RHINOSCRIPT",
    "execute_rhinocommon_csharp_code": "RHINO_MCP_ENABLE_CSHARP",
    "run_command": "RHINO_MCP_ENABLE_RUN_COMMAND",
}


class ProgramTarget(EngineeringTarget):
    """The selected instance and the active working document from get_context."""

    rhino_document_id: int = Field(strict=True, gt=0, le=4294967295)


def disabled_reason(name: str) -> str | None:
    switch = PROGRAM_SWITCHES.get(name)
    if switch and os.getenv(switch, "1").strip().lower() not in {
        "1",
        "true",
        "yes",
        "on",
    }:
        return f"{name} is disabled by {switch}. No command was sent."
    return None


def feedback(payload: dict[str, Any]) -> CallToolResult:
    return CallToolResult(
        is_error=payload["success"] is not True,
        structured_content=payload,
        content=[
            TextContent(type="text", text=json.dumps(payload, ensure_ascii=False))
        ],
    )


def disabled_result(reason: str) -> CallToolResult:
    return feedback({"success": False, "category": "disabled", "message": reason})


def run_program(fn, target: ProgramTarget, arguments: dict[str, Any]) -> CallToolResult:
    source = arguments.get("code", arguments.get("command"))
    if not isinstance(source, str) or not source.strip():
        return feedback(
            {
                "success": False,
                "category": "invalid_argument",
                "message": "Provide nonempty source.",
            }
        )
    try:
        result = fn(**arguments)
    except BridgeError as error:
        result = {"success": False, "category": error.category, "message": str(error)}
    payload = {
        **result,
        "target": target.model_dump(mode="json", exclude_none=True),
        "code_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
    }
    if payload["success"] is True:
        payload["category"] = "completed"
    else:
        category = payload.setdefault("category", "runtimeError")
        if category == "compilationError":
            payload["guidance"] = (
                "Correct the reported source and compile again on the verified target."
            )
        elif category == "resultUnknown":
            payload["guidance"] = (
                "Do not repeat the write. Reconcile the previous result and read the target before resuming."
            )
        elif category in {"runtimeError", "cancelled"}:
            payload["guidance"] = (
                "Partial changes are possible. Read get_context and the affected objects or graph. "
                "Correct the cause and apply only the missing changes."
            )
        else:
            payload["guidance"] = (
                "Check get_context, the selected document and permissions before continuing."
            )
    return feedback(payload)
