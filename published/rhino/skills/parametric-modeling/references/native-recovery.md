# Recover editable Rhino geometry from an import

Use this when the requested result is a clean, editable building. Respect explicit geometry freezes, surveys or attribute-only scope. A .3dm extension, a closed polysurface or a four-level path alone says little about editability. Look for actual failure modes. If the input is already good, demonstrate that and leave good shapes alone.

## Work in a verified copy

Keep the requested original untouched. Confirm the active working document after Save As. Use `inspect_rhino_archive` on the approved source and final files. It reads disk, independent of open windows. Capture units, tolerance, object-ID set digest, object and layer counts, open and invalid objects, names, hidden objects, planar and cylindrical faces. Compare definition pieces separately. Inspect a sample and counterexample of each family in the active document. List the intended gains, protected features and checks before edits.

Use the admitted C# tool with `doc`, `output` and `profiles`. For thousands of objects, return grouped counts, ranges and a few exception IDs. Store only repeatable facts in the working model. Separate inspection, an isolated trial, controlled changes and fresh readback. Example survey for valid Breps on top-level layers:

~~~csharp
var all = profiles.Objects();
var rows = all.Where(o => o.Geometry is Brep b && b.IsValid)
    .Select(o => new { o.Id, L = doc.Layers[o.Attributes.LayerIndex].FullPath,
        M = profiles.Measure((Brep)o.Geometry) }).ToList();
foreach (var g in rows.GroupBy(r => new { r.L, r.M.IsSolid, r.M.FaceCount, r.M.InnerLoops }))
    output.AppendLine($"{g.Key} n={g.Count()} first={g.First().Id} " +
        $"span={g.Min(r=>r.M.Length):F2}..{g.Max(r=>r.M.Length):F2} " +
        $"vertical={g.Min(r=>r.M.ZRatio):F3}..{g.Max(r=>r.M.ZRatio):F3}");
output.AppendLine($"top={all.Length} validBreps={rows.Count}");
~~~

`Objects()` includes hidden and locked active objects. Respect locks. Enumerate worksession references, linked files, definitions and nested occurrences separately. `Measure` gives an approximate oriented box. Length ≥ Width ≥ Thickness. Axis, Start, End, Center, WidthAxis, ThicknessAxis and ZRatio describe that box. Check actual section cuts, host contacts, clearances and shape before assigning function. InnerLoops counts face loops. A through-bore often contributes two. Include extrusions, curves, meshes, invalid and open objects in the remaining inventory.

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
using var shape = proposal.Shape;
if (shape == null) output.AppendLine(proposal.Reason);
else output.AppendLine($"outer={proposal.OuterRounds} bores={proposal.Bores} " +
    $"faces={b.Faces.Count}->{shape.Faces.Count} " +
    $"chord={proposal.MaxDeviation:G4} volumeChange={proposal.VolumeDelta:G5}");
~~~

A fitted circle departs from the old chords even when the vertices fit tightly. Compare that departure with the imported chord sag, mating clearances and intended circular section. Check bore centers, radii, remaining wall, open space, bounding envelope and unaffected details. Reject interference, unintended rounding, material or subobject loss. A small number of polygons by itself proves no roundness. If the proposal is unavailable, try a locally fitted analytic section or another supported reconstruction based on the actual features. Keep an accurate original when ambiguity remains.

After a verified trial apply the supported rule to all matching IDs. For each confirmed ID recompute from the unchanged current object, call `doc.Objects.Replace(id, shape)`, check its Boolean result, dispose detached geometry, then find the object again. Check attributes and groups, solid validity, local section and protected neighbors. Preserve unrelated openings and face overrides. Split failures from successful work. Do not repeatedly replace the same shape or duplicate a whole family. Recheck a fresh group summary including outliers.

## Finish at the file

Read effective appearance before moving objects. For layer-based inheritance reuse existing indices such as `Layer.RenderMaterialIndex` and color. Split conflicting leaves by justified function or use an existing per-object index when necessary. Avoid cloning a material or assigning a new render material per piece. Compare effective names, material identities, display colors, overrides, parent visibility and group membership. Do not silently show a previously hidden assembly.

For large imports use `save_rhino_document` with `save_small=true` when omitting regenerable render meshes is appropriate. Inspect the saved .3dm again. Check the file digest, ID coverage, physical versus auxiliary counts, residual faceted candidates, actual analytic surfaces, open and invalid parts, effective visibility, names and functional separation. The disk summary bounds its layer list. Follow any omitted detail with native queries. For independent per-object file comparison enumerate `foreach (var o in archive.Objects)` on a verified read-only File3dm when authorized. Reopening the active document may just reuse memory. Report what actually improved and any remaining groups. File size alone earns no conclusion.

McNeel references for maintenance include [SketchUp import](https://docs.mcneel.com/rhino/8/help/en-us/fileio/sketchup_skp_import_export.htm), [MeshToNURB](https://docs.mcneel.com/rhino/8/help/en-us/commands/meshtonurb.htm) and [RhinoCommon](https://developer.rhino3d.com/api/rhinocommon/). The procedure is local.
