import sys
import threading
from contextlib import contextmanager
from types import SimpleNamespace
from uuid import uuid4

import pytest

from dlubal_mcp.core.sandbox import execute_script, script_builtins
from dlubal_mcp.rfem.execution import (
    MAX_OUTPUT,
    Capture,
    ExecutionManager,
    ExecutionUncertain,
    worker_lock,
)
from dlubal_mcp.rfem.model_binding import BoundApplication


def test_rfem_script_can_validate_batch_values_after_a_mutation():
    created = []
    execute_script(
        "app.create_object([1, 2, 3])\n"
        "values = app.get_object_list()\n"
        "assert all(value > 0 for value in values)\n"
        "assert any(value == 3 for value in values)\n"
        "assert sum(values) == 6\n",
        {
            "__builtins__": script_builtins(print),
            "app": SimpleNamespace(
                create_object=created.extend, get_object_list=created.copy
            ),
        },
    )
    assert created == [1, 2, 3]


def test_timeout_keeps_worker_owned_connection_and_rejects_overlap(tmp_path):
    manager = ExecutionManager(tmp_path / "state.db")
    entered, finish, closed = threading.Event(), threading.Event(), threading.Event()
    calls = []

    @contextmanager
    def connection():
        entered.set()
        try:
            yield
        finally:
            closed.set()

    def work(capture, record):
        with connection():
            calls.append(1)
            capture.print("partial")
            assert finish.wait(5)
            capture.print("complete")

    execution_id = str(uuid4())
    try:
        result = manager.submit(execution_id, "chat", "code", work, wait_seconds=0.01)
        assert entered.wait(1)
        assert result["state"] == "running"
        assert not closed.is_set()
        assert manager.status(execution_id)["output"] == "partial\n"
        assert (
            manager.submit(str(uuid4()), "other-chat", "code", work)["state"] == "busy"
        )
        assert manager.submit(execution_id, "chat", "code", work)["state"] == "running"
        assert (
            manager.submit(execution_id, "chat", "different", work)["state"]
            == "rejected"
        )
    finally:
        finish.set()
    assert closed.wait(1)
    # Join through the manager's completion event without polling/sleeping.
    with manager._lock:
        worker = manager._workers.get(execution_id)
    if worker:
        assert worker[0].wait(1)
    result = manager.submit(execution_id, "chat", "code", work)
    assert result["state"] == "succeeded"
    assert result["output"] == "partial\ncomplete\n"
    assert calls == [1]
    restored = ExecutionManager(tmp_path / "state.db")
    assert restored.submit(execution_id, "chat", "code", work)["state"] == "succeeded"
    assert calls == [1]


def test_restart_or_other_process_cannot_replay_unfinished_work(tmp_path):
    manager = ExecutionManager(tmp_path / "state.db")
    finish = threading.Event()
    execution_id = str(uuid4())
    try:
        assert (
            manager.submit(execution_id, "chat", "code", lambda *_: finish.wait(5), 0)[
                "state"
            ]
            == "running"
        )
        other = ExecutionManager(tmp_path / "state.db")
        assert other.status(execution_id)["state"] == "unknown"
        assert (
            other.submit(
                execution_id, "chat", "code", lambda *_: pytest.fail("replayed")
            )["state"]
            == "unknown"
        )
        assert (
            other.submit(
                str(uuid4()), "chat", "new", lambda *_: pytest.fail("overlap")
            )["state"]
            == "busy"
        )
    finally:
        finish.set()
        with manager._lock:
            worker = manager._workers.get(execution_id)
        if worker:
            assert worker[0].wait(1)


def test_status_preserves_completion_during_the_worker_liveness_check(tmp_path, monkeypatch):
    manager = ExecutionManager(tmp_path / "state.db")
    finish = threading.Event()
    execution_id = str(uuid4())

    def work(capture, record):
        assert finish.wait(5)
        capture.print("complete")

    started = manager.submit(execution_id, "chat", "code", work, wait_seconds=0)
    assert started["state"] == "running"
    original = manager._has_live_worker

    def finish_before_check(identifier):
        finish.set()
        assert manager._workers[identifier][0].wait(2)
        return original(identifier)

    monkeypatch.setattr(manager, "_has_live_worker", finish_before_check)
    status = manager.status(execution_id)
    assert status["state"] == "succeeded" and status["output"] == "complete\n"


