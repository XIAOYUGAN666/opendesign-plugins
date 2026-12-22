"""AST-based sandbox validator and safe builtins for script execution."""

import ast

SCRIPT_SOURCE = "<rfem-script>"
FORBIDDEN_AST_NODES = (ast.Import, ast.ImportFrom)

FORBIDDEN_NAMES = frozenset(
    {
        "__import__",
        "eval",
        "compile",
        "exec",
        "execfile",
        "globals",
        "locals",
        "__class__",
        "__subclasses__",
        "__bases__",
        "__mro__",
        "__code__",
        "__builtins__",
        "breakpoint",
        "open",
        "input",
    }
)

SAFE_BUILTINS: dict = {
    "abs": abs,
    "all": all,
    "any": any,
    "max": max,
    "min": min,
    "sum": sum,
    "print": print,
    "range": range,
    "len": len,
    "float": float,
    "int": int,
    "list": list,
    "dict": dict,
    "enumerate": enumerate,
    "str": str,
    "bool": bool,
    "tuple": tuple,
    "set": set,
    "bytes": bytes,
    "type": type,
    "object": object,
    "round": round,
    "sorted": sorted,
    "zip": zip,
    "map": map,
    "filter": filter,
    "isinstance": isinstance,
    "hasattr": hasattr,
    "getattr": getattr,
    "setattr": setattr,
    "repr": repr,
    "True": True,
    "False": False,
    "None": None,
    "Exception": Exception,
    "ValueError": ValueError,
    "TypeError": TypeError,
    "RuntimeError": RuntimeError,
}


class ScriptRestriction(ValueError):
    def __init__(self, message, node):
        super().__init__(message)
        self.lineno = node.lineno
        self.offset = node.col_offset + 1


def compile_script(code: str, available_objects: str = "app, math"):
    """Reject invalid code before the connector admits an operation."""
    tree = ast.parse(code, filename=SCRIPT_SOURCE)
    for node in ast.walk(tree):
        if isinstance(node, FORBIDDEN_AST_NODES):
            raise ScriptRestriction(
                f"Import statements are disabled. Use the pre-injected objects: {available_objects}.",
                node,
            )
        if isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
            raise ScriptRestriction(f"Access to '{node.id}' is not allowed.", node)
        if isinstance(node, ast.Attribute) and (
            node.attr.startswith("_") or node.attr in {"format", "format_map"}
        ):
            raise ScriptRestriction(f"Access to '{node.attr}' is not allowed.", node)
    return compile(tree, SCRIPT_SOURCE, "exec")


def validate_code_ast(code: str, available_objects: str = "app, math") -> str | None:
    try:
        compile_script(code, available_objects)
    except SyntaxError as error:
        return f"SyntaxError: {error}"
    except ScriptRestriction as error:
        return str(error)
    return None


def script_builtins(print_function):
    """Reduce accidental escape paths; this is not OS isolation for hostile code."""

    def public_getattr(obj, name, *default):
        if (
            not isinstance(name, str)
            or name.startswith("_")
            or name in {"format", "format_map"}
        ):
            raise ValueError("Private or reflective attribute access is disabled")
        return getattr(obj, name, *default)

    def public_setattr(obj, name, value):
        public_getattr(obj, name, None)
        return setattr(obj, name, value)

    result = SAFE_BUILTINS.copy()
    result.update(
        print=print_function,
        getattr=public_getattr,
        setattr=public_setattr,
        hasattr=lambda obj, name: public_getattr(obj, name, None) is not None,
    )
    return result


def execute_script(code, namespace, *, preamble=""):
    """Shared privileged boundary; preamble is supplied only by the host.

    Consolidates the existing product executors. AST checks reduce accidental
    misuse but are not an OS sandbox; script tools require explicit enablement.
    """
    run_compiled_script(compile_script(code), namespace, preamble=preamble)


def run_compiled_script(compiled, namespace, *, preamble=""):
    # Give caller code its own line numbers, independent of the helper preamble.
    if preamble:
        exec(compile(preamble, "<orientation>", "exec"), namespace, namespace)  # noqa: S102
    exec(compiled, namespace, namespace)  # noqa: S102
