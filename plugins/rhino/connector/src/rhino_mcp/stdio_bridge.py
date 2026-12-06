"""Rhino-native control handshake owned by the Rhino package."""

import json
import hashlib
import logging
import secrets
import struct
import ctypes
from contextlib import ExitStack, contextmanager
from ctypes import wintypes
from pathlib import Path
from threading import Lock
from time import monotonic, sleep

from rhino_mcp.bridge import BridgeBusy, BridgeClient, BridgeConfig, BridgeRejected, BridgeUnavailable, engineering_target
from rhino_mcp.build_identity import CONNECTOR_BUILD_ID
from rhino_mcp.instances import Target, release_version, resolve_target
from rhino_mcp.setup import installed_rhino
from rhino_mcp.validation import CONTRACTS_DIR


def _process_image(process) -> Path:
    query = ctypes.WinDLL("kernel32", use_last_error=True).QueryFullProcessImageNameW
    query.argtypes = (wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD))
    path = ctypes.create_unicode_buffer(32768)
    length = wintypes.DWORD(len(path))
    if not query(int(process), 0, path, ctypes.byref(length)):
        raise OSError("rhinoBridgeUnexpectedProcess")
    return Path(path.value).resolve()


def _read(pipe, size):
    result = bytearray()
    while len(result) < size:
        chunk = pipe.read(size - len(result))
        if not chunk:
            raise OSError("rhinoBridgeClosed")
        result.extend(chunk)
    return bytes(result)


def _frame(pipe):
    size, = struct.unpack(">I", _read(pipe, 4))
    if not 0 < size <= 65536:
        raise ValueError("invalidRhinoBridgeFrame")
    return json.loads(_read(pipe, size))


def _send(pipe, value):
    raw = json.dumps(value, separators=(",", ":")).encode()
    pipe.write(struct.pack(">I", len(raw)) + raw)


def _release_bridge(pipe, handle, generation):
    import win32pipe

    _send(pipe, {"schemaVersion": 1, "kind": "release", "generation": generation})
    deadline = monotonic() + 2
    while monotonic() < deadline:
        header, available, _ = win32pipe.PeekNamedPipe(handle, 4)
        if len(header) == 4:
            size, = struct.unpack(">I", header)
            if not 0 < size <= 65536:
                raise ValueError("invalidRhinoBridgeRelease")
            if available >= 4 + size:
                if _frame(pipe) != {"schemaVersion": 1, "kind": "released", "generation": generation}:
                    raise ValueError("invalidRhinoBridgeRelease")
                return
        sleep(0.01)
    raise TimeoutError("rhinoBridgeReleaseTimeout")


