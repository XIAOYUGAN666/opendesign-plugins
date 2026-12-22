def asset_general_strategy() -> str:
    """Inspect, construct and verify Rhino geometry with the bundled modeling guide."""
    from rhino_mcp.guidance import modeling_guidance

    return modeling_guidance("overview")["content"]


def rhinoscript_workflow() -> str:
    """Select a working document and verify in-process RhinoScript operations."""
    return """
    Read get_context before editing. Use its verified instance_id and
    rhino_document_id in rhino_target. Add the active gh_document_id when
    working on a specific definition. Consult get_rhinoscript_docs or
    search_rhinoscript_functions for unfamiliar signatures.

    When authorized, call execute_rhinoscript_python_code with rhino_target
    and code. For example, inspect the selected document with
    import scriptcontext as sc
    print(sc.doc.RuntimeSerialNumber)

    Code runs in Rhino and may write to documents or files. Print changed IDs
    and counts, check failures and verify the affected objects separately.
    A runtime failure or cancellation can leave partial changes. Reconcile an
    uncertain result before any further writes. Never repeat an unconfirmed edit.
    """
