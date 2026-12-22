"""Exercise real MCP dispatch across the managed connection and stdio paths."""

from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import pytest

from rhino_mcp import stdio_bridge
from rhino_mcp.bridge import BridgeClient
from rhino_mcp.instances import Target
from rhino_mcp.managed_bootstrap import create_managed_server, read_connector_envelope
from rhino_mcp.server import create_mcp_server
from tests.connector.test_managed_bootstrap import _payload
from tests.fixtures.bridge_contract import (
    CONNECTOR_BUILD_ID,
    CONTRACT_DIGEST,
    FakeBridge,
    TOKEN,
    bridge_config,
)
from tests.fixtures.mcp_client import RHINO_TOOL_TARGET, connected_client


PYTHON = "execute_rhinoscript_python_code"
CSHARP = "execute_rhinocommon_csharp_code"
PROGRAMS = {
    PYTHON: ("RHINO_MCP_ENABLE_RHINOSCRIPT", {"code": "print('changed')"}),
    CSHARP: ("RHINO_MCP_ENABLE_CSHARP", {"code": 'output.AppendLine("changed");'}),
    "run_command": ("RHINO_MCP_ENABLE_RUN_COMMAND", {"command": "_SelNone"}),
}
TARGET = {**RHINO_TOOL_TARGET, "gh_document_id": "0cc3c78b-52ac-45a4-b34f-1067a29dfb52"}


def _peer(*replies):
    responses = iter(replies)

    def respond(frame):
        if frame["type"] == "describe_capabilities":
            return {
                "status": "success",
                "result": {
                    "version": "0.1.2",
                    "command_count": len(PROGRAMS),
                    "commands": [
                        {"name": name, "read_only": False, "supports_dry_run": False}
                        for name in PROGRAMS
                    ],
                    "perception": {"description": "fixture", "envelope_flags": []},
                },
            }
        return next(responses)

    return FakeBridge(response=respond)


def _server(monkeypatch, peer, *, stdio=True):
    if not stdio:
        payload = _payload()
        payload["nativePeer"] = {
            "host": "127.0.0.1",
            "port": peer.endpoint[1],
            "generation": 1,
            "token": TOKEN,
            "connectorBuildId": CONNECTOR_BUILD_ID,
            "contractDigest": CONTRACT_DIGEST,
            "softwareInstanceId": TARGET["instance_id"],
        }
        server, _ = create_managed_server(
            read_connector_envelope(BytesIO(json.dumps(payload).encode()))
        )
        return server

    @contextmanager
    def acquire(_target, **_):
        bridge = BridgeClient(bridge_config(peer.endpoint), recover_timeouts=True)
        try:
            yield bridge
        finally:
            bridge.disconnect()

    monkeypatch.setattr(
        stdio_bridge,
        "resolve_target",
        lambda identity: Target(identity, 1, peer.endpoint[1], "123"),
    )
    monkeypatch.setattr(stdio_bridge, "await_bridge", acquire)
    return create_mcp_server(stdio_bridge=stdio_bridge.StdioBridgeSlot())


@pytest.mark.parametrize("name", [PYTHON, CSHARP])
@pytest.mark.parametrize("stdio", [True, False])
async def test_script_arguments_reach_native_as_data_separate_from_source(monkeypatch, name, stdio):
    payload = {**PROGRAMS[name][1], "argv": ["preview", "构件 \"A\"", "a\nb", "", "x);"]}
    with _peer({"status": "success", "result": {"success": True, "output": "ok"}}) as peer:
        async with connected_client(_server(monkeypatch, peer, stdio=stdio)) as client:
            result = await client.call_tool(name, {**payload, "rhino_target": TARGET})
            assert not result.is_error, result
            assert result.structured_content["code_sha256"] == sha256(payload["code"].encode()).hexdigest()
        assert peer.command_frames[-1]["params"] == payload


