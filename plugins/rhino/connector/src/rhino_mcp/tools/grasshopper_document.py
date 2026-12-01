"""Grasshopper document and canvas inspection tools."""

from typing import Any, Dict

from mcp.server.mcpserver import Context

from rhino_mcp.tools._grasshopper_common import send_grasshopper_command


def gh_create_document(
    ctx: Context,
    new_if_missing: bool = True,
    make_active: bool = True,
    open_canvas: bool = True,
    create_new: bool = False,
) -> Dict[str, Any]:
    """Create or activate a Grasshopper document for subsequent canvas commands.

    Set create_new to start a separate definition while keeping open definitions.
    """
    return send_grasshopper_command(
        ctx,
        "gh_create_document",
        {
            "new_if_missing": new_if_missing,
            "make_active": make_active,
            "open_canvas": open_canvas,
            **({"create_new": True} if create_new else {}),
        },
    )


def gh_get_document_info(ctx: Context) -> Dict[str, Any]:
    """Get information about the active Grasshopper document."""
    return send_grasshopper_command(ctx, "gh_get_document_info", {})


def gh_get_canvas_state(
    ctx: Context,
    include_connections: bool = True,
    include_values: bool = False,
    max_items: int = 20,
) -> Dict[str, Any]:
    """Return a structured snapshot of the active Grasshopper canvas."""
    return send_grasshopper_command(
        ctx,
        "gh_get_canvas_state",
        {
            "include_connections": include_connections,
            "include_values": include_values,
            "max_items": max_items,
        },
    )
