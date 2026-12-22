from typing import Any

from mcp.server.mcpserver import Context

from rhino_mcp.programs import disabled_reason
from rhino_mcp.server import get_rhino_connection


def execute_rhinoscript_python_code(
    ctx: Context,
    code: str,
    argv: list[str] | None = None,
    archive_files: list[str] | None = None,
) -> dict[str, Any]:
    """Run Python inside Rhino on the working document selected by rhino_target.

    Pass .py to this Python tool and optional string array argv as data. The
    script sees global argv (empty by default). Keep secrets out of arguments.
    To compare saved models, pass /workspace/*.3dm paths in archive_files.
    Use archives.Count and archives.Read(0) for a detached Rhino.FileIO.File3dm
    in the given order. Dispose each model when done. Literal /workspace/ paths
    inside source or argv cannot be opened by Rhino.
    Keep the bound document active during the undo event. Switch files separately
    with open_rhino_document or save_rhino_document.
    Supply code and the instance_id and rhino_document_id verified with get_context.
    Bind gh_document_id for the verified GH_Document variable gh. Use this for custom inspection,
    grouped edits or Grasshopper automation. Check uncertain rhinoscriptsyntax
    signatures with get_rhinoscript_docs or search_rhinoscript_functions.

    Example: import scriptcontext as sc; print(sc.doc.RuntimeSerialNumber)
    Use print for output. Report affected IDs and check return values.

    This code can write documents and access files or the network with Rhino's
    privileges. No dry run, sandbox or guaranteed rollback. Check success, output,
    category and any source location. After failure, check get_context and read
    affected objects before continuing. Never replay an unconfirmed edit.
    """
    if reason := disabled_reason("execute_rhinoscript_python_code"):
        return {"success": False, "category": "disabled", "message": reason}
    params: dict[str, Any] = {"code": code}
    if archive_files:
        params["archive_files"] = archive_files
    if argv is not None:
        params["argv"] = argv
    return get_rhino_connection(ctx).send_command("execute_rhinoscript_python_code", params)
