from typing import Any

from mcp.server.mcpserver import Context
from pydantic import BaseModel, ConfigDict

from rhino_mcp.tools._grasshopper_common import send_grasshopper_command


class GrasshopperOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    component_id: str
    instance_id: str
    output_index: int
    branch: list[int]
    item_index: int
    layer: str | None = None


class GrasshopperOutputRange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    instance_id: str
    geometry_output_index: int
    component_id_output_index: int
    branch: list[int]
    start_index: int
    count: int
    layer: str | None = None


def gh_apply_outputs(
    ctx: Context,
    rhino_document_id: int,
    gh_document_id: str,
    outputs: list[GrasshopperOutput] | None = None,
    output_range: GrasshopperOutputRange | None = None,
) -> dict[str, Any]:
    """Write solved Grasshopper data-tree items as identifiable Rhino objects.

    Use the active document identities from get_context and gh_get_document_info.
    Use outputs to select individual geometry items. Use output_range for a
    contiguous slice of two solved output ports from the same component. Both
    ports must have the requested branch, with equal lengths and unique text
    component IDs aligned by index with the geometry. Specify exactly one of
    outputs and output_range.
    Give each Rhino representation its own stable component_id. Reapplying
    that ID updates the existing object's geometry while preserving attributes.
    An optional existing layer applies to newly created objects. The result
    reports which Rhino objects were created, updated, or already matched.
    """
    if (outputs is None) == (output_range is None):
        raise ValueError("Specify exactly one of outputs and output_range.")
    parameters: dict[str, Any] = {
        "rhino_document_id": rhino_document_id,
        "gh_document_id": gh_document_id,
    }
    if outputs is not None:
        parameters["outputs"] = [item.model_dump(exclude_none=True) for item in outputs]
    if output_range is not None:
        parameters["output_range"] = output_range.model_dump(exclude_none=True)
    return send_grasshopper_command(ctx, "gh_apply_outputs", parameters)
