"""Manage a specific Rhino instance without an engineering connection."""

import asyncio
from typing import Annotated, Any

from pydantic import Field

from rhino_mcp.instance_management import public_instances, run_bridge_operation
from rhino_mcp.setup import installed_rhino

InstanceId = Annotated[str, Field(pattern=r"^si_[0-9a-f]{64}$")]
Port = Annotated[int, Field(strict=True, ge=0, le=65535)]
Delay = Annotated[int, Field(strict=True, ge=0, le=5000)]


def _run(action: str, instance_id: str, arguments: dict) -> dict:
    return run_bridge_operation(action, instance_id, arguments, installed_rhino())


async def list_rhino_instances() -> dict[str, Any]:
    """Choose a Rhino by document name before engineering calls. Lists stopped bridges; start the selected bridge when needed."""
    return {"instances": await asyncio.to_thread(public_instances)}


async def start_rhino_bridge(instance_id: InstanceId, port: Port = 0) -> dict[str, Any]:
    """Start the selected bridge. Port 0 lets Windows assign a port, or keeps an active port."""
    return await asyncio.to_thread(_run, "odstart", instance_id, {"port": port})


async def stop_rhino_bridge(instance_id: InstanceId) -> dict[str, Any]:
    """Stop only the selected bridge and close its engineering connections."""
    return await asyncio.to_thread(_run, "odstop", instance_id, {})


async def get_rhino_bridge_status(instance_id: InstanceId) -> dict[str, Any]:
    """Read the selected bridge status, actual port, and connection information."""
    return await asyncio.to_thread(_run, "odstatus", instance_id, {})


async def get_rhino_bridge_version(instance_id: InstanceId) -> dict[str, Any]:
    """Read the loaded bridge version for the selected Rhino instance."""
    return await asyncio.to_thread(_run, "odversion", instance_id, {})


async def test_rhino_bridge(
    instance_id: InstanceId, visual: bool = False, grasshopper: bool = False, delay: Delay = 500,
) -> dict[str, Any]:
    """Run native self-tests that create and edit geometry. Use only an agreed test document."""
    return await asyncio.to_thread(_run, "odtest", instance_id,
                                   {"visual": visual, "grasshopper": grasshopper, "delay": delay})