@pytest.mark.parametrize("name", [PYTHON, CSHARP])
async def test_program_archive_references_use_bound_reads_in_order(monkeypatch, name):
    from rhino_mcp.tools import model_document_files

    tickets = {
        "ref-1": r"D:\bound\one.3dm",
        "ref-2": r"D:\bound\two.3dm",
    }

    def redeem(value, suffix):
        if suffix != ".3dm" or value not in tickets:
            raise ValueError("sensitive ticket error")
        return tickets[value]

    monkeypatch.setattr(model_document_files, "_native_path", redeem)
    payload = {**PROGRAMS[name][1], "argv": ["ref-1"], "archive_files": list(tickets)}
    with _peer({"status": "success", "result": {"success": True, "output": "ok"}}) as peer:
        async with connected_client(_server(monkeypatch, peer, stdio=False)) as client:
            response = await client.call_tool(name, {**payload, "rhino_target": TARGET})
            assert not response.is_error, response
            assert not any(x in str(response.content) for x in ["bound", "ref-1", "ref-2"])
            assert peer.command_frames[-1]["params"] == {**payload, "archive_files": list(tickets.values())}
            count = len(peer.command_frames)
            denied = await client.call_tool(
                name, {**payload, "archive_files": ["ref-1", "stale-file"], "rhino_target": TARGET}
            )
            assert denied.is_error and denied.structured_content["category"] == "invalid_argument"
            assert "sensitive ticket" not in str(denied.content)
            assert len(peer.command_frames) == count


@pytest.mark.parametrize("name", PROGRAMS)
@pytest.mark.parametrize("stdio", [True, False])
async def test_managed_scripts_are_listed_and_run_once_with_the_bound_document(
    monkeypatch, name, stdio
):
    arguments = PROGRAMS[name][1]
    with _peer(
        {"status": "success", "result": {"success": True, "output": "changed"}}
    ) as peer:
        async with connected_client(_server(monkeypatch, peer, stdio=stdio)) as client:
            tools = {tool.name: tool for tool in (await client.list_tools()).tools}
            assert tools[name].annotations.open_world_hint
            result = await client.call_tool(name, {**arguments, "rhino_target": TARGET})
            assert not result.is_error, result
            assert result.structured_content["output"] == "changed"
            assert result.structured_content["category"] == "completed"
            assert result.structured_content["target"] == TARGET
            assert (
                result.structured_content["code_sha256"]
                == sha256(next(iter(arguments.values())).encode()).hexdigest()
            )
        assert [frame["type"] for frame in peer.command_frames] == [
            "describe_capabilities",
            name,
        ]
        assert peer.command_frames[-1]["params"] == (
            {**arguments, "echo": False} if name == "run_command" else arguments
        )
        assert peer.command_frames[-1]["target"] == TARGET
        assert peer.command_frames[-1]["request_id"]


@pytest.mark.parametrize("name", PROGRAMS)
async def test_disabled_program_is_removed_and_a_stale_call_explains_why(
    monkeypatch, name
):
    flag, arguments = PROGRAMS[name]
    monkeypatch.setenv(flag, " off ")
    with _peer() as peer:
        async with connected_client(_server(monkeypatch, peer)) as client:
            tools = {tool.name for tool in (await client.list_tools()).tools}
            assert tools.intersection(PROGRAMS) == set(PROGRAMS) - {name}
            result = await client.call_tool(name, {**arguments, "rhino_target": TARGET})
            assert result.is_error and flag in str(result.content)
        assert not peer.command_frames


@pytest.mark.parametrize("name", PROGRAMS)
async def test_omitted_document_never_reaches_native_code(monkeypatch, name):
    with _peer({"status": "success", "result": {"success": True}}) as peer:
        async with connected_client(_server(monkeypatch, peer)) as client:
            incomplete = {"instance_id": TARGET["instance_id"]}
            result = await client.call_tool(
                name, {**PROGRAMS[name][1], "rhino_target": incomplete}
            )
            assert result.is_error and "rhino_document_id" in str(result.content)
            assert result.structured_content["category"] == "invalid_argument"
            assert result.structured_content["success"] is False
        assert not peer.command_frames


