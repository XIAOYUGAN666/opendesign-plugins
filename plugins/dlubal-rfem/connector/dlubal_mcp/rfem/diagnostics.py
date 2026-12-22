"""Public worker feedback without Python source, SDK debug dumps or local paths."""

import re
import traceback

from dlubal_mcp.core.sandbox import SCRIPT_SOURCE, ScriptRestriction

_CREDENTIAL = re.compile(
    r"(?i)\b(?:authorization|(?:api[-_ ]?)?key|token|password|secret)\b"
    r"[\s\"']*[:=]\s*['\"]?(?:bearer\s+)?[^\s,;\"']+"
)
_PATH = re.compile(
    r"(?i)(?:[a-z]:[\\/]|\\\\|(?<![a-z0-9:/])/(?:home|users|tmp|var|opt|mnt)/)"
    r"[^\r\n\"'<>|]*"
)


def public_text(value: str, secret: str | None) -> str:
    if secret:
        value = value.replace(secret, "[redacted]")
    return _PATH.sub("[local path]", _CREDENTIAL.sub("[redacted]", value))


def diagnostic(error: BaseException, text: str) -> dict:
    """Retain only the innermost caller location, never the source or stack."""
    if isinstance(error, (SyntaxError, ScriptRestriction)):
        result = {"type": type(error).__name__, "category": "validation"}
        if error.lineno:
            result["line"] = error.lineno
        if error.offset and error.offset > 0:
            result["column"] = error.offset
        return result
    original = error.__cause__ or error
    kind = type(original).__name__
    label = f"{kind} {text}".casefold()
    if "license" in label or "licence" in label:
        category = "not_licensed"
    elif isinstance(original, PermissionError) or "permission_denied" in label:
        category = "permission_denied"
    elif "unauthenticated" in label:
        category = "authentication_failed"
    elif "deadline_exceeded" in label or isinstance(original, TimeoutError):
        category = "timeout"
    else:
        category = "runtime"
    result = {"type": kind, "category": category}
    for frame in reversed(traceback.extract_tb(original.__traceback__)):
        if frame.filename == SCRIPT_SOURCE:
            result["line"] = frame.lineno
            if frame.colno is not None:
                result["column"] = frame.colno + 1
            break
    return result
