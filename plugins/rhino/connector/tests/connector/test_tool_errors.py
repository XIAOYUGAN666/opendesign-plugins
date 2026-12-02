"""Tool failures must reach MCP clients with their original text.

MCP SDK 2.x reports an unexpected exception to the client as only
"Error executing tool <name>". The Rhino Connector server re-raises tool failures as
ToolError so the message survives, while direct calls of the tool functions
keep raising their own exception types.
"""

from unittest.mock import patch

import pytest

from tests.fixtures.mcp_client import RHINO_TOOL_TARGET
from mcp.server.mcpserver.exceptions import ToolError

import rhino_mcp
from rhino_mcp.tools.delete_object import delete_object
from rhino_mcp.tools.create_layer import create_layer
from rhino_mcp.bridge import BridgeResultUnknown, BridgeUnavailable, RhinoCommandError

RHINO_DOWN = (
    "Rhino Bridge is not connected. Open Rhino, confirm the Rhino plug-in is "
    "active, then retry from the plugin manager."
)


@pytest.mark.asyncio
async def test_connection_failure_text_reaches_the_client():
    # boolean_union re-raises transport failures instead of returning a string.
    with patch(
        "rhino_mcp.tools.boolean_operations.get_rhino_connection",
        side_effect=Exception(RHINO_DOWN),
    ):
        with pytest.raises(ToolError, match="plugin manager") as info:
            await rhino_mcp.mcp.call_tool("boolean_union", {"object_ids": ["a", "b"], "rhino_target": RHINO_TOOL_TARGET})
    # The SDK's UnexpectedToolError subclass is the masking path.
    assert type(info.value) is ToolError
    assert str(info.value) == f"Error executing tool boolean_union: {RHINO_DOWN}"


@pytest.mark.asyncio
async def test_parameter_errors_keep_their_text():
    with pytest.raises(ToolError, match="specify exactly one of id, name") as info:
        await rhino_mcp.mcp.call_tool("delete_object", {"id": "a", "name": "b", "rhino_target": RHINO_TOOL_TARGET})
    assert type(info.value) is ToolError


def test_direct_calls_keep_the_tools_own_exception_types():
    with pytest.raises(ValueError, match="exactly one"):
        delete_object(None, id="a", name="b")


@pytest.mark.parametrize(
    "error_type", [RhinoCommandError, BridgeUnavailable, BridgeResultUnknown]
)
def test_create_layer_preserves_native_failure_without_success_text(error_type):
    error = error_type("Observed native failure")
    with patch("rhino_mcp.tools.create_layer.get_rhino_connection") as connection:
        connection.return_value.send_command.side_effect = error
        with pytest.raises(error_type) as result:
            create_layer(None, name="existing")
    assert result.value is error
    connection.return_value.send_command.assert_called_once_with(
        "create_layer", {"name": "existing"}
    )


@pytest.mark.asyncio
async def test_create_layer_native_failure_is_an_official_mcp_tool_error():
    with patch("rhino_mcp.tools.create_layer.get_rhino_connection") as connection:
        connection.return_value.send_command.side_effect = RhinoCommandError(
            "Layer already exists"
        )
        with pytest.raises(ToolError, match="Layer already exists"):
            await rhino_mcp.mcp.call_tool("create_layer", {"name": "existing", "rhino_target": RHINO_TOOL_TARGET})
    assert connection.return_value.send_command.call_count == 1


@pytest.mark.asyncio
async def test_missing_current_layer_target_is_an_official_mcp_tool_error():
    with patch("rhino_mcp.tools.get_or_set_current_layer.get_rhino_connection") as connection:
        connection.return_value.send_command.side_effect = RhinoCommandError(
            "The Rhino layer was not found."
        )
        with pytest.raises(ToolError, match="Rhino layer was not found"):
            await rhino_mcp.mcp.call_tool("get_or_set_current_layer", {"name": "missing", "rhino_target": RHINO_TOOL_TARGET})
    connection.return_value.send_command.assert_called_once_with(
        "get_or_set_current_layer", {"name": "missing"}
    )
