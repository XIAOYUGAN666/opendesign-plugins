---
name: structural-modeling
description: Create, edit, inspect, save, or verify an editable native Dlubal RFEM model. Use for confirmed materials, sections, nodes, lines, members, surfaces, releases, eccentricities, supports, and native geometric and topology checks.
metadata:
  display-name: Structural Modeling
---

# Structural Modeling

RFEM provides native analytical objects and their current state. Bind the intended model and use its installed SDK conventions. An independent RFEM task starts from its own analytical evidence. For cross-model interpretation or physical change reporting, select the enabled RFEM Building Exchange skill.

## Start with the task

| Requested result | First action | Read |
| --- | --- | --- |
| Build a new RFEM model | Establish target, units, global frame and confirmed modeling inputs | [Model Mapping](references/model-mapping.md) |
| Read or edit an open RFEM model | Bind its actual GUID and read the affected objects and dependents | [Edit and Verify](references/edit-and-verify.md) |
| Verify or save an RFEM model | Reconcile live native entities and requested saved target | [Edit and Verify](references/edit-and-verify.md) |
| Consume building inputs or return mapped physical changes | Select the enabled RFEM skill building-exchange for the exchange stage | This skill owns the RFEM native operations for that stage |

## Establish inputs and choose the route

1. Confirm the software connection, admitted operations, exact target, user-authorized scope and installed API. Use `inspect_rfem_api` for real object fields and method signatures. For an existing target, verify the model GUID and recheck it after reopening. For a paired target, also read its persistent pair identity.
2. Check material, section and A-to-B section frame, topology and host station, releases, eccentricity, support and surface roles, where applicable. Use measured project evidence or a previously accepted decision. Separate inputs that can proceed from affected inputs on hold. Ask for consequential missing engineering decisions with affected IDs and evidence.
3. Use `write_rfem_model` for supported new-model batches. It creates a new RFEM model. Use the admitted `run_rfem_script` with the verified model GUID and validated SDK fields for operations outside that typed route, including edits to existing objects. Use a caller-owned execution ID for an operation that can mutate or take time and retain it with the proposed scope and returned receipt.

## Write and prove the result

1. Verify positive Z up on a new empty model before creating geometry. For an existing model, read its actual convention and apply the agreed conversion. Create and edit in the dependency order required by the adopted native objects. Check coverage between batches and read shared definitions before changing a single target.
2. Read back actual fields for the requested engineering scope: coordinates, orientation, dimensions, line/member/host relationships, release, support and signed offset. Verify relevant unchanged dependents. Check the opening view separately from base coordinates.
3. Save the bound target when requested using an admitted native route. Rebind the saved or reopened target and check actual persisted fields as required. Record native state, save receipt and reopen evidence separately. If the destination cannot be resolved by an admitted route, retain the verified open result and report the missing save or reopen step.
4. When an RFEM operation fails or becomes uncertain, query the original execution with `get_rfem_execution` and read retained objects on the same target before submitting any missing work. Distinguish pending, rejected, failed, partial and verified outcomes.

## Return the result

Send native identities and object coverage, actual old and new values, adopted decisions and evidence, held values, and separate save and readback receipts. The RFEM analyst owns these readbacks. The coordinator selects any downstream mapping or user decision from the evidence. Calculation, loading changes, result interpretation, design checks and optimization are separately requested work.
