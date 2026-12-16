# Publish to Rhino without losing work

Separate an authorized model edit from publication of a GH solution. Organizing existing Rhino layers or user text can be a scoped native edit without baking any geometry. For GH work, preview is the default. Publishing changes the open Rhino document. Saving changes a file. Confirm each operation belongs to the request.

## Before writing

1. Bind the target and current solution. Inspect publication ownership, record-to-piece mapping, original GUIDs, previous output list, geometry and attribute state, relevant layers, units, selected and dependent records. Inventory copied originals, locked or hidden objects, manual edits and deletions. Avoid changing visibility or protection merely to force a write.
2. Compare previous published state, current Rhino state and proposed solution by piece. Partition into retain, create, update, already matches, hand-edited, missing, obsolete and conflicting. Protect user changes. Absorb a manual change as a local override only when unambiguous and authorized. Otherwise preserve it as a manual item with any broken link reported, or restore a generated version only when explicitly requested.
3. Never silently delete, resurrect or remap a piece. For removals, changed primary piece, count reduction, joins, splits or retired IDs, account for predecessors, successors, dependents and user disposition first. A missing record in a new solution alone gives no deletion authority.
4. Default to one coherent preview and no publication if any requested group conflicts. A separately authorized subset can publish only when its inputs, interfaces and joint constraints are independent. Track its revision separately. An enlarged query or shared variable cannot enlarge authorization.

## Choose one writer

**Admitted GH output application.** The GH executor hands over the actual Rhino and definition IDs, current input and output evidence, expected geometry and unique piece IDs, component instance, port, branch and current item positions. The Rhino executor confirms the same solution and target. Use `gh_apply_outputs` only where admitted. The published `component_id` is the stable piece ID, separate from the physical ID. Use either explicit items or a contiguous checked range from aligned geometry and piece-ID ports on the same component. Check full branch lengths, order, range and uniqueness. Split by target layer when required. See the [examples](architectural-modeling.md).

On this route an existing matching piece keeps its attributes. The optional existing layer applies to new objects. A copied source without a verified publication key is not automatically adopted. Establish the authorized identity mapping first. Explicitly correct intended attributes and leaf assignment through admitted Rhino operations and read them back. Do not claim this tool alone writes the entire register, updates layers on reused items or removes obsolete geometry.

**Existing project publisher.** Use this route only when implemented, inspectable, authorized and safe for the target. Do not apply the same pieces through the previous route. In profile 3.0 inspect pending changes and `publish.status`, then bind the current scope with `publish.bind`. Use `publish.apply` for one authorized write. Only enable `publish.start` for an explicit request for live synchronization with a valid owner. Stop via `publish.stop` before switching target, manual changes, undo or a fresh binding. Confirm the post-state. Do not assume a button is a persistent value or that any tool can press it. Use an available approved interaction only.

In that profile compare `RecordID`, GUID, source state and managed `ParamOwner`, `ParamKey` and `ParamSeal` where applicable. Guard against unbound fields, incomplete returns, duplicate keys, changed managed objects and unsupported removals. A preview toggle is independent of the pending write set. Binding and live state are session-specific. Reopening a definition must not silently authorize another publication.

## Reconcile in bounded groups

For each group read actual objects, names, user text, leaf, geometry, measured interfaces and counts. Verify both expected differences and protected objects. Check the solution again between groups. Stop if the target or solution changed. A failure or timeout can leave partial work. Inspect each actual range, including the result of any attempted rollback. Never retry the entire batch blindly. Reconstruct context from native evidence after a restart. Report remaining manual cases and pass the actual revision to [Readback](verify-model.md).

## Existing building with no publication keys

Inventory the scoped source GUIDs, record keys, piece roles, ownership and current publication keys. Compare distinct matched, new and ambiguous counts against the requested change. If existing objects have only RecordID, do not pass them as new outputs. Prefer the verified project writer. Otherwise, when authorized, bind each existing GUID to its unique piece key through an admitted attribute operation, re-read it, and only then publish. Check that expected replacements did not increase object count. If no safe binding exists, return a preview and the affected identities. Keep reference axes out of physical counts.

For a verified working copy, use `get_object_attributes` by GUID. If permitted and necessary, use `update_object_attributes` to set only the missing piece key. Keep other text intact. Check uniqueness across the target document and confirm the same solution and unmodified geometry before `gh_apply_outputs`. Never overwrite a conflicting key. If binding succeeded but publication failed, report both states, inspect actual objects and hold the affected group.
