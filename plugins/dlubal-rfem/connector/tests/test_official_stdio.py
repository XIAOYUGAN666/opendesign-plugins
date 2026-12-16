import json
import os
import sys
from importlib.metadata import version
from pathlib import Path

import pytest
import yaml
from fastmcp import Client
from fastmcp.client.transports import StdioTransport

RFEM_TOOLS = {
    "open_rfem_model",
    "save_rfem_model",
    "health_check",
    "get_rfem_application_info",
    "inspect_rfem_api",
    "write_rfem_model",
    "calculate_rfem_model",
    "read_rfem_results",
    "read_rfem_objects",
    "edit_rfem_objects",
    "get_rfem_execution",
}


@pytest.mark.asyncio
async def test_official_tools_are_listed_without_credentials(tmp_path):
    env = {
        key: os.environ[key]
        for key in ("SystemRoot", "TEMP", "TMP")
        if key in os.environ
    }
    env["PLUGIN_DATA"] = str(tmp_path)
    transport = StdioTransport(
        command=sys.executable,
        args=["-m", "dlubal_mcp.plugin_stdio", "--metadata"],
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
    if name == "rfem-optimizer":
        RFEM_TOOLS_LOCAL = RFEM_TOOLS - {"save_rfem_model", "open_rfem_model"}
    else:
        RFEM_TOOLS_LOCAL = RFEM_TOOLS
    assert sorted(references) == sorted(
        f"mcp__rfem__{name}" for name in RFEM_TOOLS_LOCAL
    )
