# Classify by function and verify the working model

Use the [register](parametric-model-standard.md) for persistent identity. Standardization includes [native recovery](native-recovery.md) in the editable working file. The protected original supplies the comparison. If the request is limited to attributes, keep all geometry unchanged. For timber and hybrids use [modern timber](modern-timber.md) while inferring functions.

## Map the actual construction

Use the delegated instance or discover it with `list_rhino_instances`. Read `get_context` and check the document ID, name, units, frame, tolerance, read-only flag and unsaved changes. Protect the original and preserve its authorized file digest and open state when available. For a working copy, use an authorized project destination and confirm the active copy after saving or switching. Rebind `rhino_target.instance_id` and `rhino_target.rhino_document_id`. A serial number can persist across Save As. Verify the file identity as well. Stop the affected edit if these disagree.

Keep one writer. Resolve target changes, permission denials and pending operations before continuing a write. An application script can change documents, files and network resources. A survey program has the same privileges. Use only the approved execution routes and keep the investigation separate from mutation. There is no native dry run for these scripts.

## Inventory, group and test a representative

For a small scope read by GUID. For larger work choose a project program over an authorized export, native enumeration, or page `get_objects` with `include_hidden=true`, `include_locked=true`, `include_geometry=false` and a limit up to 200. Start at offset zero. Advance by the number returned until `has_more` is false. Fail the coverage check on a repeated page, a gap, changed revision, zero progress or a mismatch between distinct IDs and `total_matching`. Restart the affected inventory on a new revision. Summaries, layer counts and repeated samples cannot establish full coverage.

Resolve the full layer path through `get_object_attributes` or the native layer table. Traverse blocks separately with nested transforms and occurrence paths. Keep root objects, occurrences and definition members in separate counts. Include hidden or locked parents, non-solids, curves, annotations and unrelated protected work. Never change a shared definition to fix a single occurrence.

Group by plausible function using source attributes, shape, placement, repetition, host and neighbors. Compare a representative, a boundary member and outliers. Use `analyze_objects`, `measure_objects`, `section_profile` or the [local section example](rebuild-existing-model.md) when a measurement can distinguish candidates. A bounding box, area, color or gap alone cannot establish profile shape, joint behavior or purpose. Split conflicting groups. Apply the [classification rules](building-classification.md) to each supported group and keep ambiguous IDs unchanged with reasons.

### From clues to batches

Keep an in-project table or a program in memory with source ID or occurrence, old layer, effective appearance, shape and scale, host or joint, proposed leaf, protected details and the observation that justifies it. Only create user-facing tables when useful. Group measured records twice.

1. **Inside each input layer.** Compare local axes, section, length distribution, openings, contact locations and repetition. Split competing uses and follow evidence across layers. A matching label or a high majority cannot settle the outliers.
2. **Inside each destination.** Compare the least similar members, trace who supports whom and exercise visibility. If isolating a function also selects an unrelated function, split by real use. If differences only affect size, finish or location, keep them as attributes.

For example, a long thin extrusion may serve as an edge trim, a brace or a frame rail. Test its contacts at both ends and along its length. A continuous cover follows a boundary. A brace bridges joints. A rail carries adjacent infill. Use demonstrated roles from the [classification dictionary](building-classification.md), and extend it for a verified new function.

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
