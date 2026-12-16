from unittest.mock import Mock

import pytest

from rhino_mcp.tools import model_document_files as tools
from rhino_mcp.tools import grasshopper_document
from rhino_mcp.validation import validate_command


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