@contextmanager
def await_bridge(target: Target, *, timeout: float = 15, validation: str = "strict"):
    import pywintypes
    import win32api
    import win32file
    import win32pipe
    import win32security

    expected = installed_rhino()
    if expected is None:
        raise BridgeUnavailable("Rhino is missing or its selected installation is no longer available.")
    pid, pipe_name = target.pid, target.pipe
    security = pywintypes.SECURITY_ATTRIBUTES()
    security.SECURITY_DESCRIPTOR = win32security.ConvertStringSecurityDescriptorToSecurityDescriptor(
        "D:P(A;;GA;;;OW)", win32security.SDDL_REVISION_1
    )
    deadline = monotonic() + 10
    while True:
        try:
            handle = win32pipe.CreateNamedPipe(
                rf"\\.\pipe\{pipe_name}",
                win32pipe.PIPE_ACCESS_DUPLEX | 0x00080000, 8 | win32pipe.PIPE_NOWAIT,
                win32pipe.PIPE_UNLIMITED_INSTANCES, 65536, 65536, 0, security,
            )
            break
        except pywintypes.error as error:
            # The shared native control pipe is serialized before any command is sent.
            if error.winerror not in (5, 231) or monotonic() >= deadline:
                raise
            sleep(0.05)
    try:
        while True:
            try:
                win32pipe.ConnectNamedPipe(handle)
                break
            except pywintypes.error as error:
                if error.winerror == 535:
                    break
                if error.winerror != 536 or monotonic() >= deadline:
                    raise BridgeUnavailable("Start Rhino and load the Bridge before calling a Rhino tool.") from error
                sleep(0.05)
        win32pipe.SetNamedPipeHandleState(handle, win32pipe.PIPE_WAIT, None, None)
        peer = win32pipe.GetNamedPipeClientProcessId(handle)
        if peer != pid:
            raise ValueError("rhinoBridgeUnexpectedProcess")
        process = win32api.OpenProcess(0x1000, False, peer)
        try:
            image = _process_image(process)
        finally:
            process.Close()
        if image != expected:
            raise ValueError("rhinoBridgeUnexpectedProcess")
        if resolve_target(target.identity) != target:
            raise BridgeUnavailable("Rhino instance changed before connecting. Discover the instance again.")
        # Use a duplicate so Python's file wrapper and the original pipe have independent ownership.
        import msvcrt
        import os

        current = win32api.GetCurrentProcess()
        duplicate = win32api.DuplicateHandle(current, handle, current, 0, False, 2)
        fd = msvcrt.open_osfhandle(duplicate.Detach(), os.O_BINARY | os.O_RDWR)
        with os.fdopen(fd, "r+b", buffering=0) as pipe:
            registration = _frame(pipe)
            contract = "sha256:" + hashlib.sha256((CONTRACTS_DIR / "protocol.json").read_bytes()).hexdigest()
            if any(registration.get(key) != value for key, value in {
                "kind": "register", "protocol": "rhino-mcp-control-v1", "rhinoMajor": 8,
                "pluginId": "74a1e8f4-1134-4686-a3e5-ee8bf393dec9",
                "connectorBuildId": CONNECTOR_BUILD_ID,
                "bridgeVersion": release_version(), "contractDigest": contract,
            }.items()):
                raise BridgeUnavailable("Rhino has not loaded the Bridge for this release. Restart Rhino.")
            generation = secrets.randbelow(2**53 - 1) + 1
            token = secrets.token_hex(32)
            _send(pipe, {
                "schemaVersion": 1, "kind": "lease", "generation": generation,
                "token": token, "connectorBuildId": CONNECTOR_BUILD_ID, "contractDigest": contract,
            })
            ready = _frame(pipe)
            if (
                ready.get("kind") != "bridgeReady" or ready.get("generation") != generation
                or ready.get("capabilityDigest") != registration.get("capabilityDigest")
                or ready.get("port") != target.port
            ):
                raise ValueError("invalidRhinoBridgeReady")
            bridge = BridgeClient(BridgeConfig(
                ("127.0.0.1", target.port), timeout, generation, token, CONNECTOR_BUILD_ID, contract,
                validation_mode=validation,
            ), recover_timeouts=True)
            try:
                yield bridge
            finally:
                bridge.disconnect()
                if bridge.lifecycle_snapshot() == ("idle", 0):
                    try:
                        _release_bridge(pipe, handle, generation)
                    except (OSError, ValueError, pywintypes.error):
                        logging.getLogger(__name__).debug("Rhino Bridge lease release was not confirmed.")
    finally:
        win32file.CloseHandle(handle)


class StdioBridgeSlot:
    """Keep a connection to each selected Rhino for the connector's lifetime."""

    def __init__(self, timeout: float = 15, validation: str = "warn"):
        self._timeout = timeout
        self._validation = validation
        self._lock = Lock()
        self._connections = {}

    def send_command(self, command_type, params=None):
        import pywintypes

        from rhino_mcp.server import RhinoConnection

        target = engineering_target.get()
        if target is None:
            raise BridgeUnavailable("Select a Rhino instance and pass its identity as target.")
        instance_id = target.instance_id
        with self._lock:
            try:
                if instance_id not in self._connections:
                    with ExitStack() as lease:
                        bridge = lease.enter_context(await_bridge(
                            resolve_target(instance_id), timeout=self._timeout, validation=self._validation,
                        ))
                        connection = RhinoConnection(bridge)
                        self._connections[instance_id] = (lease.pop_all(), connection)
                return self._connections[instance_id][1].send_command(command_type, params)
            except (BridgeUnavailable, BridgeRejected):
                if pair := self._connections.pop(instance_id, None):
                    pair[0].close()
                raise
            except pywintypes.error as error:
                if error.winerror in (5, 231):
                    raise BridgeBusy("Rhino Bridge is serving another command.") from error
                raise

    def close(self):
        with self._lock, ExitStack() as leases:
            for lease, _ in self._connections.values():
                leases.enter_context(lease)
            self._connections.clear()
