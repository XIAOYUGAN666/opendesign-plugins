"""Windows Rhino instance status and safe target selection for the Connector."""

import ctypes
import json
import os
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from time import sleep

from rhino_mcp._connector_process import running_records, select_instance
from rhino_mcp.build_identity import RELEASE_VERSION

_CONTROL_PREFIX = "rhino-mcp-control-v1"
_STATUS_TTL = timedelta(seconds=8)
MANAGEMENT_PROTOCOL = 2


def release_version() -> str:
    return RELEASE_VERSION


def _local_app_data() -> Path:
    if configured := os.environ.get("LOCALAPPDATA"):
        return Path(configured)
    # OpenDesign launches both the Agent Server and connectors with a minimal environment.
    # Ask Windows for the same known folder used by the native plug-in.
    path = ctypes.create_unicode_buffer(260)
    if ctypes.windll.shell32.SHGetFolderPathW(None, 0x001C, None, 0, path):
        raise OSError("rhinoInstanceDirectoryUnavailable")
    return Path(path.value)


def _read_instance(pid: int, created: int) -> dict:
    try:
        path = _local_app_data() / "RhinoMcpBridge" / "instances" / f"{pid}.json"
        for attempt in range(3):
            try:
                with path.open("rb") as stream:
                    raw = stream.read(65537)
                break
            except (FileNotFoundError, PermissionError):
                # Windows can briefly hide or lock the target during Rhino's File.Replace.
                if attempt == 2:
                    raise
                sleep(0.025)
        if len(raw) > 65536:
            return {}
        value = json.loads(raw)
        updated = datetime.fromisoformat(value["updatedAt"])
        if updated.tzinfo is None or abs(datetime.now(timezone.utc) - updated) > _STATUS_TTL:
            return {}
        if value["pid"] != pid or value["created"] != str(created):
            return {}
        if value.get("managementProtocol") != MANAGEMENT_PROTOCOL or value.get("bridgeVersion") != release_version():
            return {}
        state, port = value.get("status"), value.get("port")
        if state == "stopped":
            return value if port is None else {}
        if state not in {"listening", "connected"} or type(port) is not int or not 1 <= port <= 65535:
            return {}
        return value
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return {}


def instances() -> list[tuple[str, int, dict]]:
    results = []
    for name, pid, created in running_records("Rhino.exe"):
        if pid <= 0 or created <= 0:
            continue
        identity = select_instance([(name, pid, created)], "Rhino.exe")
        if identity is not None:
            results.append((identity, pid, _read_instance(pid, created)))
    return results


@dataclass(frozen=True)
class Target:
    identity: str
    pid: int
    port: int
    created: str

    @property
    def pipe(self) -> str:
        return f"{_CONTROL_PREFIX}-{self.pid}"


def resolve_target(identity: str) -> Target:
    from rhino_mcp.bridge import BridgeUnavailable

    for instance, pid, status in instances():
        if instance != identity:
            continue
        if not status:
            raise BridgeUnavailable("目标 Rhino 尚未加载新版 Bridge，请重新启动 Rhino。")
        if status["port"] is None:
            raise BridgeUnavailable("目标 Rhino 的 Bridge 已停止，请先调用 start_rhino_bridge。")
        return Target(instance, pid, status["port"], status["created"])
    raise BridgeUnavailable("实例标识未匹配当前窗口。用 list_rhino_instances({}) 重新列出实例，按文档名称选取返回的 instance_id。")