def declared_receipt(name):
    plugin = Path(__file__).resolve().parents[3] / "plugin.json"
    extension = json.loads(plugin.read_bytes())["extensions"]["ai.opendesign.desktop"]
    entries = extension["toolCapabilities"]["tools"]
    return next(item["receipt"] for item in entries if item["tool"] == name)


async def test_declared_targets_match_the_complete_runtime_catalog():
    plugin = Path(__file__).resolve().parents[3] / "plugin.json"
    extension = json.loads(plugin.read_bytes())["extensions"]["ai.opendesign.desktop"]
    entries = extension["toolCapabilities"]["tools"]
    indexed = {entry["tool"]: entry for entry in entries}
    assert len(indexed) == len(entries)
    async with connected_client(create_mcp_server()) as client:
        tools = {tool.name: tool for tool in (await client.list_tools()).tools}
    assert indexed.keys() <= tools.keys()
    for name, tool in tools.items():
        schema = tool.input_schema
        props = schema["properties"]
        if "rhino_target" in props:
            definition = props["rhino_target"]["$ref"].split("/")[-1]
            inner = schema["$defs"][definition]["properties"]
            assert {
                "instance_id",
                "rhino_document_id",
                "gh_document_id",
            } <= inner.keys()
            # Top-level GH instance IDs identify components, never the application.
            assert indexed[name]["instance"] == "rhino_target.instance_id"
            if name == "inspect_rhino_archive":
                # The instance locates the binary reader. A disk read cannot
                # validate an unrelated unsaved change in that active document.
                assert indexed[name]["targets"] == []
                assert indexed[name]["files"] == [
                    {"parameter": "file_path", "access": "read", "suffixes": [".3dm"]}
                ]
                assert tool.annotations.read_only_hint is True
                continue
            direct = {"rhino_document_id", "gh_document_id"} & props.keys()
            assert set(indexed[name]["targets"]) == {
                "rhino_target.rhino_document_id",
                "rhino_target.gh_document_id",
                *direct,
            }
        elif "instance_id" in props:
            assert props["instance_id"]["pattern"] == "^si_[0-9a-f]{64}$"
            assert indexed[name]["instance"] == "instance_id"
            assert not indexed[name].get("targets")
        else:
            assert name not in indexed
    for name, field in {
        "get_context": "rhino_document_id",
        "gh_create_document": "document_id",
        "gh_get_document_info": "document_id",
        "gh_build_graph": "diagnostics.document_id",
        "gh_mutate_graph": "diagnostics.document_id",
    }.items():
        assert "result" in tools[name].output_schema["properties"]
        assert indexed[name]["resultTargets"] == ["result." + field]
    for name in PROGRAMS:
        assert {"open_rhino_document", "save_rhino_document"} <= set(indexed[name]["related"])
    assert indexed["save_rhino_document"]["related"] == ["inspect_rhino_archive"]
    for name in ("open_rhino_document", "gh_open_document"):
        assert indexed[name]["readbackField"] == "opened_from_disk"
    for name in ("open_rhino_document", "save_rhino_document"):
        assert indexed[name]["resultTargets"] == ["rhino_document_id"]
    for name in ("gh_open_document", "gh_save_document"):
        assert indexed[name]["resultTargets"] == ["gh_document_id"]
    assert set(indexed["gh_apply_outputs"]["resultTargets"]) == {
        "rhino_document_id",
        "gh_document_id",
    }
    for name in (*PROGRAMS, "get_document_summary", "get_objects", "gh_run_solution"):
        assert not indexed[name].get("resultTargets")


