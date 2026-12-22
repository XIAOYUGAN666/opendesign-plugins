# Recover editable Rhino geometry from an import

For an editable building, inspect actual shapes. Keep good solids and respect any geometry freeze. Work in a verified copy. Preserve the source and compare both files with `inspect_rhino_archive`. Capture units, tolerance, ID digest, object and layer counts, appearance, visibility, names, analytic faces, open and invalid objects.

Run [survey.cs](../scripts/survey.cs) via the C# tool. Continue with `argv=["40"]` for the next page of layers until none remain. Compare before and after. `profiles.Objects()` includes hidden and locked top-level objects. Handle references, nested occurrences and definition geometry separately. `profiles.Measure(brep)` gives approximate oriented spans, axes, ends, center, openings and faces. Test actual sections and neighbors.

## Select by evidence

| Observation | Recovery and countercheck |
| --- | --- |
| Coplanar seams or triangles over a constant section | On a duplicate try merging coplanar faces with model distance and angle tolerances, or recover the boundary and extrude along the measured path. Compare openings, reliefs, section changes and ends. Preserve genuine joints. |
| Many planar strips around stock, pins, pipes or holes | Test the detached round proposal below on every plausible family. Check coaxial engagement and repeated function. Retain designed flats, toothed features, tapers and irregular profiles. |
| Open shell with planar naked loops | Locate naked edges. Compare a complete sibling or end section and inspect the junction. Test `CapPlanarHoles` on a duplicate only for demonstrated missing faces. Preserve hollow bores, thin skins, slots, clearances and intentional openings. Verify normals and volume before replacement. |
| Curved, kinked or variable-depth body | Compare cross-sections at both ends, intermediate stations and discontinuities. Recover a native arc, path sweep or loft when measured sections, tangency and cuts match. Keep an intended polygonal path or accurate existing body. Do not flatten a curve into its chord. |
| Triangulated solids, mixed islands, duplicate pieces | Separate disconnected parts and classify by adjacency and host. Check compatible boundaries before joining. Reconstruct from measured datums where reliable. A per-face mesh conversion preserves fragmentation. Retain an appropriate site or freeform mesh. |
| Apparent duplicate, slot solid or orphan curve | Compare topology, transformed geometry and role at the joint. A small closed cutting volume embedded at a repeated plate location may be a feature guide. A set of axes between fittings may encode missing physical ties. Preserve and link useful evidence. Retire only proven residue within scope with source lineage. |

### Faceted round features

`profiles.Round(b)` returns an unattached proposal for a valid solid whose complete regular polygon loops are joined by matching planar side strips. Supports outside walls, concentric hollow sections and multiple through-bores with unaffected boundaries. It checks the closed solid, number of faces, position and expected volume change. It cannot establish design intent. It deliberately leaves partial rims, irregular bands and very coarse polygons for further investigation.

~~~csharp
// b is the measured Brep of a candidate, for example in a local loop.
var proposal = profiles.Round(b);
using (var shape = proposal.Shape) {
    if (shape == null) output.AppendLine(proposal.Reason);
    else output.AppendLine($"outer={proposal.OuterRounds} bores={proposal.Bores} " +
        $"faces={b.Faces.Count}->{shape.Faces.Count} " +
        $"bound={proposal.MaxDeviation:G4} volumeChange={proposal.VolumeDelta:G5}");
}
~~~

Read `proposal.Features`. Each rim pair has an Outside flag, Start, End, Radius and Sides. The preview reports original vertices' residual (`vertexError`), sampled chord midpoint departure (`sag`), their larger value plus modeling tolerance (`bound`), and absolute relative volume change (`maxVolumeRatio`). These characterize a local change. They do not certify a global deviation limit. A circle through every vertex still departs from its chords. Compare sections, spacing, fit, wall and any explicit geometric limits by family.

