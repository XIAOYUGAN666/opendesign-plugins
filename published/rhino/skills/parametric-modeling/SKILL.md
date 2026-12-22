---
name: parametric-modeling
description: Use when a building in Rhino needs cleanup, classification, native reconstruction or parametric editing, when an import looks correct but is hard to edit or isolate, or when Grasshopper geometry, controls or publication need work.
metadata:
  display-name: Parametric Modeling
---

# Parametric Modeling

Read the task branch before committing to a method. If a plan already exists, reconcile its checks with the requested deliverable. Bind `get_context` to the actual instance and document. Check units, tolerance, visibility, locks and unsaved work. Rebind after a document switch.

## Standardize an existing building

Protect the input and establish [one writable working model](references/classification-workflow.md) before scripts. Use `open_rhino_document` for project files and `save_rhino_document` with `action=save_as` for a new destination, including from a read-only source. Verify the current name, ID and writable state in `get_context`. The user must be able to select a real function by itself **and** edit its native shapes. For an explicit inspection or attributes-only request, preserve geometry.

### Discover the building before deciding the groups

Use [contrast.cs](scripts/contrast.cs) to find different uses hidden together, and [survey.cs](scripts/survey.cs) to find avoidable faceting. Both read the bound document. In OpenDesign, pass `code` to `execute_rhinocommon_csharp_code` as `@` plus the listed skill path with the trailing `SKILL.md` replaced by `scripts/contrast.cs` or `scripts/survey.cs`. Inspect the source and adapt it in `@/workspace/...` for definitions, batches, other forms or a different coordinate frame.

| Deliverable | How to decide and verify |
| --- | --- |
| Functional selection | Follow the [workflow](references/classification-workflow.md) and [dictionary](references/building-classification.md). Trace the ends, supports, mating parts and repeated assemblies of unlike examples in each source layer, including hidden members. Test competing roles. Use [modern timber](references/modern-timber.md) for timber or hybrid construction. |
| Independently useful controls | Assign `NN_System::Category::Type::Subtype` by demonstrated use. Keep old codes, material, import state and geometry type in attributes. Repeat the contrast check on **destinations**. Verify each claim in a name against its members. A rare conflicting member matters even when all paths have four levels. |
| Editable native parts | Use [native recovery](references/native-recovery.md). A valid closed solid may still have hundreds of faceted faces. Recover supported features across each family. Investigate open fragments, meshes and guides against their physical siblings. Preserve intentional differences. |
| Saved result | Read back the archive independently. Reconcile [occurrences](references/rebuild-existing-model.md), identity, effective appearance, grouping, visibility and placement. Measure native features. Isolate each use and look for both unrelated inclusions and missing members. |

If a check fails, repair the affected set and recheck it. Give a concrete reason and the affected identities for any residual limitation. A list of renamed objects or a successful geometry pass alone leaves the job incomplete.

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