@pytest.mark.parametrize(
    "error", [ExecutionUncertain("cleanup failed"), KeyboardInterrupt()]
)
def test_uncertain_completion_blocks_following_requests(tmp_path, error):
    manager = ExecutionManager(tmp_path / "state.db")

    def work(*_):
        raise error

    result = manager.submit(str(uuid4()), "chat", "code", work)
    assert result["state"] == "unknown"
    assert manager.submit(str(uuid4()), "chat", "next", work)["state"] == "busy"


def test_failure_retains_output_and_completed_model_identity(tmp_path):
    manager = ExecutionManager(tmp_path / "state.db")
    model_a, model_b = str(uuid4()), str(uuid4())

    def work(capture, record):
        record(model_a)
        capture.print("object created")
        raise RuntimeError("next step failed")

    result = manager.submit(str(uuid4()), "chat", "code", work)
    assert result["state"] == "failed"
    assert result["output"] == "object created\n"
    assert manager.binding("chat") == model_a
    manager.bind("chat", model_b)
    assert manager.status(result["execution_id"])["model_guid"] == model_a


class _RpcError(Exception):
    def __init__(self, status, details):
        super().__init__(
            f"gRPC API call failed ({status}) for 127.0.0.1:9000: {details}"
        )
        self._status = status

    def code(self):
        return "StatusCode." + self._status


def test_rfem_busy_with_previous_client_explains_wait_and_does_not_block(tmp_path):
    manager = ExecutionManager(tmp_path / "state.db")

    def work(*_):
        raise _RpcError(
            "RESOURCE_EXHAUSTED", "Another client is already connected to the server."
        )

    result = manager.submit(str(uuid4()), "chat", "code", work)
    assert result["state"] == "failed"
    assert result["error"].startswith(
        "RFEM is still busy with a request from another client"
    )
    assert "Another client is already connected" in result["error"]
    assert "did not attempt any model writes" in result["error"]
    assert "run the script again" in result["error"]
    assert (
        manager.submit(str(uuid4()), "chat", "next", lambda *_: None)["state"]
        == "succeeded"
    )


def test_other_resource_exhausted_keeps_original_error(tmp_path):
    manager = ExecutionManager(tmp_path / "state.db")
    details = "received metadata size exceeds hard limit (value length 22556 vs. 16384)"

    def work(*_):
        raise _RpcError("RESOURCE_EXHAUSTED", details)

    result = manager.submit(str(uuid4()), "chat", "code", work)
    assert result["state"] == "failed"
    assert result["error"].endswith(details)
    assert "still busy" not in result["error"]


def test_capture_is_local_and_bounded(capsys):
    original = sys.stdout
    capture = Capture()
    capture.print("a" * (MAX_OUTPUT + 10))
    print("server log")
    assert sys.stdout is original
    assert capsys.readouterr().out == "server log\n"
    assert capture.text().endswith("[Output truncated]")
    assert len(capture.text()) < MAX_OUTPUT + 100
    with pytest.raises(ValueError):
        capture.print("x", file=sys.stdout)


def test_recovery_cannot_acquire_a_running_workers_os_lock(tmp_path):
    path = tmp_path / "state.db"
    with worker_lock(path), pytest.raises(OSError), worker_lock(path):
        pytest.fail("recovery unlocked a live worker")
    with worker_lock(path):
        pass  # The handle was released after the worker finished.


class ModelId:
    def __init__(self, guid=""):
        self.guid = guid


class FakeApplication:
    def __init__(self):
        self.a, self.b = str(uuid4()), str(uuid4())
        self.active = self.a
        self.models = [self.a, self.b]
        self.calls = []

    def get_model_list(self):
        return SimpleNamespace(model_info=[ModelId(guid) for guid in self.models])

    def get_active_model(self):
        return ModelId(self.active)

    def set_active_model(self, model_id):
        self.active = model_id.guid

    def create_object(self, obj, model_id=None):
        self.calls.append((obj, model_id.guid))

    def get_base_data(self, optional_model_id=None):
        self.calls.append(("base", optional_model_id.guid))

    def future_global_mutation(self):
        pytest.fail("unbound SDK method executed")