Use [trace.cs](../scripts/trace.cs) on representative IDs before applying. It compares paired stock and bore proposals with overlapping axes. Check axis miss, overlap and signed radial gap (bore radius minus stock radius). A gap estimate cannot establish a specified clearance. No match can mean a missing peer, an already analytic shape or different topology. Check actual mates and unchanged details independently. A `bores-only` trial on a rectangular plate preserves the perimeter. An intentional polygonal outer profile does not settle the shape of its holes. Reject interference, lost material assignments and unintended changes to tool flats, threads or slots.

### Run a reversible trial in the working copy

1. Run [recover.cs](../scripts/recover.cs) without arguments for detached solids. Read all pages (`["preview","32"]` for the second). Compare the largest departure, representative sections and a near miss. Inspect held and error counts.
2. In the working model, pass `["apply","currentKey",...]` for supported families. The program checks selected keys before writing. A key detects member and geometry changes. Reinspect after changes to host, clearance or ownership. Split mixed families with `Eligible` or `Family` in a project program.
3. Remeasure affected IDs, protected details and unaffected neighbors independently. Extend proven repairs to all justified groups. If interrupted, inspect before resuming. An obsolete key, a preview or a successful file save proves no repair.

The program excludes locks, history dependencies, geometry user data and per-face overrides. Check other dependencies separately. Use a suitable separate procedure for protected details, worksession references, definition contents or blocks. See [native plane cuts](https://developer.rhino3d.com/api/rhinocommon/rhino.geometry.intersect.intersection/brepplane) and [object replacement](https://developer.rhino3d.com/api/rhinocommon/rhino.docobjects.tables.objecttable/replace).

### Adapt the operation to a custom selection

For custom selection let `before` map approved IDs to geometry CRC values. Confirm owner, attributes, groups and dependencies first. Adapt this example to the proven feature.

~~~csharp
foreach (var id in before.Keys) {
    var obj = doc.Objects.FindId(id);
    if (obj == null || obj.IsLocked || !(obj.Geometry is Brep b) || b.DataCRC(0) != before[id]) {
        output.AppendLine($"recheck {id}");
        continue;
    }
    var proposal = profiles.Round(b);
    using var shape = proposal.Shape;
    if (shape == null || !doc.Objects.Replace(id, shape)) {
        output.AppendLine($"held {id} {proposal.Reason}");
        continue;
    }
    var saved = doc.Objects.FindId(id);
    if (saved == null || !(saved.Geometry is Brep r) || !r.IsValid || !r.IsSolid)
        throw new InvalidOperationException($"Inspect the partial edit at {id}");
}
~~~

On remaining candidates, inspect skew cuts, split rims and triangulated caps. Try merging suitable faces on a duplicate, fitting a section or constructing features directly. Preserve deliberate exceptions and explain measured limits.

## Finish at the file

Read effective appearance before moving objects. For layer-based inheritance reuse existing indices such as `Layer.RenderMaterialIndex` and color. Split conflicting leaves by justified function or use an existing per-object index when necessary. Avoid cloning a material or assigning a new render material per piece. Compare effective names, material identities, display colors, overrides, parent visibility and group membership. Do not silently show a previously hidden assembly.

For large imports use `save_rhino_document` with `save_small=true` when omitting regenerable render meshes is appropriate. Inspect the saved .3dm again. Check the file digest, ID coverage, physical versus auxiliary counts, residual faceted candidates, actual analytic surfaces, open and invalid parts, effective visibility, names and functional separation. The disk summary bounds its layer list. Follow any omitted detail with native queries. For per-object comparison use [archive inputs](classification-workflow.md#reconcile). Reopening the active document can reuse memory. Report what actually improved and any remaining groups. File size alone earns no conclusion.

McNeel references for maintenance include [SketchUp import](https://docs.mcneel.com/rhino/8/help/en-us/fileio/sketchup_skp_import_export.htm), [MeshToNURB](https://docs.mcneel.com/rhino/8/help/en-us/commands/meshtonurb.htm) and [RhinoCommon](https://developer.rhino3d.com/api/rhinocommon/). The procedure is local.
