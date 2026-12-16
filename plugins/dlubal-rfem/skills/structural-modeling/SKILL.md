---
name: structural-modeling
description: Use when the question concerns a structural model in Dlubal RFEM, including how to build it, repair its analytical representation or change its objects.
metadata:
  display-name: Structural Modeling
---

# Structural Modeling

RFEM provides native analytical objects and their current state. Bind the intended model and use its installed SDK conventions. An independent RFEM task starts from its own analytical evidence. For cross-model interpretation or physical change reporting, select the enabled RFEM Building Exchange skill.

A question may start with no chosen section, material or exact diagnosis. Read the available model, evidence and user goal first. In an explanation or diagnostic task, return the observed native state and distinguish what needs further analysis. Do not create a model, calculate, change loading or optimize simply because behavior is in question. Use the authorized analysis route only when that work is requested.

Resolve each reference from the file containing its link. Normalize the mounted path inside this skill before using `read_file`. Use the direct entry links if a nested link is unavailable. Read the current tool declarations and respect approvals. A missing result calls for inspection before retrying a write.

## Start with the task

| Requested result | First action | Read |
| --- | --- | --- |
| Build a new RFEM model | Identify the proposed target, units, frame, known design inputs and material decisions still needed | [Model Mapping](references/model-mapping.md) |
| Read or edit an open RFEM model | Bind its actual GUID and read the affected objects and dependents | [Edit and Verify](references/edit-and-verify.md) |
| Verify or save an RFEM model | Reconcile live native entities and requested saved target | [Edit and Verify](references/edit-and-verify.md) |
| Consume building inputs or return mapped physical changes | Select the enabled RFEM skill building-exchange for the exchange stage | This skill owns the RFEM native operations for that stage |

Before choosing an idealization read [Load path and abstraction](references/idealization.md). For requested actions, combinations, calculation or adequacy use structural-analysis. For requested improvement beyond adequacy use structural-optimization.

## Establish inputs and choose the route

1. Confirm the software connection, admitted operations, exact target, user-authorized scope and installed API. Use `inspect_rfem_api` for real object fields and method signatures. For an existing target, verify the model GUID and recheck it after reopening. For a paired target, also read its persistent pair identity.
2. Check material, section and A-to-B section frame, topology and host station, releases, eccentricity, support and surface roles, where applicable. Use observed geometry and accepted intent. For research adopt defensible family assumptions with their consequences. Ask only about unresolved consequential alternatives that change the brief, safety scope or authorization. Proceed on independent areas.
3. Use `write_rfem_model` once for a supported first batch in a new model. Each new initialization creates another model. For subsequent work rebind the existing target. Prefer admitted model operations for edits and further batches. Use read_rfem_objects and edit_rfem_objects for supported types with the same verified model_guid. If neither route is available, report the blocked scope. Use a caller-owned execution ID for an operation that can mutate or take time as specified by the live contract and retain it with the proposed scope and returned receipt.

## Choose a representation by what it must transmit

Trace one representative path from loaded region through members or surfaces to support. For each interface decide where force enters, which translations or rotations can transfer, and what geometry the analysis must preserve. Compare the simplest plausible representation with the next more detailed alternative against these conditions. A visual crossing alone does not establish continuity. Record evidence and sensitivity for material assumptions, releases or restraints that could change the decision.

**Example.** Several secondary members end at a curved girder. Check the curve, tangents, each true transfer station and the local section frame. Assess a native curve with intermediate host nodes before splitting. At an offset pin, check actual working length, eccentricity direction and hinge location separately. If the native combination cannot retain these, keep a justified link or segment with its parent intervals. Read back both end conditions and inspect a contrasting joint before sharing the rule. Mesh refinement alone does not create a physical joint.

For an unfamiliar assembly test which motion the simplified model permits, what load path it removes and what change would invalidate the choice. Preserve the distinction between a justified idealization and measured construction.

## Write and prove the result

1. Verify positive Z up on a new empty model before creating geometry. For an existing model, read its actual convention and apply the agreed conversion. Create and edit in the dependency order required by the adopted native objects. Check coverage between batches and read shared definitions before changing a single target.
2. Read back relevant fields including coordinates, orientation, dimensions, line/member/host relationships, release, support and signed offset. Verify relevant unchanged dependents. Check the opening view separately from base coordinates.
3. Save the bound target when requested through its declared and admitted file action. Do not use a script for file access. Rebind the saved or reopened target and check actual persisted fields as required. Record native state, save receipt and reopen evidence separately. If the destination cannot be resolved by an admitted route, retain the verified open result and report the missing save or reopen step.
4. When an RFEM operation fails or becomes uncertain, query the original execution with `get_rfem_execution` and read retained objects on the same target before submitting any missing work. Distinguish pending, rejected, failed, partial and verified outcomes.

## Return the result

Send native identities and object coverage, actual old and new values, adopted decisions and evidence, held values, and separate save and readback receipts. The RFEM analyst owns these readbacks. The coordinator selects any downstream mapping or user decision from the evidence. Calculation, loading changes, result interpretation, design checks and optimization are separately requested work.

For a modeling-only brief deliver the mapping and unresolved assumptions with the editable objects. Do not initiate loads, sizing or search.
