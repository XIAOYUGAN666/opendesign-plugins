"""V3 metadata startup uses the shared Connector control channel."""

import json
from io import BytesIO

import pytest

from rhino_mcp.build_identity import CONNECTOR_BUILD_ID
from rhino_mcp.managed_bootstrap import read_connector_envelope
from tests.fixtures.bridge_contract import CONTRACT_DIGEST
from tests.fixtures.mcp_client import RHINO_TOOL_TARGET


def metadata_payload():
    from tests.connector.test_managed_bootstrap import _payload

    value = _payload()
    value["mode"] = "metadata"
    return value


def parse(payload):
    return read_connector_envelope(BytesIO(payload))



def test_metadata_startup_accepts_no_bridge_or_local_path():
    envelope = parse(json.dumps(metadata_payload()).encode())
    assert envelope.mode == "metadata"
    assert envelope.nativeContext is None
    assert envelope.binding["packageId"] == "rhino"


@pytest.mark.asyncio
async def test_no_rhino_or_bridge_metadata_is_discoverable():
    from rhino_mcp.server import create_mcp_server
    from tests.fixtures.mcp_client import connected_client

    async with connected_client(create_mcp_server()) as client:
        assert len((await client.list_tools()).tools) == 86
        assert len((await client.list_resources()).resources) == 1
        assert len((await client.list_resource_templates()).resource_templates) == 3
        assert len((await client.list_prompts()).prompts) == 2
        result = await client.call_tool("delete_object", {"all": True, "rhino_target": RHINO_TOOL_TARGET})
        assert result.is_error


@pytest.mark.asyncio
async def test_late_bridge_connection_preserves_frozen_contract():
    from rhino_mcp.bridge import BridgeClient
    from rhino_mcp.server import create_mcp_server
    from tests.fixtures.bridge_contract import FakeBridge, bridge_config
    from tests.fixtures.mcp_client import connected_client

    def respond(command):
        if command["type"] == "describe_capabilities":
            return {
                "status": "success",
                "result": {
                    "version": "0.1.2",
                    "command_count": 2,
                    "commands": [
                        {"name": name, "read_only": True}
                        for name in ("describe_capabilities", "get_document_summary")
                    ],
                    "perception": {"description": "fixture", "envelope_flags": []},
                },
            }
        return {
            "status": "success",
            "result": {
                "meta_data": {"name": None, "tolerance": 0.001, "units": "Meters"},
                "object_count": 0,
                "objects_by_type": {},
                "objects_by_layer": {},
                "layer_count": 0,
                "layer_hierarchy": [],
            },
        }

    with FakeBridge(response=respond) as fake:
        bridge = BridgeClient(bridge_config(fake.endpoint))
        async with connected_client(create_mcp_server(bridge)) as client:
            before = [tool.model_dump() for tool in (await client.list_tools()).tools]
            assert fake.connection_count == 0
            result = await client.call_tool("get_document_summary", {"rhino_target": RHINO_TOOL_TARGET})
            assert not result.is_error
            after = [tool.model_dump() for tool in (await client.list_tools()).tools]
            assert after == before
            assert fake.connection_count == 1
        assert not bridge.is_connected


@pytest.mark.asyncio
async def test_stdio_sessions_discover_independently_without_holding_the_bridge(monkeypatch):
    from contextlib import contextmanager

    from rhino_mcp import stdio_bridge
    from rhino_mcp.bridge import BridgeUnavailable
    from rhino_mcp.server import create_mcp_server
    from tests.fixtures.mcp_client import connected_client

    attempts = []

    @contextmanager
    def unavailable(target, **settings):
        attempts.append("acquired")
        raise BridgeUnavailable("Start Rhino and load the Bridge.")
        yield

    monkeypatch.setattr(stdio_bridge, "await_bridge", unavailable)
    monkeypatch.setattr(stdio_bridge, "resolve_target", lambda *_: stdio_bridge.Target(RHINO_TOOL_TARGET["instance_id"], 1, 1999, "123"))
    first = create_mcp_server(stdio_bridge=stdio_bridge.StdioBridgeSlot())
    second = create_mcp_server(stdio_bridge=stdio_bridge.StdioBridgeSlot())
    async with connected_client(first) as one, connected_client(second) as two:
        assert len((await one.list_tools()).tools) == len((await two.list_tools()).tools) == 86
        assert not attempts
        result = await two.call_tool("get_document_summary", {"rhino_target": RHINO_TOOL_TARGET})
        assert result.is_error
        assert "Start Rhino" in result.content[0].text
        assert attempts == ["acquired"]


