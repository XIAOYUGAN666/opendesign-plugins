from pathlib import PureWindowsPath
import re
from typing import Any

import httpx
from mcp.server.mcpserver import Context

from rhino_mcp.server import get_rhino_connection

_TICKET = re.compile(r"workspace-file://127\.0\.0\.1:([1-9][0-9]{0,4})/([0-9a-f-]{36})")


def _native_path(path: str, extension: str) -> str:
    if not path.startswith("workspace-file:"):
        return path
    match = _TICKET.fullmatch(path)
    if match is not None and int(match[1]) <= 65535:
        try:
            with httpx.Client(trust_env=False, follow_redirects=False, timeout=5.0) as client:
                response = client.post(
                    f"http://127.0.0.1:{match[1]}/workspace-files",
                    headers={"Accept": "application/json, text/event-stream", "MCP-Protocol-Version": "2025-06-18"},
                    json={"jsonrpc": "2.0", "id": 1, "method": "resources/read", "params": {"uri": path}},
                )
                response.raise_for_status()
                result = response.json()
            [resource] = result["result"]["contents"]
            target = resource["text"]
            if (result["id"] == 1 and resource["uri"] == path and isinstance(target, str)
                    and PureWindowsPath(target).is_absolute() and PureWindowsPath(target).suffix.lower() == extension):
                return target
        except (httpx.HTTPError, ValueError, TypeError, KeyError):
            pass
    raise ValueError("The workspace file target could not be resolved. Retry with an authorized /workspace/ file name.")


def save_rhino_document(
    ctx: Context, rhino_document_id: int, file_path: str | None = None,
) -> dict[str, Any]:
    """Save the current Rhino document identified by get_context.

    Omit file_path to save the current file. For an untitled document or Save
    As, use /workspace/<name>.3dm within the bound project or the exact .3dm
    path explicitly selected by the user. An existing different
    file is preserved. The response contains the file name, not its path.
    """
    params: dict[str, Any] = {"rhino_document_id": rhino_document_id}
    if file_path is not None:
        params["file_path"] = _native_path(file_path, ".3dm")
    return get_rhino_connection(ctx).send_command("save_rhino_document", params)


def open_rhino_document(
    ctx: Context, rhino_document_id: int, file_path: str,
) -> dict[str, Any]:
    """Activate the exact user-selected .3dm file or a /workspace/ file in Rhino.

    Pass the current document identity from get_context before switching.
    Unsaved changes stop the switch. opened_from_disk indicates whether
    there was a new read rather than activation of an already loaded file.
    """
    return get_rhino_connection(ctx).send_command("open_rhino_document", {
        "rhino_document_id": rhino_document_id, "file_path": _native_path(file_path, ".3dm"),
    })


def gh_save_document(
    ctx: Context, gh_document_id: str, file_path: str | None = None,
) -> dict[str, Any]:
    """Save the active editable Grasshopper definition.

    Use its ID from gh_get_document_info. Omit file_path to save its current
    file. For a first save or Save As, use /workspace/<name>.gh in the bound
    project or an explicitly selected path. An existing different file is preserved.
    """
    params = {"gh_document_id": gh_document_id}
    if file_path is not None:
        params["file_path"] = _native_path(file_path, ".gh")
    return get_rhino_connection(ctx).send_command("gh_save_document", params)


def gh_open_document(
    ctx: Context, rhino_document_id: int, file_path: str,
) -> dict[str, Any]:
    """Read an exact user-selected .gh or /workspace/ file into Grasshopper.

    Use the active Rhino document ID from get_context. A loaded definition
    of the same file with unsaved changes is preserved. Read the new
    definition identity and solve before depending on its outputs.
    """
    return get_rhino_connection(ctx).send_command("gh_open_document", {
        "rhino_document_id": rhino_document_id, "file_path": _native_path(file_path, ".gh"),
    })
