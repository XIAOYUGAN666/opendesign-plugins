---
name: parametric-modeling
description: Create, rebuild, edit, or verify editable Rhino and Grasshopper geometry, including parametric buildings, component dimensions, continuous member axes, attachments, and publication of solved geometry. Use when the requested result is a new or updated native definition or when a structural exchange needs verified building readiness.
metadata:
  display-name: Parametric Modeling
---

# Parametric Modeling

Grasshopper holds editable inputs, generating rules and dependencies. Rhino holds the published, measurable geometry. Establish the intended authority for each artifact and record the link when both are in scope.

## Start with the task

| Requested result | First action | Read |
| --- | --- | --- |
| Create from a brief | Confirm units, reference frame, design inputs, visible scope and native files requested | [Architectural Modeling](references/architectural-modeling.md) |
| Rebuild from a Rhino document | Bind the original for read-only survey and find any existing editable definition | [Rebuild an Existing Model](references/rebuild-existing-model.md) |
| Tune, edit, or verify an established definition | Bind the actual definition and read the effective value, stable ID and affected outputs | [Parametric Model Standard](references/parametric-model-standard.md) |
| Verify building readiness or publish solved outputs | Check the current solution, intended Rhino document and exact solved output bindings | [Verify Model](references/verify-model.md) |
| Prepare a structural transfer or apply RFEM changes | For the exchange phase, select the enabled Rhino skill structural-exchange by its discovered identity | Use this skill for the GH construction, edit, solve and publication stages |

## Bind and prepare

1. Read `get_context` for the assigned Rhino instance, document, units and tolerance. For Grasshopper read `gh_get_document_info` and, when working on an existing graph, `gh_get_canvas_state` or the admitted graph read. Rebind after a document switch or reopen. When several targets remain possible, resolve the target before writing.
2. Use the same [Parametric Model Standard](references/parametric-model-standard.md) for new buildings and reconstructions. If the existing definition is editable and reproducible, use it. For reconstructions keep the source document read-only. Prefer typed object and measurement tools. Use a scoped RhinoCommon measurement only when the typed result cannot yield the relevant evidence and the executing role is authorized.
3. Define independent component and piece IDs and locate editable values, physical axes, section frames and dependencies. Resolve component types and their real input and output ports before wiring. Use admitted `gh_build_graph` or `gh_mutate_graph` for graph operations and `gh_set_parameter_value` for supported parameter updates. A persistent project-specific geometry rule belongs in the editable definition.

## Solve, verify, publish

1. Solve and read warnings, effective input values, actual output types, tree paths, and stable piece IDs. Use current port, branch and item bindings. A preview supports visual checks. Measure the dimensions and reference conditions with the applicable native tools.
2. For a new or rebuilt building, sample an independent edit and one attachment-driven edit. Restore the intended values and verify that final solution. For a local edit, check changed and held values and all affected outputs. See [Verify Model](references/verify-model.md).
3. When publication is requested, use the matching solution and stable piece IDs with `gh_apply_outputs` for the bound Rhino document. Split repeated outputs into checked ranges when appropriate. Refresh the GH evidence before each released range. Inspect actual Rhino objects, identities, measurements and layers before any dependent stage. A detected solution change suspends publication until the applied pieces and current solution have been reconciled.
4. Save the requested native deliverables and verify persisted state. For readiness to exchange, require the saved and reopened definition to solve and the saved publication to match the current building revision. If a call times out after dispatch, read the current graph, published IDs and file state. Continue only the observed incomplete work.

## Send the result

The Rhino modeler surveys, measures, publishes and reads the actual Rhino document. The Grasshopper builder owns editable inputs, layout, solution and output bindings. In delegated work send the target, source revision, affected scope, accepted values and expected evidence to each role. Wait for the previous same-target write and its readback before releasing the next. Return the native document and definition identities, editable inputs and units, measured changes and held values, output bindings, save or reopen evidence and any remaining limits. A structural handoff consumes a verified building revision. Source inventory alone is survey evidence.
