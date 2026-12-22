"""Managed entrypoint through SDK dispatch. No licensed application is contacted."""

import asyncio
import hashlib
import json
import os
import sys
from pathlib import Path
from uuid import uuid4

import pytest
from fastmcp import Client
from fastmcp.client.transports import StdioTransport

TRIAL = "00000000-0000-4000-8000-000000000001"


@pytest.fixture
async def managed_client(tmp_path, monkeypatch):
    from dlubal.api.rfem import application

    from dlubal_mcp import plugin_stdio
    from tests.fixtures.rfem_stdio import Application

    monkeypatch.setenv("PLUGIN_DATA", str(tmp_path))
    monkeypatch.setenv("PLUGIN_RFEM_API_KEY", "managed-fixture")
    monkeypatch.setenv("PLUGIN_CONFIGURATION", '{"address":"localhost","port":9123}')
    monkeypatch.delenv("DLUBAL_MCP_ALLOW_SCRIPTS", raising=False)
    monkeypatch.setattr(plugin_stdio, "setup_logging", lambda **kwargs: None)
    monkeypatch.setattr(
        plugin_stdio,
        "bound_installation",
        lambda _: {
            "executable": sys.executable,
            "build": "6.16.0005.287",
            "sdkVersion": "2.16.5",
        },
    )
    monkeypatch.setattr(plugin_stdio, "activate_sdk", lambda _: None)
    monkeypatch.setattr(application, "Application", Application)
    async with Client(plugin_stdio.build_plugin_server(tmp_path)) as client:
        yield client


def test_managed_server_does_not_overwrite_independent_session_environment(
    tmp_path, monkeypatch
):
    from dlubal_mcp import plugin_stdio

    monkeypatch.setattr(plugin_stdio, "setup_logging", lambda **kwargs: None)
    monkeypatch.setenv("RFEM_API_KEY", "separate-environment")
    monkeypatch.setenv("PLUGIN_RFEM_API_KEY", "managed-fixture")
    monkeypatch.setenv("RFEM_EXECUTION_STATE_FILE", str(tmp_path / "other.sqlite3"))
    plugin_stdio.build_plugin_server(tmp_path)
    assert os.environ["RFEM_API_KEY"] == "separate-environment"
    assert (tmp_path / "executions.sqlite3").exists()
    assert not (tmp_path / "other.sqlite3").exists()


def managed_stdio(tmp_path, key="managed-fixture"):
    return Client(
        StdioTransport(
            command=sys.executable,
            args=["-B", "-m", "tests.fixtures.rfem_stdio"],
            env={
                "PLUGIN_DATA": str(tmp_path),
                "PLUGIN_CONFIGURATION": json.dumps(
                    {"address": "localhost", "port": 9123}
                ),
                "PLUGIN_RFEM_API_KEY": key,
            },
            cwd=Path.cwd(),
        ),
        timeout=20,
    )


async def test_managed_stdio_dispatches_once_and_reads_results_from_the_exact_guid(
    tmp_path,
):
    script = {
        "code": "app.create_object(rfem.structure_core.Node(no=41))\nprint(app.get_active_model().guid)",
        "model_guid": TRIAL,
        "execution_id": str(uuid4()),
        "context_id": "isolated-trial",
    }
    async with managed_stdio(tmp_path) as client:
        first = await client.call_tool("run_rfem_script", script, raise_on_error=False)
        assert not first.is_error, first.content
        receipt = first.structured_content
        assert receipt["state"] == "succeeded"
        assert receipt["model_guid"] == TRIAL and TRIAL in receipt["output"]
        assert receipt["execution_id"] == script["execution_id"]
        repeated = await client.call_tool("run_rfem_script", script)
        assert repeated.structured_content == receipt
        changed = await client.call_tool(
            "run_rfem_script", {**script, "code": "print(2)"}, raise_on_error=False
        )
        assert changed.is_error and changed.structured_content["state"] == "rejected"
        assert (tmp_path / "writes").read_text().splitlines() == [f"{TRIAL} 41"]

        read = {"model_guid": TRIAL, "result_type": "calculation_status"}
        before = await client.call_tool("read_rfem_results", read)
        assert before.structured_content["status"] == "no_results"
        execution_id = str(uuid4())
        solve = {"model_guid": TRIAL, "execution_id": execution_id}
        lookup = {"execution_id": execution_id}
        try:
            started = await client.call_tool(
                "calculate_rfem_model", solve, raise_on_error=False
            )
            assert started.structured_content["state"] == "running"
            assert started.structured_content["execution_id"] == execution_id
            assert (
                not started.is_error and "TimeoutError" not in started.content[0].text
            )
            assert "get_rfem_execution" in started.content[0].text
            assert started.structured_content["tool"] == "calculate_rfem_model"
            status = await client.call_tool("get_rfem_execution", lookup)
            assert status.structured_content["state"] == "running"
            assert status.structured_content["model_guid"] == TRIAL
            busy = await client.call_tool(
                "run_rfem_script",
                {**script, "execution_id": str(uuid4())},
                raise_on_error=False,
            )
            assert busy.structured_content["state"] == "busy"
            assert busy.structured_content["active_execution_id"] == execution_id
        finally:
            (tmp_path / "release").touch()
        async with asyncio.timeout(5):
            while True:
                status = await client.call_tool("get_rfem_execution", lookup)
                if status.structured_content["state"] != "running":
                    break
                await asyncio.sleep(0.02)
        assert status.structured_content["state"] == "succeeded"
        assert (tmp_path / "solves").read_text().splitlines() == [TRIAL]
        after = await client.call_tool("read_rfem_results", read)
        assert after.structured_content["status"] == "ok"
        assert after.structured_content["source"]["model_guid"] == TRIAL


