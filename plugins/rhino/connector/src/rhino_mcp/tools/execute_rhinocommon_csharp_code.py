from typing import Any

from mcp.server.mcpserver import Context

from rhino_mcp.programs import disabled_reason
from rhino_mcp.server import get_rhino_connection


def execute_rhinocommon_csharp_code(ctx: Context, code: str) -> dict[str, Any]:
    """Compile and run C# via Roslyn inside Rhino for RhinoCommon and batch operations.

    Supply code and the instance_id and rhino_document_id verified with get_context
    in rhino_target. Globals are doc (RhinoDoc), output (StringBuilder) and gh
    (GH_Document when gh_document_id is also bound, otherwise null). Imports include System,
    System.Linq, Rhino, Rhino.Geometry, Rhino.DocObjects and Rhino.Commands.

    Example: output.AppendLine(doc.RuntimeSerialNumber.ToString());
    For mutations check return values and report IDs for independent readback.

    Code has Rhino's document, file and network privileges. No dry run, sandbox
    or guaranteed rollback. Use compilationError line and column to correct code.
    After runtimeError or cancellation, inspect get_context and the changed IDs
    for partial writes. Never replay an unconfirmed operation.
    """
    if reason := disabled_reason("execute_rhinocommon_csharp_code"):
        return {"success": False, "category": "disabled", "message": reason}
    return get_rhino_connection(ctx).send_command("execute_rhinocommon_csharp_code", {"code": code})
