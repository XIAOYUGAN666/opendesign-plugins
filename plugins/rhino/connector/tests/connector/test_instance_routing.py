from contextlib import contextmanager
from dataclasses import replace
from time import sleep
from uuid import uuid4

import pytest

from rhino_mcp import instance_management, stdio_bridge
from rhino_mcp.bridge import BridgeClient, BridgeResultUnknown
from rhino_mcp.instances import Target
from rhino_mcp.server import create_mcp_server
from rhino_mcp.tools import instance_tools
from tests.fixtures.bridge_contract import FakeBridge, bridge_config
from tests.fixtures.mcp_client import RHINO_TOOL_TARGET, connected_client


def test_stdio_owns_the_handle_until_process_identity_is_verified():
    import os
    from pathlib import Path

    win32api = pytest.importorskip("win32api")
    process = stdio_bridge._owned_process(os.getpid())
    try:
        assert stdio_bridge._process_image(process) == Path(win32api.GetModuleFileName(0)).resolve()
    finally:
        process.Close()
    assert int(process) == 0


def _capabilities(_command):
    return {"status": "success", "result": {
        "version": "0.1.36", "command_count": 1,
        "commands": [{"name": "describe_capabilities", "read_only": True}],
        "perception": {"description": "fixture", "envelope_flags": []},
    }}


@pytest.mark.parametrize("instance_id", [None, "", 0, False, []])
def test_management_needs_a_concrete_instance_before_dispatch(monkeypatch, instance_id):
    def unexpected(*_):
        pytest.fail("a management command without a selected instance was dispatched")

    monkeypatch.setattr(instance_management, "run_bridge_operation", unexpected)
    result = instance_management.run_action("odstart", {"instanceId": instance_id}, None)
    assert result["type"] == "failed"
    assert result["reason"] == "rhinoInstanceUnavailable"


def test_production_pipe_options_allow_two_live_instances(monkeypatch):
    win32pipe = pytest.importorskip("win32pipe")
    create_pipe = win32pipe.CreateNamedPipe
    target = Target("si_" + "0" * 64, 1, 42001, "fixture")
    pipe_name = r"\\.\pipe\opendesign-rhino-test-" + uuid4().hex

    class PipesOpened(Exception):
        pass

    def open_both(_production_name, *args):
        first = create_pipe(pipe_name, *args)
        try:
            second = create_pipe(pipe_name, *args)
            second.Close()
        finally:
            first.Close()
        raise PipesOpened

    monkeypatch.setattr(stdio_bridge, "installed_rhino", lambda: "fixture-rhino")
    monkeypatch.setattr(stdio_bridge, "monotonic", iter((0, 11)).__next__)
    monkeypatch.setattr(win32pipe, "CreateNamedPipe", open_both)
    with pytest.raises(PipesOpened), stdio_bridge.await_bridge(target):
        pytest.fail("The fixture stops before connecting to Rhino.")


@pytest.mark.asyncio
async def test_fixed_tool_arguments_reject_misrouted_calls_before_dispatch(monkeypatch):
    calls = []
    monkeypatch.setattr(instance_tools, "public_instances", lambda: calls.append("listed") or [])
    monkeypatch.setattr(instance_tools, "_run", lambda *args: calls.append("started") or {})
    server = create_mcp_server(stdio_bridge=stdio_bridge.StdioBridgeSlot())
    args = {"instance_id": RHINO_TOOL_TARGET["instance_id"], "port": 0}
    async with connected_client(server) as client:
        tools = {t.name: t for t in (await client.list_tools()).tools}
        wrong = await client.call_tool("list_rhino_instances", args)
        typo = await client.call_tool("start_rhino_bridge", {**args, "prot": 5})
        assert calls == []
        assert wrong.is_error and typo.is_error
        for name in ("list_rhino_instances", "start_rhino_bridge"):
            assert tools[name].input_schema["additionalProperties"] is False
        assert not (await client.call_tool("list_rhino_instances", {})).is_error
    assert calls == ["listed"]


@pytest.mark.asyncio
async def test_stopped_instance_is_discoverable_and_start_reaches_same_operation_as_settings(monkeypatch):
    instance_id = RHINO_TOOL_TARGET["instance_id"]
    recorded = []

    def operation(action, identity, arguments, expected):
        recorded.append((action, identity, arguments, expected))
        return {"action": action, "success": True, "status": "listening", "port": 42001,
                "output": "Bridge is listening on port 42001."}

    monkeypatch.setattr(instance_management, "instances", lambda: [(instance_id, 1, {"status": "stopped"})])
    monkeypatch.setattr(instance_management, "run_bridge_operation", operation)
    monkeypatch.setattr(instance_tools, "run_bridge_operation", operation)
    monkeypatch.setattr(instance_tools, "installed_rhino", lambda: "fixture-rhino")
    server = create_mcp_server(stdio_bridge=stdio_bridge.StdioBridgeSlot())
    async with connected_client(server) as client:
        listed = await client.call_tool("list_rhino_instances", {})
        assert listed.structured_content["instances"][0]["status"] == "stopped"
        started = await client.call_tool("start_rhino_bridge", {"instance_id": instance_id})
        assert started.structured_content["port"] == 42001
    assert instance_management.run_action("odstart", {"port": 0, "instanceId": instance_id}, "fixture-rhino") == {
        "type": "completed", "output": "Bridge is listening on port 42001.",
    }
    assert recorded == [("odstart", instance_id, {"port": 0}, "fixture-rhino")] * 2


