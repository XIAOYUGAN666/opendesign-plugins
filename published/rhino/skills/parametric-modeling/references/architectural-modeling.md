# Architectural Modeling

Survey or define the project grid, levels, context, spaces and openings. Cover applicable construction including site and foundations, primary and secondary structure, envelope and roofs, floors and walls, doors and glazing, stairs and circulation, finishes and fittings, connections, and visible service interfaces. Preserve the applicable layer, material, appearance and documentation intent. Record the intended use of non-structural geometry.

Choose the generating rule from the physical construction. Linear members use a local frame, a directed axis, sections and end features. Curved or variable members use a verified path, section stations and frame transport. Plates, skins, foundations and walls use editable boundaries, thicknesses, levels, openings and attachment references. Repeated details use family inputs with per-instance overrides. Unique details use measured profiles with adjustable locating and fabrication parameters.

Model dependencies as named attachment conditions. An attached item identifies its host, feature, station or face, local frame and offset. Keep a design parameter and its dependent outputs independently identifiable. Declare which interface is held when a dimension changes. Recompute joints, penetrations, pads, fasteners, trim, clearances and adjacent components when their declared references move. Review a design change that invalidates a constraint before publishing it.

For new work, derive components, axes and attachments from the project design inputs. Assign an independent ID at creation. For rebuilds, apply these same rules to measured inputs. The same generation and validation route serves both.

### Choose the controlling geometry

For a new building start from the authorized site or boundary, level and grid basis, spatial requirements and design intent. Separate controlling dimensions from derived values. Work from spaces and datums through primary hosts, boundaries and openings to dependent systems and details. For a partial request include only the requested items and necessary references. Keep explicitly provisional design choices distinct from measured construction.

A window can share a clear opening with its wall while retaining a separate frame offset. A service run is controlled by port positions, clearance and the route, including any sleeve. A floor edge may be governed by a neighboring facade and an expansion joint. For a roof, preserve the verified boundary, support lines and local station frames. Apply [classification](building-classification.md), the [register](parametric-model-standard.md), [bindings](parameter-binding.md) and [project rules](project-generators.md) to each group. Do not impose a specific building family.

### Generate a member with an attached part

Start a definition in the active project. Give the physical member a stable ID, for example B-014. Use the component register to locate its axis, section frame, editable parameters and dependent features. Build native Grasshopper components with gh_build_graph, or use gh_mutate_graph on the existing definition. Discover actual component types and ports. Connect the axis and section inputs to the geometry operation. Drive the dependent part from the member's named face or plane, its station and its local offset. Keep the member and the attached part independently identifiable.

If a particular family needs code, write it inside the editable project definition using the supported Grasshopper script component. The example below is a geometry fragment after validation. The local plane at A has X along width, Y along depth, and Z along the A-to-B member axis. Here the reference is the top face, so the section occupies Y in [-depth, 0]. Pad placement uses that same reference. The physical datum comes from the editable axis input. Map the analytical reference separately when applicable. The example assumes a non-degenerate straight member and valid positive dimensions.

    var member = new Box(frameAtA,
        new Interval(-width / 2, width / 2),
        new Interval(-depth, 0),
        new Interval(0, memberLength)).ToBrep();
    var bearingAtStation = frameAtA.PointAt(0, -depth, station);
    var memberPieceId = componentId + "/body";
    var padPieceId = padComponentId + "/body";

In this example changing depth keeps the top face fixed and moves the bottom bearing position. Confirm this hold and the pad's attachment direction in the actual project. Output the current geometry, stable piece IDs, physical component IDs, applicable continuous axes and junction evidence. Re-solve and read back the member, dependent pieces and held face.

Only for authorized publication using the [native output route](rhino-publication.md), have the admitted Rhino writer publish verified outputs via gh_apply_outputs with the current Rhino and Grasshopper identities and verified output bindings. Its component_id argument identifies one published piece. Here is one illustrative entry in outputs after verifying the current solution and the real instance and branch. Supply the bound rhino_target and current document IDs on the enclosing tool call.

    {"component_id": "B-014/body", "instance_id": "22222222-2222-4222-8222-222222222222",
     "output_index": 0, "branch": [0], "item_index": 0}

For requested file delivery, have the authorized owners use gh_save_document and save_rhino_document on their respective targets. Persist the project inputs and generation rules in the GH definition.

### Repeated solved outputs

Read the current geometry and piece-ID output ports on the same component. Check that the two trees have the same branch paths, ordered items and lengths. The example is one verified range from branch [0, 1]. Supply the current rhino_target, rhino_document_id and gh_document_id on the enclosing call. Use exactly one of outputs or output_range.

    {"instance_id": "22222222-2222-4222-8222-222222222222",
     "geometry_output_index": 0, "component_id_output_index": 1,
     "branch": [0, 1], "start_index": 0, "count": 6}

Apply each admitted range with gh_apply_outputs. Reconcile the created, updated and matched objects against the expected piece IDs. If an item fails or the solution changes, reread the binding and the applied objects before completing the affected range.
