from typing import Any

from mcp.server.mcpserver import Context

from rhino_mcp.programs import disabled_reason
from rhino_mcp.server import get_rhino_connection


def execute_rhinocommon_csharp_code(
    ctx: Context, code: str, argv: list[str] | None = None
) -> dict[str, Any]:
    """Compile and run C# via Roslyn inside Rhino for RhinoCommon and batch operations.

    Pass .cs/.csx to this C# tool and optional string array argv as data. The
    script sees global argv (empty by default). Keep secrets out of arguments.
    Keep the bound document active during the undo event. Switch files separately
    with open_rhino_document or save_rhino_document.
    Supply code and the instance_id and rhino_document_id verified with get_context
    in rhino_target. Globals include doc (RhinoDoc), output (StringBuilder) and gh
    (GH_Document when gh_document_id is also bound, otherwise null). Imports include System,
    System.Linq, Rhino, Rhino.Geometry, Rhino.DocObjects and Rhino.Commands.

    The profiles global supplies geometry evidence without document changes.
    profiles.Objects() includes hidden and locked top-level active objects.
    profiles.Appearance(obj) resolves DrawArgb, MaterialName, DiffuseArgb,
    Transparency, RenderId and RenderHash on a live object. Re-fetch by ID
    after changes. Material table indices alone can be misleading.
    profiles.Measure(brep) reports local box Length, Width, Thickness, Axis, ZRatio,
    Center, Start, End, InnerLoops and FaceCount. Check actual sections and neighbors.
    profiles.Round(brep) proposes a detached analytic replacement for matching faceted
    rims, with Shape (null if unsuitable), Bores, OuterRounds, MaxDeviation, VolumeDelta
    and Reason. Confirm intent and fit before any explicit doc.Objects.Replace.

    Example: output.AppendLine(doc.RuntimeSerialNumber.ToString());
    For mutations check return values and report IDs for independent readback.

    Code has Rhino's document, file and network privileges. No dry run, sandbox
    or guaranteed rollback. Use compilationError line and column to correct code.
    After runtimeError or cancellation, inspect get_context and the changed IDs
    for partial writes. Never replay an unconfirmed operation.
    """
    if reason := disabled_reason("execute_rhinocommon_csharp_code"):
        return {"success": False, "category": "disabled", "message": reason}
    params: dict[str, Any] = {"code": code}
    if argv is not None:
        params["argv"] = argv
    return get_rhino_connection(ctx).send_command("execute_rhinocommon_csharp_code", params)
