"""Exercise the managed process and session with a local, non-network SDK double."""

import os
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from dlubal.api import common, rfem
from dlubal.api.rfem import application

from dlubal_mcp import plugin_stdio

TRIAL = "00000000-0000-4000-8000-000000000001"
ACTIVE = "00000000-0000-4000-8000-000000000002"


class Application:
    def __init__(self, *, api_key_name, api_key_value, url, port):
        assert api_key_name == "" and api_key_value == "managed-fixture"
        assert (url, port) == ("localhost", 9123)
        self.data = Path(os.environ["PLUGIN_DATA"])

    def close_connection(self):
        pass

    def get_application_info(self):
        return SimpleNamespace(version="6.16.0005")

    def get_active_model(self):
        return common.ModelId(guid=ACTIVE)

    def get_model_list(self):
        return SimpleNamespace(
            model_info=[common.ModelId(guid=m) for m in (ACTIVE, TRIAL)]
        )

    def get_base_data(self, optional_model_id=None):
        return rfem.BaseData()

    def create_object(self, obj, model_id=None):
        with (self.data / "writes").open("a", encoding="utf-8") as stream:
            stream.write(f"{model_id.guid} {obj.no}\n")

    def create_model(self, *, name):
        (self.data / "created").touch()
        return common.ModelId(guid=TRIAL)

    def close_all_models(self, *, save_changes):
        raise AssertionError("Session-wide call reached the SDK")

    def calculate_all(self, *, skip_warnings, model_id=None):
        assert not skip_warnings and model_id.guid == TRIAL
        with (self.data / "solves").open("a", encoding="utf-8") as stream:
            stream.write(f"{model_id.guid}\n")
        deadline = time.monotonic() + 12
        while not (self.data / "release").exists():
            if time.monotonic() > deadline:
                raise TimeoutError("No initial receipt while the solver was running")
            time.sleep(0.01)
        return common.OperationResult(succeeded=True)

    def has_results(self, *, model_id):
        return SimpleNamespace(
            value=model_id.guid == TRIAL and (self.data / "release").exists()
        )

    def export_to(self, *, filepath, export_attributes, model_id):
        assert model_id.guid == TRIAL
        Path(filepath).write_text("node_number = 41\n", encoding="utf-8")


if __name__ == "__main__":
    binding = {
        "executable": sys.executable,
        "build": "6.16.0005.287",
        "sdkVersion": "2.16.5",
    }
    with (
        patch.object(plugin_stdio, "bound_installation", return_value=binding),
        patch.object(application, "Application", Application),
    ):
        plugin_stdio.main()
