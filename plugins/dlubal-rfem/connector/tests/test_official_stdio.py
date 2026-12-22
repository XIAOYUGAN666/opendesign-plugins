import hashlib
import json
import os
import sys
from importlib.metadata import version
from pathlib import Path

import pytest
import yaml
from fastmcp import Client
from fastmcp.client.transports import StdioTransport

from dlubal_mcp.core.catalog import canonical_json, normalize_tools

RFEM_TOOLS = {
    "open_rfem_model",
    "save_rfem_model",
    "health_check",
    "get_rfem_application_info",
    "inspect_rfem_api",
    "write_rfem_model",
    "calculate_rfem_model",
    "run_rfem_script",
    "read_rfem_results",
    "read_rfem_objects",
    "edit_rfem_objects",
    "get_rfem_execution",
}


@pytest.mark.asyncio
async def test_official_tools_are_listed_without_credentials(tmp_path):
    from dlubal_mcp.plugin_stdio import _OPTIONAL_ID, _WRITES

    env = {
        key: os.environ[key]
        for key in ("SystemRoot", "TEMP", "TMP")
        if key in os.environ
    }
    env["PLUGIN_DATA"] = str(tmp_path)
    transport = StdioTransport(
        command=sys.executable,
        args=["-B", "-m", "dlubal_mcp.plugin_stdio", "--metadata"],
        env=env,
        cwd=Path.cwd(),
    )
    async with Client(transport, timeout=15) as client:
        tools = {t.name: t for t in await client.list_tools()}
        assert tools.keys() == RFEM_TOOLS
        readonly = {
            name
            for name, tool in tools.items()
            if tool.annotations is not None and tool.annotations.readOnlyHint is True
        }
        assert readonly == {
            "health_check",
            "get_rfem_application_info",
            "get_rfem_execution",
            "inspect_rfem_api",
            "read_rfem_results",
            "read_rfem_objects",
        }
        assert "execution_id" in tools["edit_rfem_objects"].inputSchema["properties"]
        script = tools["run_rfem_script"]
        assert script.inputSchema["required"] == ["code"]
        assert {"code", "execution_id", "model_guid", "context_id"} <= set(
            script.inputSchema["properties"]
        )
        assert script.annotations.destructiveHint is True
        fixture = json.loads(
            (Path(__file__).parent / "fixtures/tool-catalog-v1.json").read_bytes()
        )
        actual = normalize_tools(
            [
                tool.model_dump(mode="json", by_alias=True, exclude_none=True)
                for tool in tools.values()
            ]
        )
        assert (
            fixture["sourceSha256"]
            == hashlib.sha256(canonical_json(actual)).hexdigest()
        )
        assert fixture["tools"] == actual
        manifest = json.loads(
            (Path(__file__).resolve().parents[2] / "plugin.json").read_bytes()
        )
        declared = manifest["extensions"]["ai.opendesign.desktop"]["toolCapabilities"][
            "tools"
        ]
        assert {entry["tool"] for entry in declared if "program" in entry} == {
            "run_rfem_script"
        }
        assert {entry["tool"] for entry in declared if "receipt" in entry} == {
            name
            for name, tool in tools.items()
            if "execution_id" in tool.inputSchema["properties"]
        }
        assert _WRITES == RFEM_TOOLS - readonly
        assert {
            entry["tool"]
            for entry in declared
            if "model_guid" in entry.get("targets", [])
        } == {
            name
            for name, tool in tools.items()
            if "model_guid" in tool.inputSchema["properties"]
        }
        assert "model_guid" in tools["read_rfem_objects"].inputSchema["required"]
        assert "model_guid" not in tools["read_rfem_results"].inputSchema["required"]
        assert _OPTIONAL_ID == {
            name
            for name in _WRITES
            if "execution_id" not in tools[name].inputSchema["required"]
        }
        for entry in declared:
            schema = tools[entry["tool"]].inputSchema["properties"]
            assert all(target in schema for target in entry.get("targets", []))
            if "receipt" not in entry:
                assert entry["tool"] in {"read_rfem_objects", "read_rfem_results"}
                continue
            receipt = entry["receipt"]
            assert receipt["idParameter"] == receipt["idField"] == "execution_id"
            assert receipt["idParameter"] in schema
            assert receipt["busyIdField"] == "active_execution_id"
            assert receipt["stateField"] == "state"
            assert receipt["queryTool"] == "get_rfem_execution"
            if "program" in entry:
                assert entry["program"]["parameter"] == "code"
        refused = await client.call_tool(
            "run_rfem_script", {"code": "print(1)"}, raise_on_error=False
        )
        assert refused.is_error and "metadataOnly" in refused.content[0].text
        result = await client.call_tool(
            "get_rfem_application_info", {}, raise_on_error=False
        )
        assert result.is_error
    assert version("fastmcp").startswith("2.")
    assert not (tmp_path / "config.ini").exists()


@pytest.mark.parametrize("name", ["rfem-analyst", "rfem-optimizer"])
def test_rfem_role_scopes(name):
    root = Path(__file__).resolve().parents[2]
    manifest = json.loads((root / "plugin.json").read_bytes())
    role_path = f"agents/{name}.md"
    assert manifest["extensions"]["ai.opendesign.desktop"].get("agents") == {
        "schemaVersion": 1,
        "files": ["agents/rfem-analyst.md", "agents/rfem-optimizer.md"],
    }
    role = (root / role_path).read_text(encoding="utf-8")
    metadata = yaml.safe_load(role.split("---", 2)[1])
    assert metadata["name"] == name
    assert metadata["model"] == "inherit"
    references = [reference.strip() for reference in metadata["tools"].split(",")]
    assert sorted(references) == sorted(f"mcp__rfem__{tool}" for tool in RFEM_TOOLS)
    assert {item.strip() for item in metadata["capabilities"].split(",")} == {
        "workspace.read",
        "workspace.write",
        "workspace.execute",
        "web.read",
    }


@pytest.mark.parametrize(
    "flag, expected_error",
    [("false", "scriptsDisabled"), ("true", "softwarePreparationRequired")],
)
async def test_stdio_script_availability_before_software_setup(
    tmp_path, flag, expected_error
):
    transport = StdioTransport(
        command=sys.executable,
        args=["-B", "-m", "dlubal_mcp.plugin_stdio"],
        env={"PLUGIN_DATA": str(tmp_path), "DLUBAL_MCP_ALLOW_SCRIPTS": flag},
        cwd=Path.cwd(),
    )
    async with Client(transport, timeout=30) as client:
        names = {t.name for t in await client.list_tools()}
        assert names == (
            RFEM_TOOLS if flag == "true" else RFEM_TOOLS - {"run_rfem_script"}
        )
        result = await client.call_tool(
            "run_rfem_script", {"code": "print(1)"}, raise_on_error=False
        )
        assert result.is_error and expected_error in result.content[0].text
        assert result.structured_content["state"] == "rejected"
        assert result.structured_content["execution_id"]
