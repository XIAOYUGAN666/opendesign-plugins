# Rebuild an Existing Model

Use [classification](building-classification.md) for decisions and the [workflow](classification-workflow.md) for inventory, trial edits, readback and resumption. Finish the supported Rhino organization before depending on a complete GH generator. Reuse verified identities from a standard model. Reconstruct design rules only where the request needs them.

1. Bind the authorized source and record unit system, origin, tolerance, layers and object attributes. Inspect nested instances, independent solids, surfaces, curves and annotations. Resolve instance transforms and record source object identities. Use the current original and authorized project details as evidence.
2. Map architectural intent to physical components. Classify by function, section, shape, position, connections and construction details. One source object may contain several physical components, and several source objects may represent one physical component. Record the evidence for each grouping and each separation.
3. Extract axes from center points of verified local sections, with sufficient stations to establish curvature, tangency and taper. Compare end faces and connections against the original. Use a local reference frame from measured construction orientation. Fit variable or curved members with type-aware geometry and quantify fit. Keep the tolerance in project units and compare the reconstructed section and center path at independently measured stations. Treat a bounding box as a search aid.
4. Identify sheets, openings, hardware, cladding, finishes and other visible construction. Recover their profiles, thicknesses, feature placement, host references and attachment conditions. Rebuild their generating inputs and relationships. A measured profile or unique fabrication feature may become an input with an explicit editable range.
5. Check for accidental gaps, duplicates, misleading projections, misclassified sections and assembly mistakes. Record measured original, adopted reconstruction, evidence, and impact. Preserve the intended architecture and source layer history, then assign functional leaves on the target. Ask about competing interpretations that materially change the design or structural behavior.
6. Use the shared component register and canvas structure. Write a self-contained definition with its geometry-generating data, so closing the source document preserves the result. Verify this by reopening and solving. Record any authorized external project inputs needed for reproducibility.

### Measure a candidate section

Bind the Rhino target obtained from get_context. List candidates with get_objects and read relevant identity and layer attributes. Prefer section_profile for a true cut through the chosen object. These are example operation arguments. Supply the current rhino_target and actual model units.

    {
      "id": "11111111-1111-4111-8111-111111111111",
      "plane": {"origin": [1800, 0, 3100], "normal": [1, 0, 0]}
    }

Inspect all returned loops. A closed loop provides area and centroid. An open loop, several loops or a cavity requires interpretation before assigning a profile. Recheck at other stations as needed. Use observed construction and connection evidence to infer physical members.

For section curves or oriented width and depth an authorized writer can use RhinoCommon on the verified working copy. The calculation below only measures geometry. The scripting tool can modify the document. Here worldBrep already includes its instance transform and localPlane carries the intended width and depth axes. The code handles one successful section with a single closed planar loop. Report other results for project-specific handling.

    bool cut = Rhino.Geometry.Intersect.Intersection.BrepPlane(
        worldBrep, localPlane, tolerance, out Curve[] curves, out _);
    if (!cut || curves == null || curves.Length == 0)
        throw new InvalidOperationException("No usable section was measured.");
    var loops = Curve.JoinCurves(curves, tolerance);
    if (loops.Length != 1 || !loops[0].IsClosed)
        throw new InvalidOperationException("Inspect open, nested, or separate loops.");
    using var area = AreaMassProperties.Compute(loops[0], tolerance);
    if (area == null)
        throw new InvalidOperationException("Section area could not be measured.");
    var bounds = loops[0].GetBoundingBox(localPlane);
    if (!bounds.IsValid)
        throw new InvalidOperationException("Section bounds could not be measured.");
    output.AppendLine($"centroid={area.Centroid}; width={bounds.Max.X-bounds.Min.X}; depth={bounds.Max.Y-bounds.Min.Y}");

Return the original IDs, cut plane, units, measured values, and any skipped objects. Keep this computation read-only. The project supplies its instance handling, stations, and geometry classifications.

### Decide whether to reuse or reconstruct

Compare the opened or supplied definition with the current Rhino building by known source identities, input state, representative geometry and realized output IDs. Reuse it if reopening and solving reproduce the needed scope. Fill the affected gaps when only part of the definition meets the standard. For a .3dm-only building, prepare the working target and generate the verified definition before building handoff. Preserve the source evidence and record any intended omissions with a reason. In a check-only task, return measured readiness and gaps without creating a replacement.

### Choose the Rhino publication target

Honor an explicit in-place instruction. Reconfirm the selected file and preserve previous evidence before changing it. For a reconstruction without a specified destination, prefer a new, explicitly bound working document containing the intended published pieces and any planned context or reference objects. Use an available admitted creation route or have the user select an appropriate Rhino working document. Save As keeps source geometry in the working file. If that route is used, inventory the copied objects and classify them as reuse, intended retained context, or replacement. For an unambiguous reused piece, bind its stable publication ID on the authorized working document before publishing. Approve any required retirement or replacement in the working scope and protect all retained context. Use one [publication route](rhino-publication.md) and verify existing identity before updating. Account separately for copied objects without a publication ID and for retired outputs. Verify counts, identities and absence of overlapping duplicates before treating the working Rhino document as ready.