@pytest.mark.asyncio
async def test_perception_receipts_survive_a_tool_that_projects_its_bridge_response(monkeypatch):
    from rhino_mcp import server
    from rhino_mcp.bridge import BridgeClient
    from tests.fixtures.bridge_contract import FakeBridge, bridge_config
    from tests.fixtures.mcp_client import connected_client

    monkeypatch.setattr(server.RhinoConnection, "_check_plugin_compatibility", lambda *_: None)
    delta = {"created_count": 1, "deleted_count": 0}
    health = {"checked_count": 1, "invalid_count": 0}
    args = {"type": "BOX", "params": {"width": 1, "length": 1, "height": 1}}
    value = {"id": "a" * 8 + "-aaaa-aaaa-aaaa-" + "a" * 12, "name": "Fixture", "type": "BOX",
             "layer": "Fixture", "color": {"r": 0, "g": 0, "b": 0},
             "bounding_box": [[0, 0, 0], [1, 1, 1]]}
    with FakeBridge(response=lambda _: {"status": "success", "result": {**value, "_delta": delta, "_health": health}}) as fake:
        bridge = BridgeClient(bridge_config(fake.endpoint))
        async with connected_client(server.create_mcp_server(bridge)) as client:
            monkeypatch.setattr(server, "RHINO_PERCEPTION", True)
            result = await client.call_tool("create_object", {**args, "rhino_target": RHINO_TOOL_TARGET})
            assert not result.is_error
            assert json.loads(result.content[-1].text) == {"_delta": delta, "_health": health}
            assert fake.command_frames[-1]["include_health"] is True
            monkeypatch.setattr(server, "RHINO_PERCEPTION", False)
            without_receipt = await client.call_tool("create_object", {**args, "rhino_target": RHINO_TOOL_TARGET})
            assert not without_receipt.is_error and len(without_receipt.content) == 1


@pytest.mark.asyncio
async def test_managed_metadata_never_constructs_bridge(monkeypatch):
    from rhino_mcp import managed_bootstrap
    from tests.fixtures.mcp_client import connected_client

    def forbidden(*args, **kwargs):
        raise AssertionError("metadata constructed a native Bridge transport")

    monkeypatch.setattr(managed_bootstrap, "BridgeClient", forbidden)
    envelope = parse(json.dumps(metadata_payload()).encode())
    server, bridge = managed_bootstrap.create_managed_server(envelope)
    assert bridge is None
    async with connected_client(server) as client:
        assert len((await client.list_tools()).tools) == 86
        assert (await client.call_tool("get_document_summary", {"rhino_target": RHINO_TOOL_TARGET})).is_error


