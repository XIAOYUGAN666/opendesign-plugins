# Building classification and disposition

Use one system across new, imported and rebuilt work. The deliverable is a building that people can isolate, measure and edit. Start with the current target and a read-only survey. For explicit attribute-only work preserve all geometry. For editable standardization inspect import quality and [restore recoverable native shapes](native-recovery.md) in the authorized working copy while preserving design, placement and appearance. Use [timber evidence](modern-timber.md) where applicable.

For an existing building use the [classification workflow](classification-workflow.md) to test and complete the supported scope. Continue proven groups when another group lacks evidence. Missing generation rules or analytical axes affect only work that depends on them.

## Identify before acting

1. Include visible, hidden, locked and parent-layer objects, instance and definition identities, nested world transforms, curves, annotations, openings, booleans and imported fragments. Compare solids, faces and meshes in the correct units. Count actual occurrences separately from definitions and previews. A selection or visible summary cannot prove completeness.
2. Read the available source attributes, issued design evidence and the user's current decisions. Check function, host, shape, local sections, contact, repetition and exceptions. A source layer, material color, bounding box, coincidence or a single sample is only a clue. Classify consequences of removal for geometry, editability and dimensions.
3. Identify the primary function. Keep one principal leaf. Represent secondary functions, location, assembly, system membership and provenance as data. A roof member remains in its functional class at a slope. A pipe-like part can be a structural brace, a service segment or a guide. Follow end conditions and services before naming it.
4. Compare the old-to-new occurrence set. Inspect missing items by stable ID, including items on a closed parent, a preview-only branch, a failed block transform, an accidental filter or an output lost during publication. Restore only a demonstrated gap in the authorized scope. Never manufacture a missing member from visual rhythm alone.

## Decide the disposition

| What the evidence supports | Action and count |
| --- | --- |
| Independent physical component | Preserve individual editability. Count once by stable element identity |
| Piece of one component | Join only where appropriate. Otherwise retain traceable pieces of one logical record. Count only its primary representation |
| Space, guide, reference plane, feature tool, clearance, axis or analysis representation | Keep only a real use, link to the owner and label the purpose. Exclude from physical count. Auxiliary construction is normally off. Keep a requested site display visible |
| Coincident versions, invalid cutters or residual fragments | Resolve separate functions, references and data first. Exclude confirmed redundant matter from a clean deliverable with an accounted disposition. Permanent deletion requires authorization |
| Function known, specification in doubt | Use the confirmed functional class. Preserve measured values and record the disputed facts, sources and scope |
| Insufficient identity | Reinspect related instances and sources. Protect the original outside the proposed classification, list affected IDs and the evidence gap. Do not declare a complete conversion or create an uncertainty bucket |

The normalized architectural deliverable uses independently selectable native objects. Repeated behavior belongs in family definitions and instance data. Read source blocks with full transforms, preserve their source and occurrence references, and resolve authorized output into individual native objects. Do not turn a whole class into a block or a single selectable group. For an existing document with protected blocks, retain them and report the outstanding scope if conversion is outside the request.

## Preserve geometry while reducing clutter

Prefer independently editable closed native solids for physical parts where the construction supports them. Preserve cavities, actual holes, end cuts, curvature and offsets. Retain suitable surfaces or meshes for terrain and intentional sheets. Recover an analytic arc or cylinder only from consistent radii, profiles, end conditions and axes. Protect designed polygons and slots. Represent joints at the requested detail without guessing internal parts, hidden dimensions or fabrication details from photos.

Reduce proven redundant fragments first. Where the native save route explicitly supports it and the task requires a smaller file, omit only regenerable display or render meshes. Retain actual mesh objects, user text, layer state, materials, pairing, editable geometry and associations. Report measured file size only after an actual save.

## Assign exactly four levels

Use `NN_System::Category::Type::Subtype`. First three levels are organizers only. Build parents in order and resolve their full paths when names repeat. Match the exact authorized leaf and confirm it after assignment. Store the unnumbered system token in `System` and the other three tokens as written. Never add a floor, origin, case ID, material, workflow stage, review status or size as another level.

Within one type use one consistent subtype distinction. A named general subtype is valid only where the dictionary defines its known purpose. Avoid repeated generic tokens. Do not use Unknown, Review, Unclassified, Other, a proxy or General to hide missing identification. A proxy entry can describe an actual documented source proxy only. If a new function is demonstrated, add a meaningful sibling at the appropriate level in the project dictionary, preserve previous mapping, define applicable fields and interfaces, and expose the same entry on the canvas. No new system is needed for a different building use.

## Map semantics only when applicable

Use the system links in the entry. Read the closest leaf, its actual parent record and the relevant [IFC product](ifc/products.md) when needed. The leaf is a local convention. The IFC class, applicable instance or type enumeration, containment, void/fill, aggregate, type and system relationships have distinct meanings. Preserve target schema and source GlobalId. Check enum applicability and existing type assignments, including deprecated source terms. Do not infer cross-software compliance from Rhino text. When a class remains uncertain, retain the functional building classification and omit unsupported mappings.

Give the [register](parametric-model-standard.md) the final path, source-to-output map, evidence, count status, retained details and outstanding records.
