# Parametric Model Standard

Use four consistent canvas groups:

1. **Project & References** — units, origin, grid, levels, document pairing, intent, tolerance and base parameters.
2. **Find & Edit** — component and joint selection by persistent ID, effective values and source, typed individual overrides, attachment controls and the affected dependency list.
3. **Generate Geometry & Axes** — legible family branches for solids, continuous structural axes, reference surfaces and joints. Show a labeled path from controls to generated parts. Report invalid dependency cycles or incompatible values.
4. **Preview, Check & Publish** — validated geometry, stable piece IDs, component IDs, continuous axes, reference surfaces, handoff records, and revision. Show the affected objects, validation status, and publication readiness.

The register links each physical component to its names and family, applicable design and geometry inputs, source evidence, pieces, axis, material, layer and attachment references. Key data by IDs. Use data tree branches to group related outputs; join records by ID. Persist the generation inputs and editable controls in the native Grasshopper definition. Keep actual dimensional units visible.

Define a canonical A-to-B orientation and local width and depth directions for every structural axis. Preserve type and stations on a continuous physical member. Record which neighboring components meet the axis at an end or station. Publish axes separately on Structural Axes or the established equivalent layer with the same semantic role. Physical members remain continuous at intermediate joints. The analytical model owns node objects.

Assign component IDs once in the persistent register, for example B-014 for a beam and J-019 for a junction. Group labels and names may change without renumbering. Derive geometry piece IDs from the component ID and its persistent output role, for example B-014/body. For repeated pieces, use a saved instance key. Preserve established identity when geometry changes. Record any deliberate split, merge or retirement. Use the piece ID when publishing an individual object and store the physical component ID separately as object metadata. Preserve conventional layers and appearance on the generated building.

Use stable document pairing and source revision. A Rhino preview may reflect an unsaved solution. Mark a building ready for exchange only after validating the current Grasshopper solution, publishing the intended result, and reading the native targets back.

## Component register header

Use this header when a project needs a component register. Keep generation inputs in the native Grasshopper definition.

~~~csv
component_id,name,family,layer,material_ref,axis_ref,section_ref,frame_ref,parameter_ref,attachment_ref,geometry_piece_refs,source_evidence_ref
~~~

## What qualifies as ready for exchange

Record the persistent pair and building revision, current Rhino and GH addresses, native save and reopen evidence, effective parameters, verified piece and physical component coverage, and axes and junctions applicable to the requested scope. A revision is ready when it can regenerate its intended Rhino output with the expected geometry, identities and dependencies. If a temporary test edit was applied, restore and recheck the intended inputs and solution before reporting the production revision. Shape evidence without a usable definition is an input to reconstruction.
