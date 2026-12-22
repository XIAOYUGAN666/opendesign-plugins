---
name: parametric-modeling
description: Use when a building needs to be organized, reconstructed or made adjustable in Rhino, a Grasshopper definition needs work, or building components are missing from published geometry, hard to classify or failing to move together.
metadata:
  display-name: Parametric Modeling
---

# Parametric Modeling

Infer the requested outcome from the user’s words and the building context. A question may need only an explanation. Distinguish inspection, editing, preview, publication and file delivery. Read only the reference needed for the current step.

Resolve each reference from the file containing its link. Normalize the mounted path inside this skill before using `read_file`. Use the direct entry links if a nested link is unavailable. Read the current tool declarations and respect approvals. A missing result calls for inspection before retrying a write.

## Start with the task

Track each deliverable separately. For organization followed by a definition, save and verify classified edits first. Pass those records to GH. A saved copy proves only source protection. Apply a successful trial to all supported groups. Record blocked IDs and reasons, then continue independent work.

| Intent or symptom | First useful action | Read when needed |
| --- | --- | --- |
| Something is missing, duplicated, mixed up or hard to select | Trace visibility, parent layers, blocks, object identities, previews and prior publication before rebuilding anything | [Existing model](references/rebuild-existing-model.md) and [Classification](references/building-classification.md) |
| Organize or standardize an existing building, including before GH or exchange | Verify a working copy, inventory once, trial a supported group, read it back and finish the proven scope independently | [Workflow](references/classification-workflow.md), [Classification](references/building-classification.md) and [Register](references/parametric-model-standard.md) |
| Create from a brief, make an existing design adjustable, or recover missing logic | Find datums, intended constraints and what must stay fixed. Reuse valid parts of an existing definition | [Architecture](references/architectural-modeling.md) and [Register](references/parametric-model-standard.md) |
| A value needs changing or an edit has no effect | Find the affected records, effective input, overrides, downstream users and actual output | [Binding](references/parameter-binding.md) and [Fields](references/catalog/fields.md) |
| Build or improve the definition, layout or local construction | Read its graph and dependencies. Pick the smallest rule that preserves the design | [Canvas](references/grasshopper-layout.md) and [Generators](references/project-generators.md) |
| Show a result, update Rhino, save or resume interrupted work | Separate the current solution, visible preview, actual objects and saved revisions | [Publication](references/rhino-publication.md) and [Readback](references/verify-model.md) |

For an isolated Rhino measurement or geometry operation, use the admitted RhinoMCP tools directly. Consult `get_modeling_guidance` by topic when relevant. For building readiness, transfer or an incoming physical change, use the enabled Rhino structural-exchange entry for the exchange stage. Keep definition and building edits here. Find each skill by its actual source and path. No reference grants tool access.

## Keep the work grounded

1. Reuse the authorized target. Read `get_context` before editing and after large changes. Check units, tolerance, frame, document, visibility and selection. For GH read `gh_get_document_info` and the current canvas or graph. Rebind after switching targets. If only an image is available, describe visible evidence and keep unmeasured facts open.
2. Read just the relevant branch, IDs, counts and exceptions. Follow actual host, family, dependency and output relationships. Use native operations or an admitted scoped program for enumeration and comparisons. Check complete coverage in bounded groups. Preserve unrelated edits and unresolved originals.
3. Both starting points use one register. Resolve each record to four functional layer levels, an identity, measured or specified inputs, a rule or retained shape, and explicit relationships. Source is provenance. Select from the system sheets below and add a supported local rule when needed. Never fill gaps with a placeholder layer, guessed dimensions, silent removals or a scaled approximation.
4. Prefer verified existing controls. For an edit, determine the effective scope and held references before solving. If the task needs a missing generator, build it in the project using admitted operations. Ask the user only about consequential decisions the evidence cannot settle. Continue independent preparation.
5. Inspect the actual result against the requested change and held conditions. Stop after preview if that is the goal. For publication, give one writer the current IDs, solution, ordered geometry and piece addresses. Confirm native objects before saving. Respect a specified in-place destination. Keep an original safe when rebuilding into a working pair.

## Decide what must remain editable

Start from the next change the design must survive. For a new floor layout derive the grid, levels, host boundaries and openings before repeated geometry. For an import use repeated placement, profiles and joints to infer the same relationships. Preserve measured exceptions. A pattern observed once is a hypothesis. Compare a contrasting bay before promoting it to a family rule.

Trace each request from effective input through constraints and dependents to published pieces. For each proposed structural variable report its writable owner, unit, legal values, held edge or axis, shared consumers, local exceptions and a measurement. Mark it as driven, rebuildable with a named missing rule, or retained geometry only. For an authorized trial change one driver on an isolated state, solve, measure the intended and protected outputs, restore and recheck. A panel echo proves only a value changed.

**Example.** Widen second-floor windows holding the left jamb in the elevation frame. Protect other floors and local overrides. Drive frame and opening together. Check clear width, jamb, cut and an unselected neighbor. If the cut stays fixed, inspect host references before extending the change.

## Lookup and return

[00 Spatial](references/catalog/00-spatial.md) · [01 Structural](references/catalog/01-structural.md) · [02 Envelope](references/catalog/02-envelope.md) · [03 Interior](references/catalog/03-interior.md) · [04 Circulation](references/catalog/04-circulation.md) · [05 Connection](references/catalog/05-connection.md) · [06 MEP](references/catalog/06-mep.md) · [07 Site](references/catalog/07-site.md) · [08 Assembly](references/catalog/08-assembly.md) · [09 Infrastructure](references/catalog/09-infrastructure.md) · [90 Reference](references/catalog/90-reference.md)

Use [IFC products](references/ifc/products.md) only when semantics matter. Look up the indicated enumeration in [A–D](references/ifc/values-a-d.md), [E–H](references/ifc/values-e-h.md), [I–P](references/ifc/values-i-p.md) or [Q–Z](references/ifc/values-q-z.md). Use the first letter after Ifc in the enumeration name.

Return the actual target and scope, counts by disposition, measured changes and kept conditions, editable controls and limits, unresolved IDs, and separate evidence for the definition, preview, publication and requested files. If a write response is missing, inspect the same target and resume only the missing stage.

If no existing rule fits, infer a local construction from measured invariants, explicitly track its valid domain and keep unmatched details safe. State which future edits it supports.
