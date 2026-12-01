from typing import Any

from mcp.server.mcpserver import Context

from rhino_mcp.server import get_rhino_connection


def save_rhino_document(
    ctx: Context, rhino_document_id: int, file_path: str | None = None,
) -> dict[str, Any]:
    """Save the current Rhino document identified by get_context.

    Omit file_path to save the current file. For an untitled document or Save
    As, give the exact .3dm path selected by the user. An existing different
    file is preserved. The response contains the file name, not its path.
    """
    params: dict[str, Any] = {"rhino_document_id": rhino_document_id}
    if file_path is not None:
        params["file_path"] = file_path
    return get_rhino_connection(ctx).send_command("save_rhino_document", params)


def open_rhino_document(
    ctx: Context, rhino_document_id: int, file_path: str,
) -> dict[str, Any]:
    """Activate the exact user-selected .3dm file in Rhino.

    Pass the current document identity from get_context before switching.
    Unsaved changes stop the switch. opened_from_disk indicates whether
    there was a new read rather than activation of an already loaded file.
    """
    return get_rhino_connection(ctx).send_command("open_rhino_document", {
        "rhino_document_id": rhino_document_id, "file_path": file_path,
    })


def gh_save_document(
    ctx: Context, gh_document_id: str, file_path: str | None = None,
) -> dict[str, Any]:
    """Save the active editable Grasshopper definition.

    Use its ID from gh_get_document_info. Omit file_path to save its current
    file or give the exact .gh path selected by the user for the first save
    or Save As. An existing different file is preserved.
    """
    params = {"gh_document_id": gh_document_id}
    if file_path is not None:
        params["file_path"] = file_path
    return get_rhino_connection(ctx).send_command("gh_save_document", params)


def gh_open_document(
    ctx: Context, rhino_document_id: int, file_path: str,
) -> dict[str, Any]:
    """Read the exact user-selected .gh file and activate it in Grasshopper.

    Use the active Rhino document ID from get_context. A loaded definition
    of the same file with unsaved changes is preserved. Read the new
    definition identity and solve before depending on its outputs.
    """
    return get_rhino_connection(ctx).send_command("gh_open_document", {
        "rhino_document_id": rhino_document_id, "file_path": file_path,
    })