@pytest.mark.parametrize("name", PROGRAMS)
def test_manifest_reports_only_confirmed_preflight_failures_as_not_dispatched(name):
    receipt = declared_receipt(name)
    assert receipt["stateField"] == "category"
    for code in (
        "rhinoDocumentChanged",
        "rhinoInstanceChanged",
        "grasshopperDocumentChanged",
        "rhinoDocumentRequired",
        "grasshopperDocumentRequired",
        "invalidParameters",
        "invalid_argument",
        "undoUnavailable",
        "contractViolation",
    ):
        assert receipt["states"][code] == "rejected"
        assert receipt["phases"][code] == "not_dispatched"
    for code in (
        "noActiveDocument",
        "noActiveGrasshopperDocument",
        "scriptRuntimeUnavailable",
        "unsupportedCommand",
        "schemaInfrastructureError",
        "bridgeProtocolError",
        "bridgeUnavailable",
    ):
        assert receipt["states"][code] == "rejected"
        assert receipt["phases"][code] == "unbound"
    for code in ("disabled", "documentReadOnly", "bridgeRejected"):
        assert receipt["states"][code] == "rejected"
        assert receipt["phases"][code] == "permission"
    assert receipt["states"]["bridgeBusy"] == "busy"
    assert receipt["phases"]["bridgeBusy"] == "not_dispatched"
    assert receipt["states"]["completed"] == "succeeded"
    assert receipt["states"]["compilationError"] == "failed"
    assert receipt["phases"]["compilationError"] == "compilation"
    assert receipt["states"]["runtimeError"] == "failed"
    assert receipt["phases"]["runtimeError"] == "execution"
    assert receipt["states"]["cancelled"] == "cancelled"
    for code in (
        "resultUnknown",
        "nativeCommandFailed",
        "rhino_error",
        "rhinoCommandError",
    ):
        assert receipt["states"][code] == "unknown"
        assert receipt["phases"][code] != "not_dispatched"


@pytest.mark.parametrize("name", PROGRAMS)
async def test_missing_bridge_and_unavailable_capability_return_structured_rejections(
    monkeypatch,
    name,
):
    arguments = {**PROGRAMS[name][1], "rhino_target": TARGET}
    async with connected_client(create_mcp_server()) as client:
        unavailable = await client.call_tool(name, arguments)
        assert unavailable.is_error
        assert unavailable.structured_content["category"] == "bridgeUnavailable"

    def respond(frame):
        assert frame["type"] == "describe_capabilities"
        return {
            "status": "success",
            "result": {
                "version": "0.2.0",
                "command_count": 1,
                "commands": [{"name": "get_context", "read_only": True}],
                "perception": {"description": "fixture", "envelope_flags": []},
            },
        }

    with FakeBridge(response=respond) as peer:
        async with connected_client(_server(monkeypatch, peer)) as client:
            unsupported = await client.call_tool(name, arguments)
            assert unsupported.is_error
            assert unsupported.structured_content["category"] == "unsupportedCommand"
            assert unsupported.structured_content["success"] is False
        assert [frame["type"] for frame in peer.command_frames] == [
            "describe_capabilities"
        ]


@pytest.mark.parametrize("name", PROGRAMS)
@pytest.mark.parametrize(
    "category", ["rhinoDocumentChanged", "rhinoInstanceChanged", "documentReadOnly"]
)
async def test_real_native_rejections_match_the_signed_declaration(
    monkeypatch, name, category
):
    with _peer(
        {"status": "error", "category": category, "message": "Verify target"}
    ) as peer:
        async with connected_client(_server(monkeypatch, peer)) as client:
            result = await client.call_tool(
                name, {**PROGRAMS[name][1], "rhino_target": TARGET}
            )
        assert result.is_error and result.structured_content["category"] == category
        assert declared_receipt(name)["states"][category] == "rejected"
        if category == "documentReadOnly":
            hint = result.structured_content["guidance"]
            assert "save_rhino_document" in hint and "save_as" in hint
            assert "get_context" in hint