def bound(app, guid=None, record=lambda _: None):
    return BoundApplication(
        app, SimpleNamespace(ModelId=ModelId, OptionalModelId=ModelId), guid, record
    )


def test_binding_survives_active_model_changes_and_rejects_foreign_ids():
    app = FakeApplication()
    proxy = bound(app)
    proxy.create_object("first")
    app.active = app.b
    proxy.create_object("second")
    proxy.get_base_data(ModelId())
    assert [guid for _, guid in app.calls] == [app.a] * 3
    assert proxy.get_active_model().guid == app.a
    returned_id = proxy.get_active_model()
    returned_id.guid = app.b
    proxy.create_object("after caller changed its returned ID")
    assert app.calls[-1][1] == app.a
    assert app.active == app.b  # No global UI switch.
    with pytest.raises(RuntimeError, match="different model"):
        proxy.create_object("wrong", ModelId(app.b))
    with pytest.raises(RuntimeError, match="different model"):
        proxy.get_base_data(ModelId(app.b))
    with pytest.raises(RuntimeError, match="Cannot switch"):
        bound(app, app.a).set_active_model(ModelId(app.b))
    with pytest.raises(RuntimeError, match="no supported model binding"):
        bound(app, app.a).future_global_mutation()


def test_closed_bound_model_never_falls_back():
    app = FakeApplication()
    proxy = bound(app, app.a)
    app.models.remove(app.a)
    app.active = app.b
    with pytest.raises(RuntimeError, match="no longer open"):
        proxy.create_object("must not reach b")
    assert app.calls == []


def test_another_rfem_endpoint_cannot_silently_rebind_the_chat(tmp_path):
    first = ExecutionManager(tmp_path / "state.db", "127.0.0.1:9000")
    first.bind("chat", str(uuid4()))
    second = ExecutionManager(tmp_path / "state.db", "127.0.0.1:9001")
    with pytest.raises(RuntimeError, match="another RFEM endpoint"):
        second.binding("chat")


def test_execution_identity_binds_the_endpoint_and_uses_canonical_uuid(tmp_path):
    first = ExecutionManager(tmp_path / "state.db", "127.0.0.1:9000")
    second = ExecutionManager(tmp_path / "state.db", "127.0.0.1:9001")
    execution_id = str(uuid4())
    calls = []
    work = lambda *_: calls.append("write")
    assert first.submit(execution_id, "chat", "a", work)["state"] == "succeeded"
    assert first.status(execution_id.upper())["state"] == "succeeded"
    assert second.submit(execution_id, "chat", "a", work)["state"] == "rejected"
    assert calls == ["write"]


def test_session_lock_covers_connection_cleanup(monkeypatch):
    from dlubal_mcp.rfem.session import RFEMSession

    closing, finish, done = threading.Event(), threading.Event(), threading.Event()

    class App:
        def __init__(self, **kwargs):
            pass

        def close_connection(self):
            closing.set()
            assert finish.wait(5)

    monkeypatch.setitem(
        sys.modules, "dlubal.api.rfem.application", SimpleNamespace(Application=App)
    )
    session = RFEMSession("", "unused-test-key", "127.0.0.1", 9000)

    def run():
        try:
            with session.connection():
                pass
        finally:
            done.set()

    thread = threading.Thread(target=run)
    thread.start()
    try:
        assert closing.wait(1)
        with pytest.raises(RuntimeError, match="busy"), session.connection():
            pytest.fail("cleanup released the session early")
    finally:
        finish.set()
        thread.join(2)
    assert done.is_set()


def test_bound_guid_is_persisted_before_first_model_operation(tmp_path):
    manager = ExecutionManager(tmp_path / "state.db")
    app = FakeApplication()
    bound(app, record=lambda guid: manager.bind("chat", guid)).create_object("first")
    app.active = app.b
    restored = ExecutionManager(tmp_path / "state.db")
    bound(app, restored.binding("chat")).create_object("next")
    assert [guid for _, guid in app.calls] == [app.a, app.a]


