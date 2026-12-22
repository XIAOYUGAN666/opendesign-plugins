# Parametric model standard

Join existing and new work at a common register. A directly usable building can enter here. Validate the real data and repair only the missing scope. A provenance label never selects a branch of the finished definition.

For organization alone, use the [classification workflow](classification-workflow.md). Keep an auditable row per source occurrence, its proposed and observed leaf, changed fields, evidence, unresolved reason and verified batch. Record any split or merge separately. Preserve ambiguous originals even when expected output counts differ from an earlier example.

## Persistent identity and storage

| Meaning | Durable representation | Rule |
| --- | --- | --- |
| Project and revision | Project identity, stable pair where applicable, building and definition revision, units, tolerance, origin, transforms, axes, north and level basis | Live document IDs locate the open targets. Rebind them after reopening |
| Logical record | `RecordID` and `RecordKind` in Rhino, `id` and `kind` in the project data | One unique record for each Element, Spatial or Reference. Resolve imported collisions using source model and occurrence identity before assigning new IDs |
| Physical identity | `ElementID` and `Name` for an element, plus `Disposition`, `CountAsElement` and `Evidence` | Prefer existing stable IDs. Use `ElementID_localized name` for an object name. Count distinct eligible physical IDs once. An explicit false excludes the representation. A reference can carry an old ID without becoming physical |
| Piece | Persistent `GeometryID` for a geometric output role of a record, plus the Rhino object GUID and source refs | One logical record may own several unique pieces. Keep one primary counted representation and associate the others by the record and their own geometry keys |
| Path | Full four-level leaf, `System`, `Category`, `Type`, `Subtype` | Store `Envelope` for the system in `02_Envelope::Window::ExteriorWindow::Fixed`. Keep floor, zone, material, assembly, family and phase in attributes |
| Actual inputs | Name, semantic key, typed value, units, range, evidence, source, scope, rule, control identity, port and editable status | Read live values. Keep overrides, formulas, baselines and generation inputs in the editable project |
| Relations and geometry | Host, parent, opening, attachment, service ports and downstream references. Axis or surface, profile, frame, stations, anchors and pieces where applicable | Record what moves, what stays fixed and when a relationship is invalidated |
| History | Source model, occurrence, GUIDs, imported layer and records, generation key, previous path, status and evidence | Preserve many-to-many lineage. For splits, merges and retirements record predecessor, successor and disposition. Never recycle retired identity |

In the saved file compare physical records with the actual object attributes. Use the localized functional label for the Name field. Include that label and the stable ID in the searchable Rhino object name. A raw source code plus GUID is not a usable description. Reconstruct the path from the four stored labels and the system number. Flag mismatched levels, empty labels, duplicate identities and mixed roles. Check that every excluded representation has an identified purpose and that every physical item retains a counted owner.

Keep material and grade, shape and section type, layer sequence and thickness, product variant, spatial containment and secondary references as independent facts with units and evidence. Preserve applicable `HostID`, `AssemblyID`, `ParentID`, `BraceID`, `ConnectedPlateID`, `StartPlateID`, `EndPlateID` and related project fields. Map actual references to durable record IDs. Keep unknown values absent, including unknown booleans. Do not infer grades from display materials. Retain project-specific user text.

## Bind once and resolve explicitly

On the profile 3.0 template, normalize a logical record to `id, path, kind, fields, links`. Existing objects may carry `guid`. Generated work can supply `form, xyz, dims, bind`, shared variables, parent links, parts or ports. Use the template's actual input shape when present. Translate equivalents in other definitions. Consolidate related pieces before feeding one logical ID to the solver. Never append a generated record under an existing ID to replace it. Use the definition's explicit rule binding. Do not use slashes or tildes inside record or part tokens where they are separators.

Keep four meanings separate. `RecordID` is the logical key. `ElementID` identifies the physical item. `GeometryID` identifies a piece. A live Rhino GUID, GH instance ID, output address and RFEM object reference each locate a different thing. Map the legacy exchange field `component_id` to the persistent physical identity for elements. In the Rhino `gh_apply_outputs` route its per-item `component_id` must instead contain the unique piece key. Persist the physical ID separately. Keep existing pair keys compatible.

Use a canonical directed physical path, local width and depth directions, frame transport, section stations and named end or intermediate junctions where relevant. Keep physical members continuous through intermediate connections. Give derived axes independent reference records with a real four-level leaf, owner and excluded physical count. Analytical segments belong to the analysis mapping.

## Make the records usable in both directions

For a paired building, maintain separate logical, physical and piece lookups. For example, resolve a selected window's `RecordID` to its wall's `HostID`, its current storey and family, the effective width input, and all persistent frame and glazing piece IDs. From any picked frame piece the inverse lookup must locate the same window and its controls. Do not require a separate database. Store the relation in the project and keep it usable after reopening.

Legacy registers may still have this physical-component header. Read the actual project format and preserve working records. Use that header only as a compatibility view and resolve its references from the register.

~~~csv
component_id,name,family,layer,material_ref,axis_ref,section_ref,frame_ref,parameter_ref,attachment_ref,geometry_piece_refs,source_evidence_ref
~~~

## Reproducibility

Persist inputs, provenance, rule and output identity inside the editable definition or explicitly authorized, resolvable project dependencies. The first source document should not have to remain open after reconstruction. A paired definition may intentionally depend on its named Rhino companion. Record dependencies and required versions. A preview is a separate state. Formal transfer requires a reproducible solution, matching published native pieces and the saved, reopened evidence for the requested revision.