async def test_managed_stdio_rejects_missing_credential_before_sdk_dispatch(tmp_path):
    async with managed_stdio(tmp_path, key="") as client:
        operation = str(uuid4())
        denied = await client.call_tool(
            "run_rfem_script",
            {
                "code": "app.create_object(1)",
                "model_guid": TRIAL,
                "execution_id": operation,
            },
            raise_on_error=False,
        )
        assert denied.is_error and "credentialMissing" in denied.content[0].text
        assert denied.structured_content["state"] == "rejected"
        assert denied.structured_content["execution_id"] == operation
        assert not denied.structured_content["mutation_attempted"]
        assert "app.create_object" not in str(denied)
        assert not (tmp_path / "writes").exists()


@pytest.mark.parametrize(
    ("tool", "args"),
    [
        ("open_rfem_model", {"file_path": r"C:\private\hidden.rf6"}),
        (
            "save_rfem_model",
            {
                "model_guid": TRIAL,
                "action": "save_as",
                "include_results": False,
                "file_path": r"C:\private\hidden.rf6",
            },
        ),
        (
            "write_rfem_model",
            {
                "model_name": "example",
                "z_axis": "down",
                "objects": [
                    {"kind": "Node", "no": 1, "fields": {"x": "managed-fixture"}}
                ],
            },
        ),
        ("calculate_rfem_model", {"model_guid": "invalid"}),
        (
            "edit_rfem_objects",
            {
                "model_guid": TRIAL,
                "changes": [
                    {
                        "kind": "Node",
                        "no": 7,
                        "action": "create",
                        "fields": {"x": "managed-fixture"},
                    }
                ],
            },
        ),
        ("edit_rfem_objects", {"model_guid": TRIAL, "changes": []}),
        ("run_rfem_script", {"code": "import os"}),
    ],
)
async def test_rejection_retains_the_original_write_identity_without_private_inputs(
    managed_client, tmp_path, caplog, tool, args
):
    operation = str(uuid4())
    response = await managed_client.call_tool(
        tool, {**args, "execution_id": operation}, raise_on_error=False
    )
    assert response.is_error
    data = response.structured_content
    assert data["execution_id"] == operation
    assert data["state"] == "rejected" and data["tool"] == tool
    assert not data["mutation_attempted"]
    assert data["error"]
    assert not (tmp_path / "writes").exists() and not (tmp_path / "created").exists()
    for private in ("managed-fixture", "hidden.rf6", "import os"):
        assert private not in str(response) and private not in caplog.text
    status = await managed_client.call_tool(
        "get_rfem_execution", {"execution_id": operation}
    )
    assert status.structured_content == {
        "state": "not_found",
        "execution_id": operation,
    }


@pytest.mark.parametrize("field", ["execution_id", "model_guid"])
async def test_managed_write_rejects_uuid_aliases_before_dispatch(
    managed_client, tmp_path, field
):
    args = {
        "code": "app.create_object(rfem.structure_core.Node(no=5))",
        "model_guid": TRIAL,
        "execution_id": str(uuid4()),
    }
    args[field] = args[field].replace("-", "")
    response = await managed_client.call_tool(
        "run_rfem_script", args, raise_on_error=False
    )
    data = response.structured_content
    assert response.is_error and data["state"] == "rejected"
    assert data["execution_id"] == args["execution_id"]
    assert field in data["error"]
    assert not (tmp_path / "writes").exists()


async def test_managed_rejection_without_optional_id_has_a_generated_uuid(
    managed_client,
):
    from uuid import UUID

    response = await managed_client.call_tool(
        "run_rfem_script", {"code": "import os"}, raise_on_error=False
    )
    assert response.is_error
    data = response.structured_content
    assert str(UUID(data["execution_id"])) == data["execution_id"]
    assert data["state"] == "rejected"


