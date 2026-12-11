---
name: building-exchange
description: Accept a verified Rhino and Grasshopper building handoff for RFEM, verify or refresh the paired source-to-RFEM mapping, or report actual RFEM model differences for synchronization to the building.
metadata:
  display-name: Building Exchange
---

# Building Exchange

Own the RFEM side of the exchange. Adopt an analytical representation from verified building evidence and engineering decisions. Use the enabled Structural Modeling skill for native RFEM operations.

## Start with the task

| Requested result | First action | Read |
| --- | --- | --- |
| Build or refresh RFEM from a building | Check the complete handoff, persistent pair, building revision, units and engineering evidence | [Accept a Building Handoff](references/accept-building-handoff.md) |
| Verify or refresh a mapping | Bind the paired RFEM model and read actual objects and source revision | [Accept a Building Handoff](references/accept-building-handoff.md) |
| Report or return manual or authorized RFEM edits | Compare actual RFEM fields and ordered segment membership with the saved baseline | [Model Changes](references/model-changes.md) |
| Resume incomplete work | Reconcile received revision, original execution and current RFEM state before further writes | The reference for the interrupted phase |

## Accept and build

1. Read the current verified building packet or a reference already read successfully. Confirm all batches and physical ID coverage, source revision, units, tolerance and coordinate frame. If it is incomplete or stale, request the affected data from the coordinator. Keep the current verified inputs available for independent preparation.
2. Resolve the actual analytical frame, nodes, host stations, member segmentation and transfer. Treat physical contact, releases, signed eccentricity, support freedoms and surface participation as different inputs. Record the evidence and adopted interpretation for each relevant group. Return unresolved choices by construction family and affected IDs. Continue independent preparation within the authorized scope.
3. Hand the resolved native model scope to Structural Modeling. Check actual saved RFEM identities, geometry, section orientations and object references. Build `rfem_mapping` from observed objects: map each physical component and joint to its actual native types and ordered segment IDs. Return the saved structural revision and coverage for the building role to record and reconcile the baseline.

## Read and return actual changes

1. Verify the current RFEM target and common baseline. Use the bounded native read route from Structural Modeling over actual types, numbers and parents. An SDK query with read-only intent still follows the admitted script tool's existing approval. Compare members in mapped order and classify the result by physical ID.
2. Produce `rfem_changes` with unit and frame, baseline and current revision, actual before and after values, native references and affected scope. Separate physical changes, analysis-only fields and conflicts. Inconsistent segmented values, missing identities or stale baselines require further evidence. A list of intended edits does not establish that RFEM retained them.
3. For a read-only comparison, stop after delivering the verified differences. For authorized synchronization, pass confirmed changes and baseline references to the Rhino Structural Exchange role via the coordinator. Consume the returned save/readback evidence before advancing any shared baseline. Analyze RFEM-only effects within their existing structural scope.

## Return the result

When delegating or reporting, include the exact target, source and baseline revisions, received batch coverage, resolved and pending engineering choices, native field evidence, verified mapping or changes, and save limits. On a partial write reopen the original evidence and inspect retained state. Maintain the last verified common baseline until the intended native revisions are confirmed on both sides.
