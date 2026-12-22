"""Rhino in-process execution gates and feedback for MCP clients."""

import hashlib
import json
import os
from typing import Any

from mcp.types import CallToolResult, TextContent

from rhino_mcp.bridge import BridgeError, DocumentTarget


PROGRAM_SWITCHES = {
    "execute_rhinoscript_python_code": "RHINO_MCP_ENABLE_RHINOSCRIPT",
    "execute_rhinocommon_csharp_code": "RHINO_MCP_ENABLE_CSHARP",
    "run_command": "RHINO_MCP_ENABLE_RUN_COMMAND",
}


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


def run_program(fn, target: DocumentTarget, arguments: dict[str, Any]) -> CallToolResult:
    source = arguments.get("code", arguments.get("command"))
    if not isinstance(source, str) or not source.strip():
        return feedback(
            {
                "success": False,
                "category": "invalid_argument",
                "message": "Provide nonempty source.",
            }
        )
    if arguments.get("archive_files"):
        from rhino_mcp.tools.model_document_files import _native_path

        try:
            arguments["archive_files"] = [
                _native_path(ticket, ".3dm") for ticket in arguments["archive_files"]
            ]
        except ValueError:
            return feedback(
                {
                    "success": False,
                    "category": "invalid_argument",
                    "message": "No command sent. Check authorized /workspace/ .3dm archive_files.",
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
        elif category == "documentReadOnly":
            payload["guidance"] = (
                "The program did not run. For authorized edits, use save_rhino_document "
                "with action=save_as at a new /workspace/ file, or open an existing "
                "working copy with open_rhino_document. Rebind with get_context and "
                "verify the file and writable state before editing."
            )
        elif category in {"rollbackFailed", "undoRecordFailed"}:
            payload["guidance"] = (
                "The callback ended, but partial changes may remain. Do not replay "
                "the program. Read get_context on the instance, verify document identities "
                "and inspect affected objects or files before further changes. Use "
                "open_rhino_document and save_rhino_document for document switches."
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
