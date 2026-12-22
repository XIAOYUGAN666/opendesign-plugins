from typing import Any

from mcp.server.mcpserver import Context

from rhino_mcp.programs import disabled_reason
from rhino_mcp.server import get_rhino_connection


def run_command(ctx: Context, command: str, echo: bool = False) -> dict[str, Any]:
    """Run a single-line Rhino command or macro in the selected document.

    Pass rhino_target with instance_id and rhino_document_id from get_context.
    Use get_commands to check names. Example command is "_SelNone". Limit the
    command to 2048 characters without newlines or NUL. Set echo to show it
    in Rhino's command window. Read success and output, then verify effects.

    Rhino cannot resolve /workspace/ inside a macro. Use open_rhino_document
    and save_rhino_document for file operations outside the active undo event.
    Macros can edit documents and trigger external actions with Rhino's
    privileges. Permission is separate from Python and C# execution.
    No rollback guarantee. Check the target before retrying a failed command.
    """
    if reason := disabled_reason("run_command"):
        return {"success": False, "category": "disabled", "message": reason}
    return get_rhino_connection(ctx).send_command("run_command", {"command": command, "echo": echo})
