from typing import Any, Dict

from mcp.server.mcpserver import Context

from rhino_mcp.server import get_rhino_connection


def get_context(ctx: Context) -> Dict[str, Any]:
    """
    Identify the active target on first use. Reuse the verified target for a batch.
    Identical snapshots cannot verify geometry. Use object queries or a script for that.

    Returns, for the active document and active viewport only:
    - rhino_document_id, is_read_only and is_modified. Recheck after a save or switch.
      Bind the verified working identity in rhino_target for later operations.
    - document_name (null when untitled) and document_path (withheld)
    - units, absolute_tolerance, angle_tolerance (degrees)
    - current_layer (full path) and layer_count
    - object_count and objects_by_type (top 8 types by count, descending).
      Counts include hidden and locked top-level objects. Definition contents
      and reference worksessions are separate. Use get_objects with include_hidden=true
      to inspect that scope.
    - selection_count and selected_ids (first 20)
    - viewport: name (also as viewport_name), projection ("perspective" or
      "parallel"), display_mode, camera_location and camera_target as
      [x, y, z], camera_up and lens_length
    - scene_bounding_box {min, max}, null when the document is empty
    - grasshopper_definition_count (open Grasshopper definitions)

    For a protected source, use save_rhino_document with action=save_as at a
    new authorized file before running scripts. For the layer hierarchy and
    per-layer counts use get_document_summary; for objects use get_objects.
    """
    return get_rhino_connection(ctx).send_command("get_context")