@pytest.mark.parametrize("name", PROGRAMS)
@pytest.mark.parametrize("category", ["undoRecordFailed", "rollbackFailed"])
async def test_closed_callback_still_requires_inspection_of_partial_changes(
    monkeypatch, name, category
):
    with _peer({"status": "error", "category": category, "message": "Undo failed"}) as peer:
        async with connected_client(_server(monkeypatch, peer)) as client:
            result = await client.call_tool(
                name, {**PROGRAMS[name][1], "rhino_target": TARGET}
            )
        assert result.is_error and result.structured_content["category"] == category
        receipt = declared_receipt(name)
        assert receipt["states"][category] == "failed"
        assert receipt["phases"][category] == "partial"
        assert "get_context" in result.structured_content["guidance"]
        assert "do not replay" in result.structured_content["guidance"].lower()
        assert len(peer.command_frames) == 2


async def test_stdio_invalid_peer_does_not_send_a_program_or_echo_internal_details(
    monkeypatch,
):
    @contextmanager
    def invalid_peer(*_args, **_kwargs):
        raise ValueError("PRIVATE_HANDSHAKE_DATA")
        yield

    with _peer() as peer:
        server = _server(monkeypatch, peer)
        monkeypatch.setattr(stdio_bridge, "await_bridge", invalid_peer)
        async with connected_client(server) as client:
            result = await client.call_tool(
                PYTHON, {**PROGRAMS[PYTHON][1], "rhino_target": TARGET}
            )
        assert result.is_error
        assert result.structured_content["category"] == "bridgeRejected"
        assert "PRIVATE_HANDSHAKE_DATA" not in str(result)
        assert not peer.command_frames


@pytest.mark.parametrize("success", [True, False])
async def test_run_command_projects_the_native_success_flag_into_an_operation_receipt(monkeypatch, success):
    with _peer(
        {"status": "success", "result": {"success": success, "output": "done"}}
    ) as peer:
        async with connected_client(_server(monkeypatch, peer)) as client:
            result = await client.call_tool(
                "run_command", {"command": "_SelNone", "rhino_target": TARGET}
            )
        assert result.is_error is not success
        code = result.structured_content["category"]
        assert code == ("completed" if success else "runtimeError")
        assert declared_receipt("run_command")["states"][code] == (
            "succeeded" if success else "failed"
        )


@pytest.mark.parametrize("name", PROGRAMS)
async def test_native_false_preserves_partial_output_as_a_tool_error(monkeypatch, name):
    failure = {
        "success": False,
        "category": "runtimeError",
        "output": "changed 2",
        "message": "InvalidOperationException: missing layer",
        "line": 7,
        "column": 3,
        "_delta": {"created_ids": ["new"]},
    }
    with _peer({"status": "success", "result": failure}) as peer:
        async with connected_client(_server(monkeypatch, peer)) as client:
            result = await client.call_tool(
                name, {**PROGRAMS[name][1], "rhino_target": TARGET}
            )
            assert result.is_error
            assert result.structured_content is not None
            assert failure.items() <= result.structured_content.items()
            assert "get_context" in result.structured_content["guidance"]
            assert "changed 2" in str(result.content)
        assert len(peer.command_frames) == 2


async def test_compilation_failure_allows_a_corrected_call_on_the_same_document(
    monkeypatch,
):
    with _peer(
        {
            "status": "success",
            "result": {
                "success": False,
                "category": "compilationError",
                "line": 2,
                "column": 1,
                "message": "CS0103: Unknown identifier",
                "output": "",
            },
        },
        {"status": "success", "result": {"success": True, "output": "fixed"}},
    ) as peer:
        async with connected_client(_server(monkeypatch, peer)) as client:
            failed = await client.call_tool(
                CSHARP, {"code": "\nx();", "rhino_target": TARGET}
            )
            assert failed.is_error
            assert (
                "CS0103" in str(failed.content)
                and failed.structured_content["line"] == 2
            )
            assert "compile" in failed.structured_content["guidance"].lower()
            corrected = await client.call_tool(
                CSHARP, {**PROGRAMS[CSHARP][1], "rhino_target": TARGET}
            )
            assert (
                not corrected.is_error
                and corrected.structured_content["output"] == "fixed"
            )
            assert (
                corrected.structured_content["code_sha256"]
                != failed.structured_content["code_sha256"]
            )
        assert len(peer.command_frames) == 3


