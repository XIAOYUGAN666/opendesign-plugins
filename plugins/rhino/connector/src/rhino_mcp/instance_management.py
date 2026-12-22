"""Setup actions for the Rhino instance list and native commands."""

import ctypes
import os
from ctypes import wintypes
from time import monotonic, sleep

from rhino_mcp.instances import MANAGEMENT_PROTOCOL, instances, release_version

COMMANDS = {"odstart", "odstop", "odstatus", "odversion", "odtest"}


def _window(pid: int, status: dict) -> int | None:
    import win32gui
    import win32process

    handle = status.get("windowHandle")
    if type(handle) is int and win32gui.IsWindow(handle):
        if win32process.GetWindowThreadProcessId(handle)[1] == pid:
            return handle
    if status:
        return None
    windows = []

    def collect(hwnd, _):
        if (win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd)
                and win32process.GetWindowThreadProcessId(hwnd)[1] == pid):
            windows.append(hwnd)
        return True

    win32gui.EnumWindows(collect, None)
    return windows[0] if windows else None


def _status(records: list[tuple[str, int, dict]]) -> dict:
    items = []
    for identity, pid, state in records:
        active = state.get("clients") or []
        latest = state.get("activity") or {}
        fields = {
            "softwareVersion": state.get("softwareVersion"),
            "bridgeVersion": state.get("bridgeVersion"),
            "grasshopperLoaded": state.get("grasshopperLoaded", False),
            "grasshopperDocumentName": state.get("grasshopperDocumentName"),
            "port": state.get("port"),
            "portSource": state.get("portSource"),
            "startedAt": state.get("startedAt"),
            "connectionScope": "仅本机",
            "lastCommandAt": latest.get("lastCommandAt"),
            "lastCommand": latest.get("lastCommand"),
            "commandCount": latest.get("commandCount", 0),
            "bridgeLoaded": bool(state),
            "bridgeStatus": state.get("status", "notLoaded"),
        }
        clients = [{key: client.get(key) for key in ("connectedAt", "lastCommandAt", "lastCommand", "commandCount")}
                   for client in active]
        items.append({"id": identity, "label": state.get("documentName") or "Rhino 8", "fields": fields,
                      "primary": len(records) == 1,
                      "actionsAvailable": bool(state), "clients": clients})
    return {"type": "completed", "items": items}


def public_instances() -> list[dict]:
    return [
        {
            "instance_id": identity,
            "document_name": status.get("documentName"),
            "grasshopper_document_name": status.get("grasshopperDocumentName"),
            "bridge_version": status.get("bridgeVersion"),
            "status": status.get("status", "notLoaded"),
            "port": status.get("port"),
        }
        for identity, _, status in instances()
    ]


def _failure(reason: str, message: str) -> dict:
    return {"type": "failed", "reason": reason, "message": message}


def _open_management(pid: int, created: str, expected):
    import msvcrt
    import win32con
    import win32file
    import win32pipe

    from rhino_mcp.stdio_bridge import _owned_process, _process_image

    path = rf"\\.\pipe\rhino-mcp-management-v{MANAGEMENT_PROTOCOL}-{pid}-{created}"
    win32pipe.WaitNamedPipe(path, 2000)
    handle = win32file.CreateFile(path, win32con.GENERIC_READ | win32con.GENERIC_WRITE,
                                  0, None, win32con.OPEN_EXISTING, 0, None)
    try:
        peer = wintypes.ULONG()
        query = ctypes.WinDLL("kernel32", use_last_error=True).GetNamedPipeServerProcessId
        query.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.ULONG))
        if not query(int(handle), ctypes.byref(peer)) or peer.value != pid:
            raise OSError("unexpectedRhinoInstance")
        process = _owned_process(pid)
        try:
            if _process_image(process) != expected:
                raise OSError("unexpectedRhinoExecutable")
        finally:
            process.Close()
        fd = msvcrt.open_osfhandle(int(handle.Detach()), os.O_BINARY | os.O_RDWR)
        return os.fdopen(fd, "r+b", buffering=0)
    finally:
        handle.Close()


class _TimedPipeReader:
    def __init__(self, pipe, timeout: float):
        import msvcrt

        self.pipe = pipe
        self.handle = msvcrt.get_osfhandle(pipe.fileno())
        self.deadline = monotonic() + timeout

    def read(self, size: int) -> bytes:
        import win32pipe

        while monotonic() < self.deadline:
            _, available, _ = win32pipe.PeekNamedPipe(self.handle, 0)
            if available:
                return self.pipe.read(min(available, size))
            sleep(0.025)
        raise TimeoutError("Rhino operation reply timed out.")


def run_bridge_operation(action: str, instance_id: str, arguments: dict, expected) -> dict:
    import pywintypes

    selected = next(((pid, state) for key, pid, state in instances() if key == instance_id), None)
    if selected is None:
        return {"action": action, "success": False, "reason": "rhinoInstanceUnavailable",
                "output": "目标 Rhino 实例已退出。"}
    pid, status = selected
    if action not in COMMANDS or not status or expected is None:
        return {"action": action, "success": False, "reason": "bridgeNotLoaded",
                "output": "目标 Rhino 尚未加载新版 Bridge，请重新启动 Rhino。"}
    from rhino_mcp.stdio_bridge import _frame, _send

    dispatched = False
    try:
        with _open_management(pid, status["created"], expected) as pipe:
            request = {**arguments, "action": action, "protocol": MANAGEMENT_PROTOCOL,
                       "created": status["created"]}
            dispatched = True
            _send(pipe, request)
            reply = _frame(_TimedPipeReader(pipe, 585 if action == "odtest" else 6))
        if (type(reply.get("success")) is not bool or not isinstance(reply.get("output"), str)
                or reply.get("action") != action or reply.get("bridgeVersion") != release_version()):
            raise ValueError("invalidRhinoManagementReply")
        return reply
    except (pywintypes.error, OSError, ValueError, KeyError):
        return {
            "action": action, "success": False,
            "reason": "rhinoActionUnconfirmed" if dispatched else "rhinoManagementUnavailable",
            "output": "无法确认 Rhino 命令结果，请先查询实例状态。" if dispatched else "无法连接目标 Rhino 的管理通道。",
        }


def run_action(action: str, arguments: dict, expected) -> dict:
    if action == "status":
        return _status(instances())
    identity = arguments.get("instanceId")
    if not isinstance(identity, str) or not identity:
        return _failure("rhinoInstanceUnavailable", "请先选择当前 Rhino 实例。")
    if action == "locate":
        import win32con
        import win32gui

        selected = next(((pid, state) for key, pid, state in instances() if key == identity), None)
        hwnd = _window(*selected) if selected is not None else None
        if hwnd is None:
            return _failure("rhinoWindowUnavailable", "找不到目标 Rhino 窗口。")
        if win32gui.IsIconic(hwnd):
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        win32gui.SetForegroundWindow(hwnd)
        return {"type": "completed"}
    reply = run_bridge_operation(action, identity,
                                 {key: value for key, value in arguments.items() if key != "instanceId"}, expected)
    if reply["success"]:
        return {"type": "completed", "output": reply["output"]}
    return {"type": "failed", "reason": reply["reason"], "output": reply["output"]}
