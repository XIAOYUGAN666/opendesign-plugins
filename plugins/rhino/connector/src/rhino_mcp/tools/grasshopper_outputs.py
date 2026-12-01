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


def gh_apply_outputs(
    ctx: Context,
    rhino_document_id: int,
    gh_document_id: str,
    outputs: list[GrasshopperOutput],
) -> dict[str, Any]:
    """Write solved Grasshopper data-tree items as identifiable Rhino objects.

    Use the active document identities from get_context and gh_get_document_info.
    For each actual geometry result, specify the component instance_id, output
    index, branch indices and item index observed in the solved definition.
    Give each Rhino representation its own stable component_id. Reapplying
    that ID updates the existing object's geometry while preserving attributes.
    An optional existing layer applies to newly created objects. The result
    reports which Rhino objects were created, updated, or already matched.
    """
    return send_grasshopper_command(ctx, "gh_apply_outputs", {
        "rhino_document_id": rhino_document_id,
        "gh_document_id": gh_document_id,
        "outputs": [item.model_dump(exclude_none=True) for item in outputs],
    })