async def test_invalid_lookup_does_not_expose_private_input_or_invent_terminal_state(
    managed_client,
):
    response = await managed_client.call_tool(
        "get_rfem_execution", {"execution_id": "managed-fixture"}, raise_on_error=False
    )
    assert response.is_error and not response.structured_content
    assert "managed-fixture" not in str(response)


async def test_unbound_script_may_discover_or_create_but_not_mutate_the_ui_model(
    managed_client, tmp_path
):
    async def run(code, **scope):
        return await managed_client.call_tool(
            "run_rfem_script", {"code": code, **scope}, raise_on_error=False
        )

    discover = await run("print([m.guid for m in app.get_model_list().model_info])")
    assert not discover.is_error and TRIAL in discover.structured_content["output"]
    assert "Z-axis: DOWN" not in discover.structured_content["output"]
    change = "app.create_object(rfem.structure_core.Node(no=87))"
    unbound = await run(change, context_id="new-trial")
    assert unbound.is_error and "model_guid" in unbound.structured_content["error"]
    assert not (tmp_path / "writes").exists()
    closed = await run("print(1)", model_guid=str(uuid4()))
    assert closed.is_error and "no longer open" in closed.structured_content["error"]
    refused = await run("app.create_model(name='new')", model_guid=TRIAL)
    assert refused.is_error and not (tmp_path / "created").exists()
    created = await run("app.create_model(name='new')", context_id="new-trial")
    assert created.structured_content["model_guid"] == TRIAL
    continued = await run(change, context_id="new-trial")
    assert continued.structured_content["state"] == "succeeded"
    assert (tmp_path / "writes").read_text().splitlines() == [f"{TRIAL} 87"]
    deny_close = await run("app.close_all_models(save_changes=False)", model_guid=TRIAL)
    assert "Session-wide" in deny_close.structured_content["error"]


@pytest.mark.parametrize("invalid", ["", "bad", "a" * 36])
async def test_malformed_managed_execution_id_never_dispatches_or_returns_invalid_identity(
    managed_client, tmp_path, invalid
):
    rejected = await managed_client.call_tool(
        "run_rfem_script",
        {
            "code": "app.create_object(rfem.structure_core.Node(no=4))",
            "model_guid": TRIAL,
            "execution_id": invalid,
        },
        raise_on_error=False,
    )
    assert rejected.structured_content["state"] == "rejected"
    assert "execution_id" not in rejected.structured_content
    assert not (tmp_path / "writes").exists()


async def test_preflight_never_discloses_a_credential_shaped_like_a_uuid(tmp_path):
    private = str(uuid4())
    async with managed_stdio(tmp_path, key=private) as client:
        response = await client.call_tool(
            "run_rfem_script",
            {"code": "print(1)", "execution_id": private},
            raise_on_error=False,
        )
        assert response.is_error and private not in str(response)
        assert response.structured_content["state"] == "rejected"
        assert "execution_id" not in response.structured_content


@pytest.mark.parametrize(
    "code", ["a = 1\nif :\n    pass", "a = 1\nimport os", "a = 1\nreturn"]
)
async def test_script_validation_reports_source_location_without_dispatch(
    managed_client, code
):
    execution_id = str(uuid4())
    result = await managed_client.call_tool(
        "run_rfem_script",
        {"code": code, "execution_id": execution_id},
        raise_on_error=False,
    )
    data = result.structured_content
    assert result.is_error and data["state"] == "rejected"
    assert data["execution_id"] == execution_id
    assert data["diagnostic"]["line"] == 2 and data["diagnostic"]["column"] > 0
    assert not data["mutation_attempted"]
    assert code not in json.dumps(data)
    lookup = await managed_client.call_tool(
        "get_rfem_execution", {"execution_id": execution_id}
    )
    assert lookup.structured_content["state"] == "not_found"


