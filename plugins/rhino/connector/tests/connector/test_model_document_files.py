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


@pytest.mark.parametrize("name,identity,key", [
    ("save_rhino_document", 42, "rhino_document_id"),
    ("gh_save_document", "2ed91f73-49ac-4acb-af73-26f5e696d645", "gh_document_id"),
])
def test_save_without_path_targets_the_current_file(monkeypatch, name, identity, key):
    connection = Mock()
    monkeypatch.setattr(tools, "get_rhino_connection", lambda _: connection)
    getattr(tools, name)(None, identity)

    command, parameters = connection.send_command.call_args.args
    assert command == name
    assert parameters == {key: identity}
    validate_command(command, parameters)


@pytest.mark.parametrize("name,extension", [
    ("open_rhino_document", ".3dm"),
    ("gh_open_document", ".gh"),
])
def test_open_forwards_the_exact_selected_file(monkeypatch, name, extension):
    connection = Mock()
    monkeypatch.setattr(tools, "get_rhino_connection", lambda _: connection)
    path = "D:/Project/工作模型" + extension
    getattr(tools, name)(None, 42, path)

    command, parameters = connection.send_command.call_args.args
    assert command == name
    assert parameters == {"rhino_document_id": 42, "file_path": path}
    validate_command(command, parameters)
