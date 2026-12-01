from unittest.mock import Mock

import jsonschema
import pytest

from rhino_mcp.tools import grasshopper_outputs
from rhino_mcp.validation import validate_command


DEFINITION_ID = "2ed91f73-49ac-4acb-af73-26f5e696d645"
COMPONENT_ID = "a0d62394-a118-422d-abb3-6af115c75b25"


def test_apply_outputs_uses_the_explicit_data_tree_item(monkeypatch):
    send = Mock(return_value={"objects": []})
    monkeypatch.setattr(grasshopper_outputs, "send_grasshopper_command", send)
    mapping = grasshopper_outputs.GrasshopperOutput(
        component_id="POST-01", instance_id=COMPONENT_ID,
        output_index=2, branch=[0, 4], item_index=3,
    )

    grasshopper_outputs.gh_apply_outputs(None, 42, DEFINITION_ID, [mapping])

    _, command, parameters = send.call_args.args
    assert command == "gh_apply_outputs"
    validate_command(command, parameters)
    assert parameters == {
        "rhino_document_id": 42,
        "gh_document_id": DEFINITION_ID,
        "outputs": [{
            "component_id": "POST-01", "instance_id": COMPONENT_ID,
            "output_index": 2, "branch": [0, 4], "item_index": 3,
        }],
    }


def test_apply_outputs_requires_an_explicit_branch():
    with pytest.raises(jsonschema.ValidationError):
        validate_command("gh_apply_outputs", {
            "rhino_document_id": 42,
            "gh_document_id": DEFINITION_ID,
            "outputs": [{
                "component_id": "POST-01", "instance_id": COMPONENT_ID,
                "output_index": 2, "item_index": 3,
            }],
        })


def test_apply_outputs_can_pair_a_slice_of_solved_geometry_and_ids(monkeypatch):
    send = Mock(return_value={"objects": []})
    monkeypatch.setattr(grasshopper_outputs, "send_grasshopper_command", send)
    selection = grasshopper_outputs.GrasshopperOutputRange(
        instance_id=COMPONENT_ID, geometry_output_index=1,
        component_id_output_index=2, branch=[4, 9], start_index=1000,
        count=500, layer="Framing",
    )

    grasshopper_outputs.gh_apply_outputs(None, 42, DEFINITION_ID, output_range=selection)

    _, command, parameters = send.call_args.args
    assert command == "gh_apply_outputs"
    validate_command(command, parameters)
    assert parameters == {
        "rhino_document_id": 42,
        "gh_document_id": DEFINITION_ID,
        "output_range": {
            "instance_id": COMPONENT_ID, "geometry_output_index": 1,
            "component_id_output_index": 2, "branch": [4, 9],
            "start_index": 1000, "count": 500, "layer": "Framing",
        },
    }


@pytest.mark.parametrize("count", [0, 1025])
def test_apply_outputs_rejects_invalid_range_lengths(count):
    with pytest.raises(jsonschema.ValidationError):
        validate_command("gh_apply_outputs", {
            "rhino_document_id": 42, "gh_document_id": DEFINITION_ID,
            "output_range": {
                "instance_id": COMPONENT_ID, "geometry_output_index": 1,
                "component_id_output_index": 2, "branch": [0],
                "start_index": 0, "count": count,
            },
        })


def test_apply_outputs_requires_one_selection_mode():
    with pytest.raises(ValueError, match="exactly one"):
        grasshopper_outputs.gh_apply_outputs(None, 42, DEFINITION_ID)
