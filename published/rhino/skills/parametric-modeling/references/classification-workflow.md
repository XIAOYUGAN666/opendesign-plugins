# Organize an existing building and verify the result

The Rhino writer owns the editable working model, its [register](parametric-model-standard.md) and readback. A survey alone answers an inspection request. When organization is requested, carry verified groups through to the requested edits and delivery. An unresolved section, connection or generator affects only dependent groups and downstream work.

## Define success in the working file

For a request to standardize an imported or disorganized model for editing, plan three independent outcomes. Preserve the source and account for its components. Make functions independently selectable. Restore clean native geometry wherever the observed construction supports it. Use [native recovery](native-recovery.md) for actual techniques and [timber and hybrid recognition](modern-timber.md) when applicable. Reserve attribute-only work for explicit limits or measured evidence that geometry needs no repair.

Inspect mixed roles inside a layer before assigning a rule. Compare geometry families and their connections. A new name on every object, a complete four-level tree or an unchanged count cannot settle these checks. Include an exception that challenges each broad rule. Keep a readback of relevant measurements for each outcome.

## Establish the source and working target

Use the delegated instance or discover it with `list_rhino_instances`. Read `get_context` and check the document ID, name, units, frame, tolerance, read-only flag and unsaved changes. Protect the original and preserve its authorized file digest and open state when available. For a working copy, use an authorized project destination and confirm the active copy after saving or switching. Rebind `rhino_target.instance_id` and `rhino_target.rhino_document_id`. A serial number can persist across Save As. Verify the file identity as well. Stop the affected edit if these disagree.

Keep one writer. Resolve target changes, permission denials and pending operations before continuing a write. An application script can change documents, files and network resources. A survey program has the same privileges. Use only the approved execution routes and keep the investigation separate from mutation. There is no native dry run for these scripts.

## Inventory, group and test a representative

For a small scope read by GUID. For larger work choose a project program over an authorized export, native enumeration, or page `get_objects` with `include_hidden=true`, `include_locked=true`, `include_geometry=false` and a limit up to 200. Start at offset zero. Advance by the number returned until `has_more` is false. Fail the coverage check on a repeated page, a gap, changed revision, zero progress or a mismatch between distinct IDs and `total_matching`. Restart the affected inventory on a new revision. Summaries, layer counts and repeated samples cannot establish full coverage.

Resolve the full layer path through `get_object_attributes` or the native layer table. Traverse blocks separately with nested transforms and occurrence paths. Keep root objects, occurrences and definition members in separate counts. Include hidden or locked parents, non-solids, curves, annotations and unrelated protected work. Never change a shared definition to fix a single occurrence.

Group by plausible function using source attributes, shape, placement, repetition, host and neighbors. Compare a representative, a boundary member and outliers. Use `analyze_objects`, `measure_objects`, `section_profile` or the [local section example](rebuild-existing-model.md) when a measurement can distinguish candidates. A bounding box, area, color or gap alone cannot establish profile shape, joint behavior or purpose. Split conflicting groups. Apply the [classification rules](building-classification.md) to each supported group and keep ambiguous IDs unchanged with reasons.

## Trial and extend

For a large model, keep the per-object inventory and planned assignments in the project or in a scoped native program. Return compact summaries and exception IDs to the conversation. Use the native document reader for binary models. Record the before counts by full path, identity, name and required attributes. Make the same measurements after the edit. If a requested change has zero affected records, verify whether the source already met that requirement. Otherwise resume at the first unassigned group.

Build a difference plan for one clear group. Check source IDs, the expected previous state, proposed names, four-level paths and evidence. Preserve geometry, placement, user text, visibility, locked state and effective display properties inherited from layers, parents and blocks. Hold changes that would alter appearance beyond scope.

Use the bundled `get_modeling_guidance` organization and verification topics. Create only missing parents in order with `create_layer`, omitting parent at the root and using exact full parent paths below it. Use `update_object_attributes` by ID with the full leaf and necessary fields. For many records the admitted RhinoCommon or Python tools can enumerate and edit a checked batch in one call. Verify each layer lookup, check the return value of each change and emit the completed IDs and first failure. Keep batches short enough for the application UI. A Rhino undo record cannot guarantee recovery of arbitrary effects.

For example, this C# fragment assumes a checked Rhino object `obj` and the resolved target `leaf`. Recheck the object and leaf against the current plan before using it.

~~~csharp
var attributes = obj.Attributes.Duplicate();
attributes.LayerIndex = leaf.Index;
if (!doc.Objects.ModifyAttributes(obj.Id, attributes, true))
    throw new InvalidOperationException("Layer assignment failed for " + obj.Id);
output.AppendLine(obj.Id.ToString());
~~~

Independently read back each trial ID, its effective appearance, geometry and unchanged neighbors. Extend only a rule that holds for every included member. Keep the source revision, script digest, completed subset, exceptions and next position per batch. Deliver the proven part even if other groups need more evidence.

## Compare independently and resume

For an attribute-only batch, build dictionaries by unique source occurrence ID. Reject duplicate keys before indexing. Let `before` and `actual` contain comparable native snapshots. Let `planned` contain only authorized changed IDs, each with its complete expected state including protected fields. Compare normalized values at appropriate tolerances. This project Python example identifies differences without modifying Rhino.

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
