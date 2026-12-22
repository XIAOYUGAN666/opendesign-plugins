from unittest.mock import Mock

import pytest

from rhino_mcp.tools import model_document_files as tools
from rhino_mcp.tools import grasshopper_document
from rhino_mcp.validation import validate_command
from rhino_mcp.bridge import DocumentTarget
from rhino_mcp.server import ToolError, _targeted_tool


def test_archive_inspection_redeems_only_a_project_3dm_and_never_activates_it(monkeypatch):
    connection = Mock()
    redeem = Mock(return_value="D:/Project/as-built.3dm")
    monkeypatch.setattr(tools, "_native_path", redeem)
    monkeypatch.setattr(tools, "get_rhino_connection", lambda _: connection)
    data = tools.inspect_rhino_archive(None, "ticket")
    redeem.assert_called_once_with("ticket", ".3dm")
    name, params = connection.send_command.call_args.args
    assert name == "inspect_rhino_archive" and params == {"file_path": redeem.return_value}
    validate_command(name, params)
    assert data is connection.send_command.return_value
    redeem.side_effect = ValueError("unauthorized")
    with pytest.raises(ValueError, match="unauthorized"):
        tools.inspect_rhino_archive(None, "bad")
    assert connection.send_command.call_count == 1


@pytest.mark.parametrize("small", [True, False])
def test_save_can_exclude_cached_render_meshes_without_dropping_model_objects(monkeypatch, small):
    connection = Mock()
    monkeypatch.setattr(tools, "_native_path", lambda *_: "D:/Project/work.3dm")
    monkeypatch.setattr(tools, "get_rhino_connection", lambda _: connection)
    tools.save_rhino_document(None, 13, "ticket", "update", save_small=small)
    name, params = connection.send_command.call_args.args
    assert name == "save_rhino_document"
    assert params["save_small"] is small
    validate_command(name, params)


def test_save_checks_the_definition_identity_independently_of_target_type(monkeypatch):
    document = "2ed91f73-49ac-4acb-af73-26f5e696d645"
    target = DocumentTarget(instance_id="si_" + "0" * 64, rhino_document_id=17,
                            gh_document_id=document)
    connection = Mock()
    redeem = Mock(return_value="D:/Project/work.gh")
    monkeypatch.setattr(tools, "_native_path", redeem)
    monkeypatch.setattr(tools, "get_rhino_connection", lambda _: connection)
    save = _targeted_tool(tools.gh_save_document, "gh_save_document")
    with pytest.raises(ToolError, match="Conflicting gh_document_id"):
        save(None, rhino_target=target, gh_document_id="4fa8d978-f66d-409e-abb4-d18dd416cc81",
             file_path="ticket", action="create")
    redeem.assert_not_called()
    save(None, rhino_target=target, gh_document_id=document, file_path="ticket", action="create")
    redeem.assert_called_once()
    assert connection.send_command.call_count == 1


def test_create_new_definition_preserves_the_explicit_choice(monkeypatch):
    send = Mock()
    monkeypatch.setattr(grasshopper_document, "send_grasshopper_command", send)
    grasshopper_document.gh_create_document(None, create_new=True)

    _, command, parameters = send.call_args.args
    assert command == "gh_create_document"
    assert parameters["create_new"] is True
    validate_command(command, parameters)


def test_rejects_untrusted_path():
    with pytest.raises(ValueError):
        tools._native_path("C:/external.gh", ".gh")


def test_gh_save_redeems_a_local_target_before_dispatch(monkeypatch):
    monkeypatch.setenv("OPENDESIGN_FILE_CONTRACT", "1")
    monkeypatch.setenv("OPENDESIGN_FILE_PORT", "12345")
    connection = Mock()
    monkeypatch.setattr(tools, "get_rhino_connection", lambda _: connection)
    ticket = "workspace-file://127.0.0.1:12345/27619135-a21e-4bd9-ad98-8534f77684f6"
    target = "D:/Project/工作模型.gh"
    client = Mock()
    client.__enter__ = Mock(return_value=client)
    client.__exit__ = Mock(return_value=None)
    client.post.return_value.json.return_value = {
        "jsonrpc": "2.0", "id": 1, "result": {"contents": [{"uri": ticket, "text": target}]},
    }
    monkeypatch.setattr("httpx.Client", Mock(return_value=client))

    tools.gh_save_document(None, "2ed91f73-49ac-4acb-af73-26f5e696d645", ticket, "create")

    assert connection.send_command.call_args.args[1]["file_path"] == target
    assert client.post.call_args.args[0] == "http://127.0.0.1:12345/workspace-files"


def test_bad_port_not_redeemed(monkeypatch):
    monkeypatch.setenv("OPENDESIGN_FILE_CONTRACT", "1")
    monkeypatch.setenv("OPENDESIGN_FILE_PORT", "7777")
    client = Mock()
    monkeypatch.setattr("httpx.Client", client)
    with pytest.raises(ValueError):
        tools._native_path("workspace-file://127.0.0.1:8888/27619135-a21e-4bd9-ad98-8534f77684f6", ".gh")
    client.assert_not_called()
