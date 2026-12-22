---
name: parametric-modeling
description: Use when a building in Rhino needs cleanup, classification, native reconstruction or parametric editing, when an import looks correct but is hard to edit or isolate, or when Grasshopper geometry, controls or publication need work.
metadata:
  display-name: Parametric Modeling
---

# Parametric Modeling

Read the task branch before committing to a method. If a plan already exists, reconcile its checks with the requested deliverable. Bind `get_context` to the actual instance and document. Check units, tolerance, visibility, locks and unsaved work. Rebind after a document switch.

## Standardize an existing building

A standardized, editable building has independently selectable functions **and** usable native shapes. Preserve the original file. Improve the working model. An explicit request for inspection, unchanged geometry or attributes only sets a narrower scope.

| What the saved working file must demonstrate | Method |
| --- | --- |
| Source and identity | Keep the input intact. Account for original objects, definition members and placed occurrences separately. Check effective materials, groups, visibility and placement before and after. |
| Editable parts | Run the [survey](scripts/survey.cs) and inspect exceptions. A valid closed solid can still consist of hundreds of faceted faces. Use [native recovery](references/native-recovery.md) to test, apply and measure supported reconstructions across each family. Keep designed details. |
| Functional selection | Use the [workflow](references/classification-workflow.md) and [dictionary](references/building-classification.md). Partition **within** each source layer by geometry, placement, host and role. Separate independent functions into `NN_System::Category::Type::Subtype`. Check the most dissimilar members of each destination together. |
| Usable result | Save, independently inspect the actual archive and repeat the survey. Compare supported candidates, changed features, remaining exceptions and separate visibility. Resolve unexplained gaps before delivery. |

For timber, light frame, mass timber or hybrid construction, use [modern timber](references/modern-timber.md) during grouping. For missing pieces, mixed assemblies and duplicates, trace [occurrences](references/rebuild-existing-model.md). A layer label or material alone does not identify a function.

**Run the survey.** In OpenDesign, use `execute_rhinocommon_csharp_code` on the bound document. Pass `code` as `@` followed by this skill's full virtual directory and `/scripts/survey.cs`. Replace only the trailing `SKILL.md` in its listed path with `scripts/survey.cs`. The program reads top-level objects and reports detached proposals. Read its code to adapt it for definitions, samples or large batches. Use an editable project program via `@/workspace/...` for repeated changes. Use the native API directly for other shapes.

A trial tests a rule. Extend it to every matching part, recheck exceptions and retain measured reasons for intentional shapes or held IDs. If results show the same faceting or mixed roles, inspect the missed families and continue. Report a partial delivery when a concrete limit remains.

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