async def test_script_diagnostic_is_redacted_versioned_and_recoverable(
    managed_client, tmp_path, caplog
):
    from dlubal_mcp.rfem.execution import ExecutionManager

    code = (
        "app.create_object(rfem.structure_core.Node(no=9))\n"
        r"print('Node 9', r'C:\private\site project\secret.rf6', 'managed-fixture')"
        "\n"
        r"raise ValueError(r'Invalid node 9. token=simulated-secret C:\private\secret.rf6')"
    )
    execution_id = str(uuid4())
    result = await managed_client.call_tool(
        "run_rfem_script",
        {"execution_id": execution_id, "code": code, "model_guid": TRIAL},
        raise_on_error=False,
    )
    data = result.structured_content
    assert result.is_error and data["state"] == "failed"
    assert data["execution_id"] == execution_id and data["model_guid"] == TRIAL
    assert data["mutation_attempted"] and "Do not replay" in data["next_step"]
    assert data["tool"] == "run_rfem_script"
    assert data["diagnostic"]["type"] == "ValueError"
    assert data["diagnostic"]["line"] == 3
    assert data["program_sha256"] == hashlib.sha256(code.encode()).hexdigest()
    assert (
        data["sdk_version"] == "2.16.5" and data["application_build"] == "6.16.0005.287"
    )
    assert "Invalid node 9" in data["error"] and "Node 9" in data["output"]
    path = tmp_path / "executions.sqlite3"
    assert ExecutionManager(path).status(execution_id) == data
    for secret in (
        "private",
        "secret.rf6",
        "simulated-secret",
        "managed-fixture",
        "raise ValueError",
    ):
        assert secret not in str(result) and secret not in caplog.text
        assert secret.encode() not in path.read_bytes()


@pytest.mark.parametrize("failure", ["unlicensed", "unsuccessful"])
async def test_script_does_not_report_swallowed_unsuccessful_solve_as_success(
    managed_client, monkeypatch, failure
):
    from dlubal.api import common

    from tests.fixtures.rfem_stdio import Application

    def calculate_all(self, *, skip_warnings, model_id=None):
        if failure == "unlicensed":
            raise PermissionError("Module license unavailable for managed-fixture")
        return common.OperationResult(succeeded=False, message="Unstable system")

    monkeypatch.setattr(Application, "calculate_all", calculate_all)
    result = await managed_client.call_tool(
        "run_rfem_script",
        {
            "model_guid": TRIAL,
            "code": "try:\n    app.calculate_all(skip_warnings=False)\nexcept Exception:\n    pass",
        },
        raise_on_error=False,
    )
    data = result.structured_content
    assert result.is_error and data["state"] == "failed"
    assert data["diagnostic"]["line"] == 2
    assert data["mutation_attempted"] and "Do not replay" in data["next_step"]
    assert "managed-fixture" not in str(result)
    if failure == "unlicensed":
        assert data["diagnostic"]["category"] == "not_licensed"
    else:
        assert "Unstable system" in data["error"]


async def test_solver_disconnect_holds_mutations_and_keeps_original_receipt(
    managed_client, monkeypatch
):
    from tests.fixtures.rfem_stdio import Application

    def disconnect(self, *, skip_warnings, model_id=None):
        raise TimeoutError("Computation may still be running")

    monkeypatch.setattr(Application, "calculate_all", disconnect)
    request = {"execution_id": str(uuid4()), "model_guid": TRIAL}
    result = await managed_client.call_tool(
        "calculate_rfem_model", request, raise_on_error=False
    )
    assert result.is_error and result.structured_content["state"] == "unknown"
    again = await managed_client.call_tool(
        "calculate_rfem_model",
        {**request, "execution_id": str(uuid4())},
        raise_on_error=False,
    )
    assert again.structured_content["state"] == "busy"
    assert again.structured_content["active_execution_id"] == request["execution_id"]


async def test_managed_endpoint_quota_failure_has_specific_safe_reason(
    managed_client, monkeypatch, tmp_path
):
    import grpc

    from tests.fixtures.rfem_stdio import Application

    class Denied(grpc.RpcError):
        def code(self):
            return grpc.StatusCode.UNAUTHENTICATED

        def details(self):
            return "API Subscription: Your company used all 500 of your 500 requests. managed-fixture"

    def reject(self):
        raise Denied()

    monkeypatch.setattr(Application, "get_application_info", reject)
    operation = str(uuid4())
    result = await managed_client.call_tool(
        "run_rfem_script",
        {"code": "app.create_model(name='trial')", "execution_id": operation},
        raise_on_error=False,
    )
    assert result.is_error and "quotaExceeded" in result.content[0].text
    assert result.structured_content["state"] == "rejected"
    assert result.structured_content["execution_id"] == operation
    assert not (tmp_path / "created").exists()
    assert "managed-fixture" not in str(result)


async def test_unlicensed_result_does_not_masquerade_as_uncomputed(
    managed_client, monkeypatch
):
    from tests.fixtures.rfem_stdio import Application

    def reject(self, *, model_id):
        raise PermissionError("RFEM module license unavailable. managed-fixture")

    monkeypatch.setattr(Application, "has_results", reject)
    result = await managed_client.call_tool(
        "read_rfem_results", {"model_guid": TRIAL, "result_type": "calculation_status"}
    )
    assert result.structured_content["status"] == "unavailable"
    assert result.structured_content["error_code"] == "not_licensed"
    assert "managed-fixture" not in str(result)
