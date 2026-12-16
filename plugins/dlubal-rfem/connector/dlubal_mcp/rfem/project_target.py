import os
import re
from pathlib import PureWindowsPath

import httpx

_TICKET = re.compile(r"workspace-file://127\.0\.0\.1:([1-9][0-9]{0,4})/([0-9a-f-]{36})")


def _native_path(path: str, extension: str) -> str:
    if os.getenv("OPENDESIGN_FILE_CONTRACT") != "1":
        raise ValueError("Project file operations unavailable")
    match = _TICKET.fullmatch(path)
    if (
        match is not None
        and match[1] == os.getenv("OPENDESIGN_FILE_PORT")
        and int(match[1]) <= 65535
    ):
        try:
            with httpx.Client(
                trust_env=False, follow_redirects=False, timeout=5.0
            ) as client:
                response = client.post(
                    f"http://127.0.0.1:{match[1]}/workspace-files",
                    headers={
                        "Accept": "application/json, text/event-stream",
                        "MCP-Protocol-Version": "2025-06-18",
                    },
                    json={
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "resources/read",
                        "params": {"uri": path},
                    },
                )
                response.raise_for_status()
                result = response.json()
            [resource] = result["result"]["contents"]
            target = resource["text"]
            if (
                result["id"] == 1
                and resource["uri"] == path
                and isinstance(target, str)
                and PureWindowsPath(target).is_absolute()
                and PureWindowsPath(target).suffix.lower() == extension
            ):
                return target
        except (httpx.HTTPError, ValueError, TypeError, KeyError):
            pass
    raise ValueError(
        "The workspace file target could not be resolved. Retry with an authorized /workspace/ file name."
    )
