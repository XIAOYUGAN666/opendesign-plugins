---
name: parametric-modeling
description: Use when a building in Rhino needs cleanup, classification, native reconstruction or parametric editing, when an import looks correct but is hard to edit or isolate, or when Grasshopper geometry, controls or publication need work.
metadata:
  display-name: Parametric Modeling
---

# Parametric Modeling

Read the task branch before committing to a method. If a plan already exists, reconcile its checks with the requested deliverable. Bind `get_context` to the actual instance and document. Check units, tolerance, visibility, locks and unsaved work. Rebind after a document switch.

## Standardize an existing building

Deliver an editable native working model in which a designer can isolate each real use. Protect the original. A successful rename or an unchanged imported solid alone does not meet both goals. For inspection or attribute-only work, respect that narrower scope.

Start with the [working file](references/classification-workflow.md). Read the source with `inspect_rhino_archive`, open with `open_rhino_document` and create the working copy with `save_rhino_document` (`action=save_as`). Verify writable identity after switching. Use a single writer.

| Decision | Method and evidence |
| --- | --- |
| What is here? | Survey before choosing a strategy. For timber or hybrid work consult [modern timber](references/modern-timber.md) before assigning roles. For faceting, seams, open or fragmented shapes read [native recovery](references/native-recovery.md) before accepting a geometry policy. |
| What does each part do? | Compare roles within and across source layers using sections, hosts, joints and exceptions. Select `NN_System::Category::Type::Subtype` from the [dictionary](references/building-classification.md) or extend for a demonstrated use. Store source codes, material and geometry type as attributes. Test each leaf for wrong inclusions and missing members. |
| What can the designer edit? | Test a detached reconstruction and a near miss. Confirm fit, protected features and intent. Apply justified repairs across the eligible families. Narrow or change method for exceptions. A candidate count is a starting observation. |
| Does the file work? | Independently read the saved file using `inspect_rhino_archive`. Reconcile [occurrences](references/rebuild-existing-model.md), shape gains, placement, visibility, grouping and effective appearance. Recheck isolation on the actual destinations. Resolve contradictions before reporting. |

### C# programs you can run directly

Use `execute_rhinocommon_csharp_code` on the verified copy. For `code` use `@` followed by this skill's actual path replacing `SKILL.md` with `scripts/<file>.cs`. Supply `argv` as strings. Keep the verified `rhino_target`. Adapt a project program for unusual forms, definitions or other coordinate frames.

- [survey.cs](scripts/survey.cs) measures native feature opportunities. [contrast.cs](scripts/contrast.cs) samples across layers. Follow remaining pages with `argv=["32","32"]` for the next default contrast page or filter with `["0","32","path substring"]`.
- [trace.cs](scripts/trace.cs) accepts example GUIDs in `argv`. Compare different roles and outliers using cuts and near surfaces. Verify actual contacts and gravity.
- [recover.cs](scripts/recover.cs) previews compatible round stocks and bores without changing the document. Compare proposed changes and representative fits. For justified edits, pass `["apply","currentKey",...]` for the chosen groups and independently remeasure. Leave designed facets intact.

Act on failed checks. Give the affected scope and concrete reasons for any remaining limits.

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
