---
name: building-exchange
description: Use when RFEM needs to reflect a building, when structural objects are hard to trace to the design, or when differences between the structural and building models need explaining or reconciling.
metadata:
  display-name: Building Exchange
---

# Building Exchange

Own the RFEM side of the exchange. Adopt an analytical representation from verified building evidence and engineering decisions. Use the enabled Structural Modeling skill for native RFEM operations.

Begin with the available structural context, even if a handoff, mapping or baseline is missing. Trace candidate source objects and prior saved correspondence. For a comparison, verify that the same pair, field meaning and interval can be compared. Without a recoverable baseline, report a current snapshot or a measured cross-model mismatch. Do not invent an earlier value, date, author or cause. For a first handoff, verify coverage before any dependent write.

Resolve each reference from the file containing its link. Normalize the mounted path inside this skill before using `read_file`. Use the direct entry links if a nested link is unavailable. Read the current tool declarations and respect approvals. A missing result calls for inspection before retrying a write.

## Start with the task

| Requested result | First action | Read |
| --- | --- | --- |
| Build or refresh RFEM from a building | Check the complete handoff, persistent pair, building revision, units and engineering evidence | [Accept a Building Handoff](references/accept-building-handoff.md) |
| Verify or refresh a mapping | Bind the paired RFEM model and read actual objects and source revision | [Accept a Building Handoff](references/accept-building-handoff.md) |
| Report or return manual or authorized RFEM edits | Compare actual RFEM fields and ordered segment membership with the saved baseline | [Model Changes](references/model-changes.md) |
| Resume incomplete work | Reconcile received revision, original execution and current RFEM state before further writes | The reference for the interrupted phase |

## Accept and build

1. Read the current verified building packet or a reference already read successfully. Confirm all batches and physical ID coverage, source revision, units, tolerance and coordinate frame. If it is incomplete or stale, request the affected data from the coordinator. Keep the current verified inputs available for independent preparation.
2. Before refreshing an existing RFEM target, compare both sides with their last committed values. Protect independent RFEM changes and analysis-only fields. Missing baselines and divergent edits block affected writes. Resolve the actual analytical frame, nodes, host stations, member segmentation and transfer. Treat physical contact, releases, signed eccentricity, support freedoms and surface participation as different inputs. Record the evidence and adopted interpretation for each relevant group. Return unresolved choices by construction family and affected IDs. Continue independent preparation within the authorized scope.
3. Hand the resolved native model scope to Structural Modeling. Check actual saved RFEM identities, geometry, section orientations and object references. Build `rfem_mapping` from observed objects. Map each physical component and joint to its actual native types and ordered segment IDs. Return the saved structural revision and coverage for the building role to record and reconcile the baseline.

## Reconcile before assigning or resuming

Build a two-way index of physical identity and representation, including direction and intervals for split items, parents for subordinate objects, units, member axes and analytical-only links. Verify that each required interval is covered once per intended representation. Record omissions and shared definitions. Matching by proximity or by an object number alone can join unrelated revisions.

**Example.** A new storey layout arrives after a write timed out. Check the original execution first. Read the bound revision, member ends, section and level in the current model. If a reused member number now describes another span, reconcile with the prior physical key and host. Classify intended records as already equal, missing, conflicting or unresolved. Only resume proven missing writes on the matching revision within the original authority. A changed source requires a new comparison.

Before optimization, return the proposed variable's RFEM target, shared consumers, section axes, dependency changes and attainable readback to the coordinator. Distinguish a feasible structural edit from a confirmed architectural binding.

## Read and return actual changes

1. Verify the current RFEM target and common baseline. Use the bounded native read route from Structural Modeling over actual types, numbers and parents. An SDK query with read-only intent still follows the admitted script tool's existing approval. Compare members in mapped order and classify the result by physical ID.
2. Produce `rfem_changes` with unit and frame, baseline and current revision, actual before and after values, native references and affected scope. Separate physical changes, analysis-only fields and conflicts. Inconsistent segmented values, missing identities or stale baselines require further evidence. Report missing bindings, unmapped objects, changed topology and retired or new segments separately. Compare retained values even if they came from a manual edit, automation or an optimization process. A list of intended edits does not establish that RFEM retained them.
3. For a read-only comparison, stop after delivering the verified differences. For authorized synchronization, pass confirmed changes and baseline references to the Rhino executor using Structural Exchange via the coordinator. Consume the returned save/readback evidence before advancing any shared baseline. Analyze RFEM-only effects within their existing structural scope.

## Return the result

When delegating or reporting, include the exact target, source and baseline revisions, received batch coverage, resolved and pending engineering choices, native field evidence, verified mapping or changes, and save limits. On a partial write reopen the original evidence and inspect retained state. Maintain the last verified common baseline until the intended native revisions are confirmed on both sides.

## Scope of a commit

Preview a conflicted batch by default. A separately authorized group may advance only if its dependencies are independent and both sides can persist and read a verified group receipt. Keep the last whole-pair marker until all scopes agree. For the next comparison prefer the committed group values and revisions for covered fields. Uncommitted groups inherit the earlier common values. If scoped history cannot be retained, do not partially publish.

Report unmapped changes separately, including the reason and measured extent. Keep the prior verified mapping available.

For prestressed construction distinguish a solver initial state, a specified installation value and the resulting geometry. Report their units, reference state, affected identities and required destinations separately. A deformed display is not a fabrication surface.

For a return carrying an adequacy or optimization claim, if the realized building changes analysis inputs beyond the evaluated state, retain the prior common marker until affected checks pass and both saves are verified. Record actual writes and pending checks. On resume skip matching fields. For data-only sync, commit verified correspondence and mark affected results stale.