@pytest.mark.parametrize("stdio", [True, False])
@pytest.mark.parametrize(
    "response",
    [
        {"status": "success", "result": {"output": "unverifiable"}},
        {"status": "error", "category": "completed", "message": "conflicting response"},
        {"status": "success", "result": {"success": False, "category": "completed"}},
    ],
)
async def test_unconfirmed_result_blocks_repeat_writes_without_replaying(
    monkeypatch, stdio, response
):
    with _peer(response) as peer:
        async with connected_client(_server(monkeypatch, peer, stdio=stdio)) as client:
            for _ in range(2):
                result = await client.call_tool(
                    CSHARP, {**PROGRAMS[CSHARP][1], "rhino_target": TARGET}
                )
                assert (
                    result.is_error
                    and result.structured_content["category"] == "resultUnknown"
                )
        assert [frame["type"] for frame in peer.command_frames] == [
            "describe_capabilities",
            CSHARP,
        ]


@pytest.mark.parametrize("stdio", [True, False])
async def test_unsettled_document_allows_readback_and_work_on_an_independent_target(
    monkeypatch, stdio
):
    with _peer(
        {"status": "success", "result": {"output": "unverifiable"}},
        {"status": "success", "result": {"success": True, "output": "other"}},
    ) as peer:
        async with connected_client(_server(monkeypatch, peer, stdio=stdio)) as client:
            first = await client.call_tool(
                PYTHON, {**PROGRAMS[PYTHON][1], "rhino_target": TARGET}
            )
            assert first.is_error
            readback = await client.call_tool(
                "describe_capabilities", {"rhino_target": TARGET}
            )
            assert not readback.is_error, readback
            for target in (RHINO_TOOL_TARGET, {**TARGET, "rhino_document_id": 2}):
                held = await client.call_tool(
                    CSHARP, {**PROGRAMS[CSHARP][1], "rhino_target": target}
                )
                assert (
                    held.is_error
                    and held.structured_content["category"] == "resultUnknown"
                )
            other = {**RHINO_TOOL_TARGET, "rhino_document_id": 2}
            allowed = await client.call_tool(
                CSHARP, {**PROGRAMS[CSHARP][1], "rhino_target": other}
            )
            assert (
                not allowed.is_error and allowed.structured_content["output"] == "other"
            )
        assert [frame["type"] for frame in peer.command_frames] == [
            "describe_capabilities",
            PYTHON,
            "describe_capabilities",
            CSHARP,
        ]


@pytest.mark.parametrize(
    "category,success", [("completed", False), ("cancelled", True)]
)
async def test_inconsistent_native_reply_is_unconfirmed(monkeypatch, category, success):
    with _peer(
        {"status": "success", "result": {"success": success, "category": category}}
    ) as peer:
        async with connected_client(_server(monkeypatch, peer)) as client:
            result = await client.call_tool(
                CSHARP, {**PROGRAMS[CSHARP][1], "rhino_target": TARGET}
            )
            assert (
                result.is_error
                and result.structured_content["category"] == "resultUnknown"
            )


async def test_script_error_output_redacts_secrets_and_local_paths(monkeypatch):
    with _peer(
        {
            "status": "success",
            "result": {
                "success": False,
                "category": "runtimeError",
                "message": "ArgumentException: C:\\private directory\\file.3dm",
                "output": f"changed 2\n{TOKEN}\napi_key=fixture_secret\nC:/private/file.3dm\n",
            },
        }
    ) as peer:
        async with connected_client(_server(monkeypatch, peer)) as client:
            result = await client.call_tool(
                PYTHON, {**PROGRAMS[PYTHON][1], "rhino_target": TARGET}
            )
            assert result.is_error
            assert "changed 2" in str(result)
            assert all(
                value not in str(result)
                for value in (TOKEN, "private", "fixture_secret", "file.3dm")
            )