@pytest.mark.asyncio
async def test_mcp_wire_flags_validation_failure_and_exposes_lifecycle_schema(tmp_path):
    from fastmcp import Client, FastMCP

    from dlubal_mcp.rfem.tools import register_tools

    mcp = FastMCP("test")
    state_path = tmp_path / "state.db"
    register_tools(mcp, None, SimpleNamespace(execution_state_file=str(state_path)))
    execution_id, model_guid = str(uuid4()), str(uuid4())
    details = "Failed to create 节点支座 No. 1. 节点支座编号 1 已经存在。"

    def legacy_failure(capture, record):
        record(model_guid)
        raise RuntimeError(
            "<_InactiveRpcError of RPC that terminated with:\n"
            f'  details = "{details}"\n  debug_error_string = "escaped payload"\n>'
        )

    ExecutionManager(state_path).submit(execution_id, "chat", "code", legacy_failure)
    async with Client(mcp) as client:
        definitions = {tool.name: tool for tool in await client.list_tools()}
        assert {"execution_id", "context_id", "model_guid"} <= definitions[
            "run_rfem_script"
        ].inputSchema["properties"].keys()
        result = await client.call_tool(
            "run_rfem_script", {"code": "import os"}, raise_on_error=False
        )
        assert result.is_error
        assert result.structured_content["state"] == "rejected"
        unknown = await client.call_tool(
            "get_rfem_execution", {"execution_id": str(uuid4())}, raise_on_error=False
        )
        assert not unknown.is_error
        assert unknown.structured_content["state"] == "not_found"
        receipt = await client.call_tool(
            "get_rfem_execution", {"execution_id": execution_id}, raise_on_error=False
        )
        assert not receipt.is_error
        assert receipt.structured_content["state"] == "failed"
        assert receipt.structured_content["model_guid"] == model_guid
        assert receipt.structured_content["error"] == details
        assert "debug_error_string" not in receipt.content[0].text


@pytest.mark.asyncio
async def test_first_typed_read_binds_following_script_before_ui_switch(
    tmp_path, monkeypatch
):
    from fastmcp import Client, FastMCP

    from dlubal_mcp.rfem import tools
    from dlubal_mcp.rfem.results import RFEMResultResponse

    app = FakeApplication()
    common = SimpleNamespace(ModelId=ModelId, OptionalModelId=ModelId)
    monkeypatch.setitem(
        sys.modules,
        "dlubal.api",
        SimpleNamespace(common=common, rfem=SimpleNamespace()),
    )

    class Session:
        @contextmanager
        def connection(self):
            yield app

    def read_results(*, session, **kwargs):
        with session.connection() as reader:
            assert reader.get_active_model().guid == app.a
            return RFEMResultResponse(
                status="no_results", result_type="calculation_status"
            )

    monkeypatch.setattr(tools, "read_results", read_results)
    mcp = FastMCP("test")
    tools.register_tools(
        mcp, Session(), SimpleNamespace(execution_state_file=str(tmp_path / "state.db"))
    )
    async with Client(mcp) as client:
        await client.call_tool(
            "read_rfem_results",
            {"result_type": "calculation_status", "context_id": "chat"},
        )
        app.active = app.b
        result = await client.call_tool(
            "run_rfem_script",
            {"code": "print(app.get_active_model().guid)", "context_id": "chat"},
        )
        assert result.structured_content["model_guid"] == app.a
        assert app.a in result.structured_content["output"]
        assert app.active == app.b


