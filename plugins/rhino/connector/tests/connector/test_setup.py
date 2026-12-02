from rhino_mcp import instances, stdio_bridge
from rhino_mcp.setup import diagnose_bridge, diagnose_connection


def test_setup_reports_unloaded_bridge():
    assert diagnose_bridge(rhino_running=False, bridge_ready=False)["reason"] == "softwareNotRunning"
    assert diagnose_bridge(rhino_running=True, bridge_ready=False)["reason"] == "bridgeNotLoaded"
    assert diagnose_bridge(rhino_running=True, bridge_ready=True)["type"] == "completed"


def test_setup_reports_a_stopped_bridge_without_opening_an_engineering_connection(monkeypatch):
    monkeypatch.setattr(instances, "instances", lambda: [("test", 1, {"status": "stopped", "port": None})])
    monkeypatch.setattr(stdio_bridge, "await_bridge", lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError()))
    result = diagnose_connection()
    assert result["type"] == "completed"
    assert "待启动 1" in result["message"]