async def test_native_rejection_keeps_category_and_hides_paths_and_credentials(
    monkeypatch,
):
    with _peer(
        {
            "status": "error",
            "category": "rhinoDocumentChanged",
            "message": f"Changed C:\\private\\file.3dm {TOKEN}",
        }
    ) as peer:
        async with connected_client(_server(monkeypatch, peer)) as client:
            result = await client.call_tool(
                PYTHON, {**PROGRAMS[PYTHON][1], "rhino_target": TARGET}
            )
            assert (
                result.is_error
                and result.structured_content["category"] == "rhinoDocumentChanged"
            )
            assert "get_context" in str(result.content)
            assert "private" not in str(result) and TOKEN not in str(result)


async def test_failed_gh_solution_returns_the_native_component_errors_as_failure(
    monkeypatch,
):
    def respond(frame):
        if frame["type"] == "describe_capabilities":
            result = {
                "version": "0.1.2",
                "command_count": 1,
                "commands": [{"name": "gh_run_solution", "read_only": False}],
                "perception": {"description": "fixture", "envelope_flags": []},
            }
        else:
            result = {
                "success": False,
                "errors": [
                    {
                        "instance_id": "25672e1f-981f-4663-aef8-c34034afc563",
                        "messages": ["A missing input"],
                    }
                ],
                "warnings": [],
            }
        return {"status": "success", "result": result}

    with FakeBridge(response=respond) as peer:
        async with connected_client(_server(monkeypatch, peer)) as client:
            result = await client.call_tool("gh_run_solution", {"rhino_target": TARGET})
            assert result.is_error
            assert result.structured_content["errors"][0]["messages"] == [
                "A missing input"
            ]


async def test_revoke_after_listing_stops_the_selected_program_only(monkeypatch):
    with _peer(
        {"status": "success", "result": {"success": True, "output": "changed"}}
    ) as peer:
        async with connected_client(_server(monkeypatch, peer)) as client:
            assert PYTHON in {tool.name for tool in (await client.list_tools()).tools}
            monkeypatch.setenv(PROGRAMS[PYTHON][0], "0")
            rejected = await client.call_tool(
                PYTHON, {**PROGRAMS[PYTHON][1], "rhino_target": TARGET}
            )
            assert (
                rejected.is_error
                and rejected.structured_content["category"] == "disabled"
            )
            allowed = await client.call_tool(
                CSHARP, {**PROGRAMS[CSHARP][1], "rhino_target": TARGET}
            )
            assert not allowed.is_error
        assert [frame["type"] for frame in peer.command_frames] == [
            "describe_capabilities",
            CSHARP,
        ]


@pytest.mark.parametrize(
    "role", ["rhino-modeler", "grasshopper-builder", "rhino-inspector"]
)
async def test_only_writing_roles_can_use_authorized_languages_macros_and_project_programs(
    role,
):
    agent = Path(__file__).resolve().parents[3] / "agents" / f"{role}.md"
    header = agent.read_text(encoding="utf-8").split("---", 2)[1].strip()
    fields = dict(line.split(": ", 1) for line in header.splitlines())
    tools = {t.removeprefix("mcp__rhino__") for t in fields["tools"].split(", ")}
    capabilities = set(fields.get("capabilities", "").split(", "))
    async with connected_client(create_mcp_server()) as client:
        available = {tool.name for tool in (await client.list_tools()).tools}
    assert tools <= available
    if role == "rhino-inspector":
        assert tools.isdisjoint(PROGRAMS)
        assert capabilities.isdisjoint({"workspace.write", "workspace.execute"})
    else:
        assert {*PROGRAMS, "get_commands", "get_rhinoscript_docs", "get_context"} <= tools
        assert {
            "workspace.read",
            "workspace.write",
            "workspace.execute",
        } <= capabilities