@pytest.mark.asyncio
@pytest.mark.parametrize("catch_write_error", [False, True])
@pytest.mark.parametrize(
    "phase,code,state",
    [
        ("connect", "UNAVAILABLE", "failed"),
        ("read", "UNAVAILABLE", "failed"),
        ("write", "UNAVAILABLE", "unknown"),
        ("write", "DEADLINE_EXCEEDED", "unknown"),
        ("write", "UNKNOWN", "failed"),
    ],
)
async def test_only_ambiguous_model_operations_quarantine_the_session(
    tmp_path, monkeypatch, phase, code, state, catch_write_error
):
    from fastmcp import Client, FastMCP

    from dlubal_mcp.rfem.tools import register_tools

    class RpcError(Exception):
        def code(self):
            return "StatusCode." + code

    app = FakeApplication()
    common = SimpleNamespace(ModelId=ModelId, OptionalModelId=ModelId)
    monkeypatch.setitem(
        sys.modules,
        "dlubal.api",
        SimpleNamespace(common=common, rfem=SimpleNamespace()),
    )

    def read():
        raise RpcError("RFEM unavailable")

    def write(obj, model_id=None):
        app.calls.append((obj, model_id.guid))
        raise RpcError("RFEM unavailable")

    app.get_application_info = read
    app.create_object = write

    class Session:
        calls = 0

        @contextmanager
        def connection(self):
            self.calls += 1
            if phase == "connect" and self.calls == 1:
                raise RpcError("RFEM starting")
            yield app

    mcp = FastMCP("test")
    register_tools(
        mcp, Session(), SimpleNamespace(execution_state_file=str(tmp_path / "state.db"))
    )
    async with Client(mcp) as client:
        script = (
            "app.create_object('object')"
            if phase == "write"
            else "app.get_application_info()"
        )
        if phase == "write" and catch_write_error:
            script = (
                "try:\n    app.create_object('first')\nexcept Exception:\n    pass\n"
                "try:\n    app.create_object('repair')\nexcept Exception:\n    pass\n"
                "print('script reached the end')"
            )
        result = await client.call_tool(
            "run_rfem_script", {"code": script}, raise_on_error=False
        )
        assert result.structured_content["state"] == state
        if phase == "write":
            assert [obj for obj, _ in app.calls if obj != "base"] == [
                "first" if catch_write_error else "object"
            ]
        next_call = await client.call_tool(
            "run_rfem_script", {"code": "print(1)"}, raise_on_error=False
        )
        assert next_call.structured_content["state"] == (
            "busy" if state == "unknown" else "succeeded"
        )


@pytest.mark.parametrize("product", ["rfem"])
@pytest.mark.parametrize("failure", ["construct", "start"])
def test_worker_start_failure_retains_recoverable_unknown_status(
    tmp_path, monkeypatch, failure, product
):
    from dlubal_mcp.core.operation_control import OperationControl

    control = OperationControl()
    manager = ExecutionManager(tmp_path / "state.db", control=control, product=product)
    execution_id = str(uuid4())
    calls = []

    class UnstartableWorker:
        def __init__(self, **kwargs):
            if failure == "construct":
                raise RuntimeError("worker allocation failed")

        def start(self):
            raise RuntimeError("worker start failed")

    with monkeypatch.context() as patch:
        patch.setattr(threading, "Thread", UnstartableWorker)
        result = manager.submit(
            execution_id, "chat", "code", lambda *_: calls.append(1), wait_seconds=0
        )

    assert result["execution_id"] == execution_id
    assert result["state"] == "unknown"
    assert manager.status(execution_id)["state"] == "unknown"
    assert control.prepare_stop()["state"] == "unknown"
    assert control.snapshot()["operations"][0]["state"] == "unknown"
    assert control.snapshot()["operations"][0]["product"] == product
    assert not manager._workers
    assert (
        manager.submit(execution_id, "chat", "code", lambda *_: calls.append(1))[
            "state"
        ]
        == "unknown"
    )
    assert (
        manager.submit(str(uuid4()), "other", "next", lambda *_: calls.append(1))[
            "state"
        ]
        == "busy"
    )
    assert calls == []


@pytest.mark.parametrize("commit_happened", [False, True])
def test_failed_admission_commit_never_leaves_a_phantom_worker(
    tmp_path, monkeypatch, commit_happened
):
    from dlubal_mcp.core.operation_control import OperationControl

    control = OperationControl()
    manager = ExecutionManager(tmp_path / "state.db", control=control)
    execution_id = str(uuid4())
    original_db = manager._db

    @contextmanager
    def failed_commit():
        with original_db() as db:
            yield db
            if not commit_happened:
                raise OSError("commit failed before persistence")
        raise OSError("commit acknowledgement unavailable")

    with monkeypatch.context() as patch:
        patch.setattr(manager, "_db", failed_commit)
        with pytest.raises(OSError, match="commit"):
            manager.submit(
                execution_id,
                "chat",
                "code",
                lambda *_: pytest.fail("uncommitted work ran"),
            )

    assert not manager._workers
    assert manager.status(execution_id)["state"] == (
        "unknown" if commit_happened else "not_found"
    )
    assert control.snapshot()["state"] == ("unknown" if commit_happened else "idle")