@pytest.mark.asyncio
async def test_explicit_targets_route_to_independent_authenticated_peers(monkeypatch):
    a_id = RHINO_TOOL_TARGET["instance_id"]
    b_id = "si_" + "1" * 64
    server = create_mcp_server(stdio_bridge=stdio_bridge.StdioBridgeSlot())
    with FakeBridge(response=_capabilities) as a, FakeBridge(response=_capabilities) as b:
        peers = {a_id: a, b_id: b}
        monkeypatch.setattr(stdio_bridge, "resolve_target", lambda identity:
                            Target(identity, 1, peers[identity].endpoint[1], "123"))

        @contextmanager
        def acquire(target, **_):
            bridge = BridgeClient(bridge_config(peers[target.identity].endpoint))
            try:
                yield bridge
            finally:
                bridge.disconnect()

        monkeypatch.setattr(stdio_bridge, "await_bridge", acquire)
        async with connected_client(server) as client:
            missing = await client.call_tool("get_context", {})
            assert missing.is_error
            assert not a.command_frames and not b.command_frames
            for identity in (a_id, b_id, a_id):
                result = await client.call_tool("describe_capabilities", {"rhino_target": {"instance_id": identity}})
                assert not result.is_error, result
        assert len(a.command_frames) == 2 and len(b.command_frames) == 1
        assert a.connection_count == b.connection_count == 1
        assert all(frame["target"]["instance_id"] == a_id for frame in a.command_frames)
        assert b.command_frames[0]["target"]["instance_id"] == b_id


@pytest.mark.asyncio
async def test_unconfirmed_instance_does_not_route_against_a_different_instance(monkeypatch):
    a_id = RHINO_TOOL_TARGET["instance_id"]
    b_id = "si_" + "1" * 64
    server = create_mcp_server(stdio_bridge=stdio_bridge.StdioBridgeSlot())
    with FakeBridge(response=_capabilities) as b:
        monkeypatch.setattr(stdio_bridge, "resolve_target", lambda identity:
                            Target(identity, 1, b.endpoint[1], "123"))

        @contextmanager
        def acquire(target, **_):
            if target.identity == a_id:
                raise BridgeResultUnknown("A previous Rhino result remains unknown.")
            bridge = BridgeClient(bridge_config(b.endpoint))
            try:
                yield bridge
            finally:
                bridge.disconnect()

        monkeypatch.setattr(stdio_bridge, "await_bridge", acquire)
        async with connected_client(server) as client:
            a_result = await client.call_tool("describe_capabilities", {"rhino_target": {"instance_id": a_id}})
            b_result = await client.call_tool("describe_capabilities", {"rhino_target": {"instance_id": b_id}})
        assert a_result.is_error and not b_result.is_error
        assert len(b.command_frames) == 1
        assert b.command_frames[0]["target"]["instance_id"] == b_id


@pytest.mark.asyncio
async def test_timeout_fetches_the_original_pairing_reply_and_continues(monkeypatch):
    instance_id = RHINO_TOOL_TARGET["instance_id"]
    receipt = {"status": "success", "result": {"revision": "A"*64, "length":4}}
    script_request_id = None

    def respond(frame):
        nonlocal script_request_id
        if frame["type"] == "describe_capabilities":
            reply = _capabilities(frame)
            reply["result"]["commands"].append({"name": "set_document_pairing", "read_only": False})
            reply["result"]["command_count"] = 2
            return reply
        if frame["type"] == "set_document_pairing":
            script_request_id = frame["request_id"]
            sleep(0.9)
            return receipt
        assert frame == {"type": "lastCommandResult", "request_id": script_request_id}
        return receipt

    with FakeBridge(response=respond) as peer:
        monkeypatch.setattr(stdio_bridge, "resolve_target", lambda identity: Target(identity, 1, peer.endpoint[1], "123"))

        @contextmanager
        def acquire(_target, **_):
            config = replace(bridge_config(peer.endpoint), timeout_seconds=0.65)
            bridge = BridgeClient(config, recover_timeouts=True)
            try:
                yield bridge
            finally:
                bridge.disconnect()

        monkeypatch.setattr(stdio_bridge, "await_bridge", acquire)
        server = create_mcp_server(stdio_bridge=stdio_bridge.StdioBridgeSlot())
        async with connected_client(server) as client:
            result = await client.call_tool("set_document_pairing", {
                "rhino_document_id": 1, "key":"OD.HandoffRevision", "expected_revision":"0"*64, "value":"rev1", "rhino_target": {"instance_id": instance_id},
            })
            assert not result.is_error, result
            assert "A"*64 in str(result.content)
            following = await client.call_tool("describe_capabilities", {"rhino_target": {"instance_id": instance_id}})
            assert not following.is_error, following
        assert [frame["type"] for frame in peer.command_frames] == [
            "describe_capabilities", "set_document_pairing", "lastCommandResult", "describe_capabilities",
        ]
        assert peer.connection_count == 2
        assert peer.command_frames[1]["target"] == RHINO_TOOL_TARGET


async def test_conflicting_top_level_and_target_document_ids_never_dispatch(monkeypatch):
    with FakeBridge(response=_capabilities) as peer:
        server = create_mcp_server(BridgeClient(bridge_config(peer.endpoint)))
        async with connected_client(server) as client:
            result = await client.call_tool("set_document_pairing", {
                "rhino_document_id": 2, "key":"OD.HandoffRevision", "expected_revision":"0"*64,
                "value":"rev1", "rhino_target": RHINO_TOOL_TARGET,
            })
            assert result.is_error and "rhino_document_id" in str(result.content)
        assert not peer.command_frames
