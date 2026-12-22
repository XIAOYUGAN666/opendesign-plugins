from pathlib import PureWindowsPath
import re
from typing import Any, Literal
import os

import httpx
from mcp.server.mcpserver import Context

from rhino_mcp.server import get_rhino_connection

_TICKET = re.compile(r"workspace-file://127\.0\.0\.1:([1-9][0-9]{0,4})/([0-9a-f-]{36})")


def _native_path(path: str, extension: str) -> str:
    if os.getenv("OPENDESIGN_FILE_CONTRACT") != "1":
        raise ValueError("Project file operations unavailable")
    match = _TICKET.fullmatch(path)
    port = match.group(1) if match else None
    if port and int(port) <= 65535 and port == os.getenv("OPENDESIGN_FILE_PORT"):
        try:
            with httpx.Client(trust_env=False, follow_redirects=False, timeout=5.0) as client:
                response = client.post(
                    f"http://127.0.0.1:{port}/workspace-files",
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
    ctx: Context, rhino_document_id: int, file_path: str, action: Literal["create", "update", "save_as"],
) -> dict[str, Any]:
    """Save the current Rhino document identified by get_context.

    Specify a /workspace/ target and create, update or save_as.
    """
    params: dict[str, Any] = {"rhino_document_id": rhino_document_id}
    params["action"] = action
    params["file_path"] = _native_path(file_path, ".3dm")
    return get_rhino_connection(ctx).send_command("save_rhino_document", params)


def open_rhino_document(
    ctx: Context, rhino_document_id: int, file_path: str,
) -> dict[str, Any]:
    """Activate a /workspace/ .3dm file in Rhino.

    Pass the current document identity from get_context before switching.
    Unsaved changes stop the switch. opened_from_disk indicates whether
    there was a new read rather than activation of an already loaded file.
    """
    return get_rhino_connection(ctx).send_command("open_rhino_document", {
        "rhino_document_id": rhino_document_id, "file_path": _native_path(file_path, ".3dm"),
    })


def gh_save_document(
    ctx: Context, gh_document_id: str, file_path: str, action: Literal["create", "update", "save_as"],
) -> dict[str, Any]:
    """Save the active editable Grasshopper definition.

    Specify a /workspace/ target and create, update or save_as.
    """
    params = {"gh_document_id": gh_document_id}
    params["action"] = action
    params["file_path"] = _native_path(file_path, ".gh")
    return get_rhino_connection(ctx).send_command("gh_save_document", params)


def gh_open_document(
    ctx: Context, rhino_document_id: int, file_path: str,
) -> dict[str, Any]:
    """Read a /workspace/ .gh file into Grasshopper.

    Use the active Rhino document ID from get_context. A loaded definition
    of the same file with unsaved changes is preserved. Read the new
    definition identity and solve before depending on its outputs.
    """
    return get_rhino_connection(ctx).send_command("gh_open_document", {
        "rhino_document_id": rhino_document_id, "file_path": _native_path(file_path, ".gh"),
    })


def get_document_pairing(ctx: Context, rhino_document_id: int,
                         key: Literal["OD.RFEMHandoff", "OD.HandoffRevision"],
                         offset: int = 0) -> dict[str, Any]:
    """Read a handoff page. Check revision across pages. Offset counts UTF-16 units."""
    return get_rhino_connection(ctx).send_command("get_document_pairing", {
        "rhino_document_id": rhino_document_id, "key": key, "offset": offset,
    })


def set_document_pairing(ctx: Context, rhino_document_id: int,
                         key: Literal["OD.RFEMHandoff", "OD.HandoffRevision"],
                         expected_revision: str, value: str) -> dict[str, Any]:
    """Replace a bounded handoff record only if the prior digest matches."""
    return get_rhino_connection(ctx).send_command("set_document_pairing", {
        "rhino_document_id": rhino_document_id, "key": key,
        "expected_revision": expected_revision, "value": value,
    })
