---
name: structural-exchange
description: Use when a building design needs to inform structural work such as RFEM, when its readiness or correspondence is unclear, or when structural decisions may affect the Rhino or Grasshopper design.
metadata:
  display-name: Structural Exchange
---

# Structural Exchange

Own the building side of the exchange. Use the enabled Rhino Parametric Modeling skill for GH generation, editing, solving and publication. The paired RFEM side owns its analytical decisions, native object addresses, and measured changes.

Start with any verified evidence, even a screenshot or unpaired model. Distinguish advice, readiness, preparation, conversion and return. For advice or inspection report evidence and gaps without editing, solving, publishing or pairing.

Resolve each reference from the file containing its link. Normalize the mounted path inside this skill before using `read_file`. Use the direct entry links if a nested link is unavailable. Read the current tool declarations and respect approvals. A missing result calls for inspection before retrying a write.

## Start with the task

| Requested result | First action | Read |
| --- | --- | --- |
| Check readiness | Bind the building and any paired Grasshopper definition. Identify the existing saved revision and requested scope | [Engineering Handoff](references/engineering-handoff.md) |
| Prepare structural input or build the corresponding RFEM model | Establish the verified editable building revision before issuing a formal handoff | [Engineering Handoff](references/engineering-handoff.md) |
| Receive a forward mapping or apply a returned RFEM change | Bind the same pair and recover the applicable source revisions and baseline | [Return to the Building](references/return-to-building.md) |
| Recover a partial save or publication | Inspect native identities, current data and old and proposed revision values | The reference for the interrupted phase |

## Before a search that must return to the building

Tell the coordinator what each editable quantity can actually do. Match the physical key and its pieces to the effective GH input, unit, local frame, protected faces, allowed values, dependent controls and actual output measurement. Identify consumers outside the requested group. Mark each change as directly representable, requiring an authorized rule change, or structural study only. If a return is required, limit eligible proposals to representable changes or obtain the missing design decision before spending on trials. No write is implied by this review.

**Example.** Two analysis segments of one arch return different depths. Check whether the building rule permits a taper or distinct zones at the measured station. A constant-depth driver cannot represent the pair. Keep the edit in preview, show the two intervals and protect newer group edits. Never average the depths or split the object silently.

## Forward exchange

1. The Rhino modeler reads the actual source and traces the saved Rhino and GH identities. For a check-only request, use the currently available readback and saved evidence. Report reproducibility as unverified if it requires opening or recomputing a definition outside the requested scope. Request any script approval required by the existing tool when reading document data. When the request includes preparing or converting the building, reuse its verified editable definition or complete the missing scope with Parametric Modeling. If only a .3dm is available, reconstruct the editable definition and publish to its working Rhino companion before proceeding.
2. Read the matching solution and native Rhino publication. Verify stable component and piece IDs, directed physical axes, section frames, parameters and dependency references. Collect measured contact, boundary and construction evidence. Keep measured observations, already adopted idealizations and open engineering issues distinct.
3. Assemble the complete `building_handoff` from the verified revision. Retain unit, frame, physical ID and batch coverage. If the requested outcome includes RFEM, the coordinator hands the records to the RFEM executor using Building Exchange. Send exact checked records or a reference that the receiver can actually open. A survey or a screenshot supports the evidence but cannot replace this phase.
4. If a forward mapping is returned, verify its building revision, actual RFEM saved revision and item coverage. Confirm the building revision is still current. Commit the common baseline using the applicable native save and readback evidence.

## Return exchange

1. The RFEM executor using Building Exchange supplies measured changes. Check the paired revisions, look up the real GH input and dependents for each physical change, and compare baseline, current building and proposed values in compatible units. Record analysis-only changes without regenerating geometry.
2. Only for an authorized return, apply confirmed physical changes through Parametric Modeling in coherent groups. Protect manual Rhino changes, deletions, untracked shared consumers and unmapped topology. Hold a conflicted batch in preview unless an independent subset is authorized. Verify the new input, resulting geometry and held references. Publish from the same checked solution and read actual Rhino objects. The readback includes already-applied fields that matched the proposal.
3. Report conflicts by field with the baseline, current and proposed values, evidence and affected IDs. Await a decision before writing the conflicting scope. Advance the common baseline after write receipts and required structural checks agree. After interruption, read actual payloads and native state before any replay.

## Coordinate and close

Pass source identities, revision, units, scope, decisions and evidence to the role that owns the next stage. A role asks only for a consequential decision it could not establish from evidence. It returns the affected IDs or construction families and independent work that can continue. Return the pair and revisions, verified handoff or mapping, applied and held fields, partial stages and unresolved decisions.

## Scope of a commit

Preview a conflicted batch by default. A separately authorized group may advance only if its dependencies are independent and both sides can persist and read a verified group receipt. Keep the last whole-pair marker until all scopes agree. For the next comparison prefer the committed group values and revisions for covered fields. Uncommitted groups inherit the earlier common values. If scoped history cannot be retained, do not partially publish.

For an existing building, separate the physical key in the exchange from the per-piece publication key. Hand the verified mapping to the Rhino modeler. A missing publication key on an existing object requires reconciliation before replacement. Treat no match as a conflict unless creation was explicitly intended.

Classify the requested output, not only the optimization driver. For a membrane, analysis prestress may stay structural, an installation value needs a persistent field if requested, and the form-found surface needs a verified geometric route. An indirect mapping is sufficient when it reproduces the required output within the agreed tolerance.

For a return carrying an adequacy or optimization claim, if the realized building changes analysis inputs beyond the evaluated state, retain the prior common marker until affected checks pass and both saves are verified. Record actual writes and pending checks. On resume skip matching fields. For data-only sync, commit verified correspondence and mark affected results stale.
