"""Tool annotations are complete and preserve high-risk operation signals."""

from __future__ import annotations

import pytest
from pathlib import Path

import rhino_mcp
from tests.fixtures.mcp_client import connected_client


PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOCAL_HELPER_TOOLS = {
    "get_modeling_guidance",
    "get_module_functions",
    "get_rhinoscript_docs",
    "list_rhinoscript_modules",
    "search_rhinoscript_functions",
}
MANAGEMENT_TOOLS = {
    "list_rhino_instances", "get_rhino_bridge_status", "get_rhino_bridge_version",
    "start_rhino_bridge", "stop_rhino_bridge", "test_rhino_bridge",
}


GH_EVALUATION_TOOLS = {
    "gh_open_document",
    "gh_build_graph",
    "gh_mutate_graph",
    "gh_clear_graph",
    "gh_add_component",
    "gh_update_component",
    "gh_delete_component",
    "gh_layout_components",
    "gh_connect_components",
    "gh_disconnect_components",
    "gh_set_parameter_value",
    "gh_run_solution",
    "gh_expire_solution",
    "gh_capture_preview",
    "gh_clear_canvas",
}
HIGH_RISK_TOOLS = {
    *GH_EVALUATION_TOOLS,
    "run_command",
    "execute_rhinoscript_python_code",
    "execute_rhinocommon_csharp_code",
}
READ_ONLY_TOOLS = {
    "analyze_objects",
    "capture_viewport",
    "describe_capabilities",
    "get_commands",
    "get_context",
    "get_document_summary",
    "inspect_rhino_archive",
    "get_document_pairing",
    "get_modeling_guidance",
    "get_module_functions",
    "get_rhino_bridge_status",
    "get_rhino_bridge_version",
    "get_object_attributes",
    "get_object_info",
    "get_objects",
    "get_rhinoscript_docs",
    "get_selected_objects_info",
    "gh_batch_get_component_type_info",
    "gh_batch_search_components",
    "gh_get_available_components",
    "gh_get_canvas_state",
    "gh_get_component_info",
    "gh_get_component_type_info",
    "gh_get_document_info",
    "gh_get_graph",
    "gh_get_parameter_value",
    "gh_list_component_categories",
    "gh_list_components",
    "gh_search_components",
    "list_rhinoscript_modules",
    "list_rhino_instances",
    "measure_objects",
    "search_rhinoscript_functions",
    "section_profile",
}
DESTRUCTIVE_TOOLS = {
    *GH_EVALUATION_TOOLS,
    "boolean_difference",
    "boolean_intersection",
    "boolean_union",
    "delete_layer",
    "delete_object",
    "execute_rhinocommon_csharp_code",
    "execute_rhinoscript_python_code",
    "redo",
    "run_command",
    "stop_rhino_bridge",
    "test_rhino_bridge",
    "undo",
}


@pytest.mark.asyncio
async def test_program_descriptors_put_the_verified_target_before_large_source():
    async with connected_client(rhino_mcp.mcp) as client:
        tools = {t.name: t.input_schema for t in (await client.list_tools()).tools}
    for name in ("execute_rhinocommon_csharp_code", "execute_rhinoscript_python_code", "run_command"):
        schema = tools[name]
        assert next(iter(schema["properties"])) == schema["required"][0] == "rhino_target"
        target = schema["$defs"]["DocumentTarget"]
        assert set(target["required"]) == {"rhino_document_id", "instance_id"}
        binding = target["properties"]["instance_id"]
        assert binding["minLength"] == binding["maxLength"] == len("si_" + "a" * 64)


def test_context_returns_a_reusable_target_for_the_verified_document(monkeypatch):
    from importlib import import_module
    from unittest.mock import Mock

    from rhino_mcp.bridge import DocumentTarget, EngineeringTarget, engineering_target
    from rhino_mcp.server import _targeted_tool

    context = import_module("rhino_mcp.tools.get_context")
    slot = Mock()
    monkeypatch.setattr(context, "get_rhino_connection", lambda _: slot)
    read = _targeted_tool(context.get_context, "get_context")
    source = {"rhino_document_id": 12, "document_name": "input"}
    slot.send_command.return_value = source
    first = read(None, rhino_target=EngineeringTarget(instance_id="si_" + "3" * 64))
    selected = DocumentTarget.model_validate(first["rhino_target"])
    assert selected.rhino_document_id == 12 and selected.instance_id == "si_" + "3" * 64
    assert selected.gh_document_id is None
    assert "rhino_target" not in source and engineering_target.get() is None
    slot.send_command.return_value = {"rhino_document_id": 88, "document_name": "another"}
    next_value = read(None, rhino_target=EngineeringTarget(instance_id="si_" + "0" * 64))
    assert next_value["rhino_target"] == {"rhino_document_id": 88, "instance_id": "si_" + "0" * 64}
    assert engineering_target.get() is None
    slot.send_command.return_value = {"success": False}
    error = read(None, rhino_target=EngineeringTarget(instance_id="si_" + "0" * 64))
    assert error.is_error and "rhino_target" not in error.structured_content
    assert engineering_target.get() is None


@pytest.mark.asyncio
async def test_every_discovered_tool_has_complete_boolean_annotations() -> None:
    async with connected_client(rhino_mcp.mcp) as client:
        tools = (await client.list_tools()).tools

    assert len(tools) == 89
    for tool in tools:
        assert tool.description and tool.description.strip(), tool.name
        assert tool.annotations is not None, tool.name
        assert isinstance(tool.annotations.read_only_hint, bool), tool.name
        assert isinstance(tool.annotations.destructive_hint, bool), tool.name
        assert isinstance(tool.annotations.idempotent_hint, bool), tool.name
        assert isinstance(tool.annotations.open_world_hint, bool), tool.name

    by_name = {tool.name: tool for tool in tools}
    assert len(by_name) == 89
    command_schema_names = {
        path.stem
        for path in (PROJECT_ROOT.parent / "contracts" / "commands").glob("*.json")
    }
    assert set(by_name) - LOCAL_HELPER_TOOLS - MANAGEMENT_TOOLS == command_schema_names
    assert LOCAL_HELPER_TOOLS <= READ_ONLY_TOOLS
    for name, tool in by_name.items():
        assert ("rhino_target" in tool.input_schema.get("required", [])) == (name in command_schema_names), name
        if name in command_schema_names:
            target = tool.input_schema["properties"]["rhino_target"]
            if "$ref" in target:
                target = tool.input_schema["$defs"][target["$ref"].split("/")[-1]]
            assert "instance_id" in target["required"]
            # The native bridge requires a document for every non-bootstrap operation.
            required = tool.input_schema.get("required", []) + target["required"]
            assert ("rhino_document_id" in required) == (name not in {
                "get_context", "describe_capabilities",
            }), name
        annotations = tool.annotations
        assert annotations.read_only_hint is (name in READ_ONLY_TOOLS), name
        assert annotations.destructive_hint is (name in DESTRUCTIVE_TOOLS), name
        assert annotations.idempotent_hint is (name in READ_ONLY_TOOLS), name
        assert annotations.open_world_hint is (name in HIGH_RISK_TOOLS), name

    assert HIGH_RISK_TOOLS <= by_name.keys()
    for name in HIGH_RISK_TOOLS:
        annotations = by_name[name].annotations
        assert annotations.read_only_hint is False
        assert annotations.destructive_hint is True
        assert annotations.open_world_hint is True
