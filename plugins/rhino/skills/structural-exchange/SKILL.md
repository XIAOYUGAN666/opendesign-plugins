---
name: structural-exchange
description: Prepare or verify a Rhino and Grasshopper building for RFEM structural modeling, including readiness, building handoff and verified updates to the building from a paired RFEM model.
metadata:
  display-name: Structural Exchange
---

# Structural Exchange

Own the building side of the exchange. Use the enabled Rhino Parametric Modeling skill for GH generation, editing, solving and publication. The paired RFEM side owns its analytical decisions, native object addresses, and measured changes.

## Start with the task

| Requested result | First action | Read |
| --- | --- | --- |
| Check readiness | Bind the building and any paired Grasshopper definition. Identify the existing saved revision and requested scope | [Engineering Handoff](references/engineering-handoff.md) |
| Prepare structural input or build the corresponding RFEM model | Establish the verified editable building revision before issuing a formal handoff | [Engineering Handoff](references/engineering-handoff.md) |
| Receive a forward mapping or apply a returned RFEM change | Bind the same pair and recover the applicable source revisions and baseline | [Return to the Building](references/return-to-building.md) |
| Recover a partial save or publication | Inspect native identities, current data and old and proposed revision values | The reference for the interrupted phase |

## Forward exchange

1. The Rhino modeler reads the actual source and traces the saved Rhino and GH identities. For a check-only request, use the currently available readback and saved evidence. Report reproducibility as unverified if it requires opening or recomputing a definition outside the requested scope. Request any script approval required by the existing tool when reading document data. When the request includes preparing or converting the building, reuse its verified editable definition or complete the missing scope with Parametric Modeling. If only a .3dm is available, reconstruct the editable definition and publish to its working Rhino companion before proceeding.
2. Read the matching solution and native Rhino publication. Verify stable component and piece IDs, directed physical axes, section frames, parameters and dependency references. Collect measured contact, boundary and construction evidence. Keep measured observations, already adopted idealizations and open engineering issues distinct.
3. Assemble the complete `building_handoff` from the verified revision. Retain unit, frame, physical ID and batch coverage. If the requested outcome includes RFEM, the coordinator hands the records to the RFEM Building Exchange role. Send exact checked records or a reference that the receiver can actually open. A survey or a screenshot supports the evidence but cannot replace this phase.
4. If a forward mapping is returned, verify its building revision, actual RFEM saved revision and item coverage. Confirm the building revision is still current. Commit the common baseline using the applicable native save and readback evidence.

## Return exchange

1. The RFEM Building Exchange role supplies measured changes. Check the paired revisions, look up the real GH input and dependents for each physical change, and compare baseline, current building and proposed values in compatible units. Record analysis-only changes without regenerating geometry.
2. Apply confirmed physical changes through Parametric Modeling in coherent groups. Verify the new input, resulting geometry and held references. Publish from the same checked solution and read actual Rhino objects. The readback includes already-applied fields that matched the proposal.
3. Report conflicts by field with the baseline, current and proposed values, evidence and affected IDs. Await a decision before writing the conflicting scope. Advance the common baseline after the agreed changes and their native save/readback receipts match. After interruption, read actual payloads and native state before any replay.

## Coordinate and close

Pass source identities, revision, units, scope, decisions and evidence to the role that owns the next stage. A role asks only for a consequential decision it could not establish from evidence; it returns the affected IDs or construction families and independent work that can continue. Return the pair and revisions, verified handoff or mapping, applied and held fields, partial stages and unresolved decisions.
