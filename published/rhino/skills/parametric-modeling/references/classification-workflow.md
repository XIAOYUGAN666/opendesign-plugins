# Classify by function and verify the working model

Use the [register](parametric-model-standard.md) for persistent identity. Standardization includes [native recovery](native-recovery.md) in the editable working file. The protected original supplies the comparison. If the request is limited to attributes, keep all geometry unchanged. For timber and hybrids use [modern timber](modern-timber.md) while inferring functions.

## Protect and bind the working file

Use the delegated instance or discover it with `list_rhino_instances`. Read `get_context` for document ID, name, units, frame, tolerance, read-only state and unsaved changes. Preserve other open work. Keep the original digest and open state when available.

- To switch to a project file use `open_rhino_document`. Use the current document identity as a precondition. The connector resolves `/workspace/` paths. A macro or application script cannot resolve that prefix and its undo event belongs to the current document.
- When the source must remain unchanged, use `save_rhino_document` with `action=save_as` at an unused project destination. This operation supports a read-only source even when a survey script cannot run there. If a writable working file already exists, confirm its identity and use it.
- After a switch or Save As, rebind the instance and document from `get_context`. Verify name, writable state and the saved file. A serial number can survive Save As. If a call fails inspect its actual receipt and the files before deciding what is missing. A tool found in a catalog has not necessarily run.

## Map the actual construction

Keep one writer. Resolve target changes, permission denials and pending operations before continuing a write. An application script can change documents, files and network resources. A survey program has the same privileges. Use only the approved execution routes and keep the investigation separate from mutation. There is no native dry run for these scripts.

## Inventory, group and test a representative

For a small scope read by GUID. For larger work choose a project program over an authorized export, native enumeration, or page `get_objects` with `include_hidden=true`, `include_locked=true`, `include_geometry=false` and a limit up to 200. Start at offset zero. Advance by the number returned until `has_more` is false. Fail the coverage check on a repeated page, a gap, changed revision, zero progress or a mismatch between distinct IDs and `total_matching`. Restart the affected inventory on a new revision. Summaries, layer counts and repeated samples cannot establish full coverage.

Resolve the full layer path through `get_object_attributes` or the native layer table. Traverse blocks separately with nested transforms and occurrence paths. Keep root objects, occurrences and definition members in separate counts. Include hidden or locked parents, non-solids, curves, annotations and unrelated protected work. Never change a shared definition to fix a single occurrence.

### Compare roles in both directions

In [contrast.cs](../scripts/contrast.cs), one row collects objects with similar measured clues inside one layer. The first page interleaves the sources, starting with their largest families. It can omit rare groups. Pass `argv=["offset","page size","optional layer substring"]` as strings. Advance by the requested page size while `remaining` is positive. Review all layers including those without examples on the current page. The `axialZ` range is the absolute Z fraction of the estimated span, whereas `z` gives elevations. Neighbor prefixes and gaps point to nearby boxes only. Long spans, curved pieces, identical dimensions and broad enclosing objects can mislead the search. Resolve full IDs, check several neighbors and confirm interfaces on the true geometry. Adapt the direction test to model gravity.

Pass representative GUIDs as separate `argv` values to [trace.cs](../scripts/trace.cs). It samples three section envelopes in the local frame and measures end samples to nearby Brep surfaces. The sign of the axis can reverse. A moving section center can indicate curvature or an eccentric cut. A point-to-surface gap, a bounding overlap or a single bore cannot prove the role. Confirm the actual seating or attachment on both sides. Compare the next similar part at a different location. Narrow the selection and increase sampling where the geometry changes.

1. **From source to function.** For each distinct family, find the elements it supports, connects, covers, bounds or locates. Compare unlike examples, end stations and exceptions. Use section cuts or `analyze_objects`, `measure_objects` and `section_profile` to resolve competing hypotheses. Follow a repeated assembly to its other materials, hidden parts and incomplete siblings. A thin extrusion spanning between joints can be a brace. A similar one carrying infill is a rail. A continuous one wrapping a boundary may be a trim.
2. **From destination to evidence.** Record a proposed leaf, supporting observation, protected details and the condition that would disprove the use for each family. Keep occurrence IDs and old codes. Use the [dictionary](building-classification.md) and extend a subtype for a demonstrated new use. Test the entire population for contradictions that can be measured, then inspect extremes and exceptions in context. Change the decision or split the group when a counterexample survives. Uncertain product details can stay unset while the known function is assigned.
3. **From function back to the model.** Include adjacent and differently represented candidates outside the leaf. Verify that isolating the role shows all and only its members. Avoid splitting one role solely because it occurs at several levels or has different shapes. Repeat on the saved working model. A clean object count cannot show whether the right pieces are selected.