@pytest.mark.asyncio
async def test_typed_execution_context_authenticates_actual_fixture():
    from rhino_mcp.managed_bootstrap import create_managed_server
    from tests.fixtures.bridge_contract import FakeBridge
    from tests.fixtures.mcp_client import connected_client
    from tests.connector.test_managed_bootstrap import _payload

    def respond(command):
        return {
            "status": "success",
            "result": {
                "version": "0.1.2",
                "command_count": 1,
                "commands": [{"name": "describe_capabilities", "read_only": True}],
                "perception": {"description": "fixture", "envelope_flags": []},
            },
        }

    with FakeBridge(response=respond) as fake:
        payload = _payload()
        payload["binding"]["generation"] = 2
        payload["nativePeer"] = {
            "host": "127.0.0.1",
            "port": fake.endpoint[1],
            "token": "test-bridge-token-0123456789abcdef",
            "generation": 1,
            "connectorBuildId": CONNECTOR_BUILD_ID,
            "contractDigest": CONTRACT_DIGEST,
            "softwareInstanceId": "si_fixture",
        }
        envelope = parse(json.dumps(payload).encode())
        server, bridge = create_managed_server(envelope)
        async with connected_client(server) as client:
            assert fake.connection_count == 0
            result = await client.call_tool("describe_capabilities", {"rhino_target": RHINO_TOOL_TARGET})
            assert not result.is_error
            assert bridge.lifecycle_snapshot() == ("idle", 0)
        ready = {"schemaVersion":3,"kind":"ready","binding":envelope.binding,"connectorBuildId":envelope.connectorBuildId,"port":envelope.bind.port}
        assert ready["binding"]["generation"] == 2
        auth = fake.authentication_frames[0]
        assert auth["generation"] == 1
        assert auth["token"] == "test-bridge-token-0123456789abcdef"
        assert auth["token"] != payload["bearerToken"]
        assert auth["connectorBuildId"] == payload["connectorBuildId"]
        assert auth["contractDigest"] == payload["nativePeer"]["contractDigest"]


@pytest.mark.asyncio
async def test_contextless_tool_is_rejected_in_real_metadata_request():
    from rhino_mcp.server import create_mcp_server
    from tests.fixtures.mcp_client import connected_client

    async with connected_client(create_mcp_server()) as client:
        result = await client.call_tool("get_modeling_guidance", {})
        assert result.is_error
        assert "metadata" in str(result.content)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "native_generation,token",
    [
        (2, "test-bridge-token-0123456789abcdef"),
        (1, "expired-bridge-token-0123456789abcdef"),
    ],
)
async def test_untrusted_bridge_lease_rejected_before_engineering_dispatch(
    native_generation, token
):
    from rhino_mcp.managed_bootstrap import create_managed_server
    from tests.fixtures.bridge_contract import FakeBridge
    from tests.fixtures.mcp_client import connected_client
    from tests.connector.test_managed_bootstrap import _payload

    with FakeBridge() as fake:
        payload = _payload()
        payload["binding"]["generation"] = 2
        payload["nativePeer"] = {
            "host": "127.0.0.1",
            "port": fake.endpoint[1],
            "token": token,
            "generation": native_generation,
            "connectorBuildId": CONNECTOR_BUILD_ID,
            "contractDigest": CONTRACT_DIGEST,
            "softwareInstanceId": "si_fixture",
        }
        envelope = parse(json.dumps(payload).encode())
        server, bridge = create_managed_server(envelope)
        async with connected_client(server) as client:
            result = await client.call_tool("describe_capabilities", {"rhino_target": RHINO_TOOL_TARGET})
            assert result.is_error
            assert "rejected" in str(result.content)
            assert bridge.lifecycle_snapshot() == ("idle", 0)
        assert fake.command_frames == []
        assert len(fake.authentication_frames) == 1
        assert fake.authentication_frames[0]["generation"] == native_generation

@pytest.mark.asyncio
async def test_authenticated_mcp_sessions_use_distinct_stable_undo_owners():
    from rhino_mcp.bridge import BridgeClient
    from rhino_mcp.server import create_mcp_server
    from tests.fixtures.bridge_contract import FakeBridge, bridge_config
    from tests.fixtures.mcp_client import connected_client

    owners = []

    def respond(command):
        owners.append(command["session"])
        return {"status": "success", "result": {
            "version": "0.1.21", "command_count": 1,
            "commands": [{"name": "describe_capabilities", "read_only": True}],
            "perception": {"description": "fixture", "envelope_flags": []},
        }}

    with FakeBridge(response=respond) as fake:
        server = create_mcp_server(BridgeClient(bridge_config(fake.endpoint)))
        async with connected_client(server) as first, connected_client(server) as second:
            for client in (first, second, first):
                assert not (await client.call_tool("describe_capabilities", {"rhino_target": RHINO_TOOL_TARGET})).is_error
    assert len(owners) == 3
    assert owners[0] == owners[2] and owners[0] != owners[1]
