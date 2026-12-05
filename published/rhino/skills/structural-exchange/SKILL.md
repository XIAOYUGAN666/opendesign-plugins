---
name: structural-exchange
description: Prepare a verified structural handoff from a Rhino and Grasshopper building, or apply measured changes from the paired structural model to its editable building parameters.
metadata:
  display-name: Structural Exchange
---

# Structural Exchange

This skill owns the building side of an exchange. Use the installed Parametric Modeling skill for generation, model edits, and native publication. The paired structural software owns its object numbers, analytical decisions, and verified change source.

## Start with the task

| Task | First action | Read |
| --- | --- | --- |
| Check readiness for handoff | Bind the published Rhino document and its saved Grasshopper definition, then verify the pair and source revision | [Engineering Handoff](references/engineering-handoff.md) |
| Prepare or refresh the forward handoff | Extract continuous axes, construction evidence, editable parameter links and held conditions from the verified building | [Engineering Handoff](references/engineering-handoff.md) |
| Apply an RFEM change or acknowledge an analysis-only edit | Read the paired baseline, verify the source revision and classify the received change by physical effect | [Return to the Building](references/return-to-building.md) |
| Resume after a timeout or partial save | Read actual model identities, persisted metadata, current values, and save receipts | [Return to the Building](references/return-to-building.md) |

## Prepare the handoff

Reuse a conforming building. If the requested structural result requires a missing or incomplete parametric building, refer the affected scope to Parametric Modeling. If the user requested readiness only, deliver the verified building and its handoff.

With the Rhino modeler and Grasshopper builder, record signed-axis orientation, station from A, section frame, junction evidence, applicability of surfaces, local parameter keys, and intentional held interfaces. Identify physical observations, adopted values, and unresolved questions explicitly. Forward the verified building revision and its complete data, with typed distinctions between geometric contact, transfer, release, eccentricity, and support. Use the guarded document-read example in [Engineering Handoff](references/engineering-handoff.md) and the guarded write example in [Return to the Building](references/return-to-building.md) for bound document metadata.

## Apply a verified return

Accept a verified mapping or changes from the paired RFEM target and compare with the stored baseline. Resolve each accepted physical change to a specific editable parameter and its dependent pieces. Hand the GH role the changed field, old and new values, target revision, dependencies and held conditions. Solve, measure, and have the Rhino role publish and read back the affected scope on the same target. Record analysis-only changes without rebuilding building geometry. Surface conflicts with the specific competing values and choices.

## Coordinate and hand off

If coordinating a forward exchange, pass the verified building data to the RFEM Building Exchange skill when the user requests a structural model. For a return, ask that skill for actual measured changes and retain the baseline identity. Pass only confirmed records and evidence across roles in complete, checked batches. Report the pair, revisions, received and applied IDs, affected and held values, and remaining questions. Advance the common baseline after the applicable native save and readback receipts agree.
