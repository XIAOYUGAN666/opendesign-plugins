---
name: parametric-modeling
description: Create, rebuild, edit, or verify an editable Rhino and Grasshopper building or component. Use for live geometry, individual parameters, continuous structural axes where applicable, and correct regeneration of attached construction.
metadata:
  display-name: Parametric Modeling
---

# Parametric Modeling

The Grasshopper definition owns generation inputs and dependencies. The Rhino document holds the published, measurable geometry. Bind both before editing and keep the generation and publication receipts together.

## Start with the task

| Task | First action | Read |
| --- | --- | --- |
| Generate from a brief | Establish units, origin, grid, levels, design inputs and intended visible construction | [Architectural Modeling](references/architectural-modeling.md) |
| Rebuild an open model | Bind the original and measure the physical components and construction | [Rebuild an Existing Model](references/rebuild-existing-model.md) |
| Check or edit a conforming model | Read the saved definition, stable IDs, effective values and attachments | [Parametric Model Standard](references/parametric-model-standard.md) |
| Publish or verify solved outputs | Verify current output ports and piece IDs, then bind the intended Rhino document | [Verify Model](references/verify-model.md) |
| Prepare a structural handoff or apply a verified external change | Select the installed Rhino skill structural-exchange for the exchange part | The other skill specifies its own input and receipts |

## Bind and build

Use the admitted instance tools and get_context for the Rhino document. Use gh_get_document_info for the current Grasshopper identity. Refresh both after switching or reopening. Reuse a conforming definition after checking editable inputs, saved state, and current output.

For buildings, use the same register, canvas, and generation rules for a brief or a rebuild. For general parametric work, apply the relevant parts of the standard to the requested scope. Keep each physical component and its output pieces independently identifiable. Build continuous axes for applicable load-bearing members and explicit attachment dependencies for dependent pieces.

Use the register described in [Parametric Model Standard](references/parametric-model-standard.md). For a survey, start with the typed operations and read the measurement example in [Rebuild an Existing Model](references/rebuild-existing-model.md). For a new definition, follow the native construction and family example in [Architectural Modeling](references/architectural-modeling.md). Adapt code to the current project only where needed. Bind actual component ports when wiring a definition.

## Check each change

Solve and read current outputs. For a new or reconstructed building, measure one independent change and one change that propagates through an attachment. For local edits, measure the modified geometry and affected dependencies and check the stated held conditions. Use the matching solve to publish by stable piece ID to the bound Rhino document. Save, reopen and verify the requested native deliverables.

## Coordinate and hand off

If coordinating, assign survey, Rhino publication and Rhino measurement to the Rhino modeler. Assign generation, parameter edits, and solution verification to the Grasshopper builder. Send the requested outcome, identities, input revision, and evidence expected. Each role reads this skill and the references for its task.

When this skill is a prerequisite for structural conversion, start from the current building and verify its readiness or complete the reconstruction. Keep architectural generation and ordinary geometric measurement moving while structural assumptions are being resolved. Return an editable, verified definition and published Rhino geometry to Structural Exchange; a read-only inventory is an input to that work.

Return the current definition and document identities, editable values, output bindings, measured geometry, relevant save and readback receipts, and any verification limits. Resume interrupted work from observed native state.
