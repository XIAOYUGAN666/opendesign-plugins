---
name: structural-modeling
description: Create, edit, inspect, save, and verify an editable native Dlubal RFEM model from confirmed analytical inputs or an existing RFEM model. Use for native materials, sections, nodes, lines, members, surfaces, releases, eccentricities, and supports.
metadata:
  display-name: Structural Modeling
---

# Structural Modeling

RFEM owns its analytical objects and current native model state. Bind the intended RFEM target and use the installed SDK conventions. A new independent RFEM model can use confirmed analytical inputs without a building pair.

## Start with the task

| Task | First action | Read |
| --- | --- | --- |
| Build a native structural model | Verify units, global frame, section directions and confirmed modeling decisions | [Model Mapping](references/model-mapping.md) |
| Modify or inspect an open RFEM model | Bind the current native model, scope, and actual objects and dependents | [Edit and Verify](references/edit-and-verify.md) |
| Save, reopen, or verify a result | Read actual fields and target identity before declaring the result | [Edit and Verify](references/edit-and-verify.md) |
| Consume a building handoff or return mapped physical differences | Select the installed RFEM skill building-exchange for the exchange part | The other skill specifies its own input and receipts |

## Establish inputs

Confirm the target, admitted tools, and installed API. Determine the applicable material, section, member type, support and surface behavior. Resolve joint geometry, load transfer, releases and eccentricity separately. Use project evidence or an authorized idealization. Group questions about missing terms that change a modeling decision. Prepare independent inputs while waiting. Write only confirmed fields for the affected scope.

## Write and check each change

Set and verify global positive Z up on a new empty model before geometry. Check the upright opening view separately. Build or update native objects in their actual dependency order. Use write_rfem_model for a supported new-model task. Follow the initialization example in [Model Mapping](references/model-mapping.md) and the read, guarded write and save examples in [Edit and Verify](references/edit-and-verify.md) where the admitted script route is needed. After an uncertain operation, read its execution and actual model state before retrying.

Read actual object fields, especially coordinates, dimensions, section orientation, hosted topology, releases, supports and signed offsets in their reported frames. Save and reopen or read back the native target as requested. Test a held condition when an edit has shared dependents.

## Coordinate and hand off

If coordinating, give the RFEM analyst the target, confirmed input revision, authorized scope and receipts expected. The analyst reads this skill, binds the actual target, chooses the native methods, and returns object identities, modeling decisions, measured fields, and save and readback receipts. Calculation, result interpretation and design optimization have their own requested scope.
