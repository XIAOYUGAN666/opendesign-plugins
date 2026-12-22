import json
from pathlib import Path
import unittest

from scripts.verify_artifact import verify_tool_capabilities


class TestToolCapabilities(unittest.TestCase):
    def test_development_roots_have_callable_programs(self):
        root = Path(__file__).resolve().parents[1]
        for name in ["rhino", "dlubal-rfem"]:
            plugin = json.loads((root / "plugins" / name / "plugin.json").read_bytes())
            desktop = plugin["extensions"]["ai.opendesign.desktop"]
            self.assertNotIn("fileOperations", desktop)
            self.assertTrue(any("program" in tool for tool in desktop["toolCapabilities"]["tools"]))

    def test_declared_timeout_only_applies_to_an_existing_service(self):
        servers = {"authored": {"type": "stdio"}}
        verify_tool_capabilities([], servers, [], timeouts={"authored": {"startupSeconds": 50}})
        with self.assertRaisesRegex(ValueError, "invalidConnectorTimeout"):
            verify_tool_capabilities([], servers, [], timeouts={"other": {"startupSeconds": 50}})

    def test_undeclared_mcp_and_drift(self):
        tools = [{"name": "call", "inputSchema":{"properties":{"cmd":{"type":"string"}}}}]
        servers = {"new": {"type":"stdio"}}
        entry = {"server":"new", "tool":"call", "program":{"parameter":"cmd","language":"R"}}
        verify_tool_capabilities([], servers, tools)
        verify_tool_capabilities([entry], servers, tools)
        for entries in [[entry, entry], [{**entry, "tool":"missing"}],
                        [{**entry,"related":["absent"]}],
                        [{**entry,"files":[{"parameter":"cmd","access":"read"}]}],
                        [{**entry,"receipt":{"queryTool":"absent"}}]]:
            with self.assertRaises(ValueError):
                verify_tool_capabilities(entries, servers, tools)

    def test_no_local_paths_on_remote_connection(self):
        with self.assertRaises(ValueError):
            verify_tool_capabilities(
                [{"server":"net","tool":"call","files":[{"parameter":"src","access":"read"}]}],
                {"net":{"type":"http"}}, [{"name":"call","inputSchema":{"properties":{"src":{}}}}]
            )

    def test_status_tools_must_be_declared_read_only_in_the_same_server(self):
        receipt = {"queryTool": "status", "idParameter": "req", "stateField": "state"}
        run = {"tool":"run","server":"a","receipt":receipt}
        query = {**run,"tool":"status"}
        servers = {"a":{"type":"stdio"}}
        schema = {"properties":{"req":{"type":"string"}}}
        tool = {"name":"run","inputSchema":schema}
        read = {"name":"status","inputSchema":schema,"annotations":{"readOnlyHint":True}}
        verify_tool_capabilities([run,query],servers,[tool,read])
        with self.assertRaises(ValueError):
            verify_tool_capabilities([run],servers,[tool,read])
        with self.assertRaises(ValueError):
            verify_tool_capabilities([run,query],servers,[tool,{**read,"annotations":{}}])
        with self.assertRaises(ValueError):
            verify_tool_capabilities([{**run,"targets":["req.missing"]},query],servers,[tool,read])
