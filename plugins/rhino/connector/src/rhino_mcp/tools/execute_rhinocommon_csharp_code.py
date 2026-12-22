from typing import Any

from mcp.server.mcpserver import Context

from rhino_mcp.programs import disabled_reason
from rhino_mcp.server import get_rhino_connection


def execute_rhinocommon_csharp_code(
    ctx: Context,
    code: str,
    argv: list[str] | None = None,
    archive_files: list[str] | None = None,
) -> dict[str, Any]:
    """Compile and run C# via Roslyn inside Rhino for RhinoCommon and batch operations.

    Pass rhino_target from get_context on the verified working document first.
    Supply C# source or a .cs/.csx program and optional string array argv as data. The
    script sees global argv (empty by default). Keep secrets out of arguments.
    To compare saved models, pass /workspace/*.3dm paths in archive_files.
    Use archives.Count and archives.Read(0) for a detached Rhino.FileIO.File3dm
    in the given order. Dispose each model when done. Literal /workspace/ paths
    inside source or argv cannot be opened by Rhino.
    Keep the bound document active during the undo event. Switch files separately
    with open_rhino_document or save_rhino_document.
    Globals include doc (RhinoDoc), output (StringBuilder) and gh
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
    rims, with Shape (null if unsuitable), Bores, OuterRounds, MaxDeviation,
    VolumeDelta and Reason. Each item in Features has Outside, Radius, Sides, Start,
    End, MaxVertexError and MaxChordSag. Confirm intent and fit before replacement.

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
    if archive_files:
        params["archive_files"] = archive_files
    if argv is not None:
        params["argv"] = argv
    return get_rhino_connection(ctx).send_command("execute_rhinocommon_csharp_code", params)
