---
name: parametric-modeling
description: Use when a building in Rhino needs cleanup, classification, native reconstruction or parametric editing, when an import looks correct but is hard to edit or isolate, or when Grasshopper geometry, controls or publication need work.
metadata:
  display-name: Parametric Modeling
---

# Parametric Modeling

Use the branch that matches the requested deliverable. Use `get_context` to verify document, units, tolerance, frame, lock state and unsaved work. Keep one writer.

## Standardize an existing building

A designer should be able to **isolate each distinct use** and **edit the intended shapes**. Check both on the saved model. Copying source layers under a common parent and renaming faceted geometry leaves both jobs unfinished. Respect a narrower brief for inspection or attributes alone.

1. **Protect the input.** Follow the [working file and classification workflow](references/classification-workflow.md). Inspect the source archive, open it, then use `save_rhino_document` with `action=save_as` on an unused destination. After a file switch check `get_context` again.
2. **Measure first.** Run [survey.cs](scripts/survey.cs). For imported or fragmented forms use [native recovery](references/native-recovery.md) now. For timber or hybrid construction read [modern timber](references/modern-timber.md) before making the assignment plan. Use the actual joint, host and span to identify roles.
3. **Recover editable geometry.** For faceted rounds run [recover.cs](scripts/recover.cs) without arguments. Inspect independent examples and near misses with [trace.cs](scripts/trace.cs). For supported families run recover with `argv=["apply","currentKey",...]`. Check the new features and complete every justified group. Adapt the method for other defects. Keep intentional facets and existing good solids.
4. **Isolate by use.** Run [organize.cs](scripts/organize.cs) with `["map"]` on the resulting document. Compare extremes and exceptions with trace. Resolve each role in the [dictionary](references/building-classification.md). Split mixed uses and combine the same use across source layers. Record old codes, sizes and materials on objects. Assign the active keys in batches with organize `preview` and `apply` or a project program. See [assignment syntax and examples](references/classification-workflow.md#apply-the-role-map).
5. **Challenge the result.** Inspect the actual destination groups. Would hiding a function also hide a different one? Would some matching parts still show? Fix failures. Reconcile [occurrences](references/rebuild-existing-model.md), shapes, effective appearance, grouping and visibility. Save and independently read the disk model with `inspect_rhino_archive`. Report actual repairs and specific held exceptions.

### Run the programs

Call `execute_rhinocommon_csharp_code`. Pass `rhino_target` from the current working document's `get_context`, then `code` equal to `@` plus this skill's exact file path replacing `SKILL.md` with `scripts/organize.cs` or the required file. `argv` is a list of strings. Supply example IDs from the map to trace. Follow remaining pages. Read the script when adapting it. For a custom method, reuse a project program at `@/workspace/...` with new arguments. For file comparisons pass project paths in `archive_files`, then call `archives.Read(0)` on the working document. See [detached archives](references/classification-workflow.md#reconcile). After an uncertain write inspect affected IDs before retrying.

## Create, parameterize or revise

| Task | Read and act |
| --- | --- |
| Start from a brief or an existing building | Derive datums, constraints and held features using [architecture](references/architectural-modeling.md). Both routes use the same [register](references/parametric-model-standard.md). Carry the verified working identities forward. |
| Construct or repair a definition | Inspect `gh_get_document_info` and actual connections. Use [canvas](references/grasshopper-layout.md) and [generators](references/project-generators.md). Infer a local rule for new construction. Measure its domain and preserve exceptions. |
| Adjust a parameter | Trace owner, units, editable range, overrides, dependents and output using [binding](references/parameter-binding.md) and [fields](references/catalog/fields.md). Test a driver in isolation, measure the effect and an unaffected neighbor, restore and recheck. |
| Preview, publish or resume | Follow [publication](references/rhino-publication.md) and [readback](references/verify-model.md). Check the last write before retrying. Distinguish graph, preview, native objects and saved files. |

Use RhinoMCP's `get_modeling_guidance` for general operations and structural-exchange for a requested structural handoff. Ask only for decisions the evidence cannot settle. Give the actual target, changes, checks, limits and remaining work.

## Reference by function

[00 Spatial](references/catalog/00-spatial.md) · [01 Structural](references/catalog/01-structural.md) · [02 Envelope](references/catalog/02-envelope.md) · [03 Interior](references/catalog/03-interior.md) · [04 Circulation](references/catalog/04-circulation.md) · [05 Connection](references/catalog/05-connection.md) · [06 MEP](references/catalog/06-mep.md) · [07 Site](references/catalog/07-site.md) · [08 Assembly](references/catalog/08-assembly.md) · [09 Infrastructure](references/catalog/09-infrastructure.md) · [90 Reference](references/catalog/90-reference.md)

Use [IFC products](references/ifc/products.md) only when semantics matter. Look up the indicated enumeration in [A–D](references/ifc/values-a-d.md), [E–H](references/ifc/values-e-h.md), [I–P](references/ifc/values-i-p.md) or [Q–Z](references/ifc/values-q-z.md). Use the first letter after Ifc in the enumeration name.
