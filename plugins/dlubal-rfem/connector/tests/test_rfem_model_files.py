from types import SimpleNamespace
from uuid import uuid4

import pytest

from dlubal_mcp.rfem.model_files import transfer


def test_save_as_switch_is_not_isolation(tmp_path):
    current = SimpleNamespace(guid=str(uuid4()), path=str(tmp_path / "a.rf6"))

    def save_model(**kw):
        current.path = kw["path"]
        (tmp_path / "b.rf6").write_bytes(b"sample")

    app = SimpleNamespace(
        get_model_list=lambda: SimpleNamespace(model_info=[current]),
        save_model=save_model,
    )
    result = transfer(app, current, tmp_path / "b.rf6", "save_as", False, lambda: None)
    assert (
        result["written"]
        and not result["reopened"]
        and not result["isolation_verified"]
    )
    with pytest.raises(ValueError):
        transfer(app, current, tmp_path / "b.rf6", "create", False, lambda: None)
    with pytest.raises(ValueError):
        transfer(app, current, tmp_path / "c.rf6", "update", False, lambda: None)


def test_no_results_does_not_silently_save(tmp_path):
    current = SimpleNamespace(guid=str(uuid4()), path="")
    app = SimpleNamespace(get_model_list=lambda: SimpleNamespace(model_info=[current]),
                          has_results=lambda **_: SimpleNamespace(value=False))
    with pytest.raises(ValueError, match="No computed"):
        transfer(app, current, tmp_path/"b.rf6", "create", True, lambda: pytest.fail("mutated"))


def test_legacy_ticket_cannot_be_used_without_contract(monkeypatch):
    from dlubal_mcp.rfem.project_target import _native_path
    monkeypatch.delenv("OPENDESIGN_FILE_CONTRACT", raising=False)
    with pytest.raises(ValueError):
        _native_path("workspace-file://127.0.0.1:3333/" + str(uuid4()), ".rf6")


def test_save_as_rebinds_replaced_guid(tmp_path):
    before = SimpleNamespace(guid=str(uuid4()), path=str(tmp_path / "a.rf6"))
    after = SimpleNamespace(guid=str(uuid4()), path=str(tmp_path / "b.rf6"))
    opened = [before]
    def save_model(**kwargs):
        opened[:] = [after]
        (tmp_path / "b.rf6").touch()
    app = SimpleNamespace(get_model_list=lambda: SimpleNamespace(model_info=opened), save_model=save_model)
    result = transfer(app, before, tmp_path / "b.rf6", "save_as", False, lambda: None)
    assert result["model_guid"] == after.guid
    assert result["previous_guid"] == before.guid and not result["isolation_verified"]