For a proposed map keyed by root object ID, edit the first function of the script to compare groups before writes.

~~~csharp
// proposed is your Dictionary<Guid,string> with full destination paths.
string Bucket(RhinoObject obj) => proposed.TryGetValue(obj.Id, out var path)
    ? path : "outside proposal"; // report heading only
~~~

Vary the comparison to challenge the actual labels. If a type asserts inclination, use the measured path relative to gravity. If it asserts openings, inspect passages and rims. If it asserts a joint role, trace both mating elements. A closed volume, a material or a mesh alone gives no location in a functional hierarchy. Resolve ambiguous objects as far as the model supports and protect any remaining unresolved work.

## Trial and extend

Choose one clear group and a contrasting example. Test native repair independently of attribute assignment. For the layer move itself, preserve the geometry reached by the repair, placement, inherited visibility, effective material and display color, groups and existing user data. Record expected differences before applying them. Compare `profiles.Appearance(obj)` with a fresh lookup after moving. If a layer change substitutes another finish, carry the original effective material using an existing layer or per-object binding and check again.

Use the bundled `get_modeling_guidance` organization and verification topics. Create only missing parents in order with `create_layer`, omitting parent at the root and using exact full parent paths below it. Use `update_object_attributes` by ID with the full leaf and necessary fields. For many records the admitted RhinoCommon or Python tools can enumerate and edit a checked batch in one call. Verify each layer lookup, check the return value of each change and emit the completed IDs and first failure. Keep batches short enough for the application UI. A Rhino undo record cannot guarantee recovery of arbitrary effects.

For example, this C# fragment assumes a checked Rhino object `obj` and the resolved target `leaf`. Recheck the object and leaf against the current plan before using it.

~~~csharp
var attributes = obj.Attributes.Duplicate();
attributes.LayerIndex = leaf.Index;
if (!doc.Objects.ModifyAttributes(obj.Id, attributes, true))
    throw new InvalidOperationException("Layer assignment failed for " + obj.Id);
output.AppendLine(obj.Id.ToString());
~~~

Independently read back each trial ID, its effective appearance, geometry and unchanged neighbors. Extend only a rule that holds for every included member. Keep the source revision, script digest, completed subset, exceptions and next position per batch. Resolve the residual groups with a narrower test or a different reconstruction. A demonstrated ambiguity applies only to the affected objects.

## Compare independently and resume

To audit a layer-only change independently of the native repairs, build dictionaries by unique source occurrence ID. Reject duplicate keys before indexing. Let `before` and `actual` contain comparable native snapshots. Let `planned` contain only authorized changed IDs, each with its complete expected state including protected fields. Compare normalized values at appropriate tolerances. This project Python example identifies differences without modifying Rhino.

~~~python
def reconcile(before, planned, actual):
    if not planned.keys() <= before.keys():
        raise ValueError("Plan references an unknown source ID")
    report = {"verified": [], "pending": [], "protected": [], "conflicts": []}
    for key in sorted(before.keys() | actual.keys()):
        if key not in before or key not in actual:
            status = "conflicts"
        elif key in planned and actual[key] == planned[key]:
            status = "verified"
        elif actual[key] == before[key]:
            status = "pending" if key in planned else "protected"
        else:
            status = "conflicts"
        report[status].append(key)
    return report
~~~

Resolve conflicts individually. After a timeout, cancellation or partial write, confirm the original operation settled and inspect the same target before any retry. Pending IDs are candidates only after rechecking current authorization and inputs. Never rerun the whole batch. Follow the recovery topic if state remains uncertain.

For file delivery save, inspect the disk archive independently with `inspect_rhino_archive` and repeat the [readback checks](verify-model.md). Report source-to-working mappings, confirmed and protected counts, actual changes, held reasons and the last verified revision. Give GH the supported groups and measured limits. Keep each stage's completion evidence separate.

For a dependent definition, reconcile the union of generated, retained and held identities with the verified working register. Keep these sets disjoint. Test a real driver and restore it before saving the definition. Check the saved graph against that register. A successful solve of an isolated control leaves the rest of the building to implement.
