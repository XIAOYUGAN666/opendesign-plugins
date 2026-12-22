from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path

import pytest

from rhino_mcp import instances
from rhino_mcp.bridge import BridgeUnavailable


def test_selects_only_the_requested_identity(monkeypatch):
    monkeypatch.setattr(instances, "instances", lambda: [
        ("two", 12, {"port": 2000, "created": "12345"}),
        ("one", 11, {"port": 1999, "created": "12346"}),
        ("unloaded", 13, {}),
        ("stopped", 14, {"status": "stopped", "port": None}),
    ])
    assert instances.resolve_target("two").port == 2000
    assert instances.resolve_target("one").pid == 11
    with pytest.raises(BridgeUnavailable, match="list_rhino_instances"):
        instances.resolve_target("unlisted")
    for identity in ("unloaded", "stopped", "does-not-exist"):
        with pytest.raises(BridgeUnavailable):
            instances.resolve_target(identity)


def test_stale_status_and_reused_process_ids_cannot_resolve_a_listener(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    directory = tmp_path / "RhinoMcpBridge" / "instances"
    directory.mkdir(parents=True)
    file = directory / "11.json"
    now = datetime.now(timezone.utc)
    status = {
        "pid": 11, "created": "12345678", "updatedAt": now.isoformat(), "port": 1999,
        "managementProtocol": 2, "status": "listening", "bridgeVersion": instances.release_version(),
    }
    file.write_text(json.dumps(status), encoding="utf-8")
    assert instances._read_instance(11, 12345678)["port"] == 1999
    assert instances._read_instance(11, 12345679) == {}
    status["managementProtocol"] = 1
    file.write_text(json.dumps(status), encoding="utf-8")
    assert instances._read_instance(11, 12345678) == {}
    status["managementProtocol"] = 2
    status["updatedAt"] = (now - timedelta(seconds=15)).isoformat()
    file.write_text(json.dumps(status), encoding="utf-8")
    assert instances._read_instance(11, 12345678) == {}


def test_status_read_survives_a_concurrent_native_replacement(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    file = tmp_path / "RhinoMcpBridge" / "instances" / "11.json"
    file.parent.mkdir(parents=True)
    status = {
        "pid": 11, "created": "12345678", "updatedAt": datetime.now(timezone.utc).isoformat(),
        "port": 24201, "managementProtocol": 2, "status": "listening",
        "bridgeVersion": instances.release_version(),
    }
    file.write_text(json.dumps(status), encoding="utf-8")
    native_replacement = iter((PermissionError, FileNotFoundError))
    original_open = Path.open

    def racing_open(path, *args, **kwargs):
        if path == file and (failure := next(native_replacement, None)) is not None:
            raise failure(path)
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", racing_open)
    assert instances._read_instance(11, 12345678) == status


@pytest.mark.skipif(os.name != "nt", reason="Windows known folder")
def test_minimal_windows_environment_resolves_the_native_status_directory(monkeypatch):
    expected = instances._local_app_data()
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    assert instances._local_app_data().resolve() == expected.resolve()
