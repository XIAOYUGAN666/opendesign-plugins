# Recover editable Rhino geometry from an import

Use this when the requested result is a clean, editable building. Respect explicit geometry freezes, surveys or attribute-only scope. A .3dm extension, a closed polysurface or a four-level path alone says little about editability. Look for actual failure modes. If the input is already good, demonstrate that and leave good shapes alone.

## Work in a verified copy

Keep the requested original untouched. Confirm the active working document after Save As. Use `inspect_rhino_archive` on the approved source and final files. It reads disk, independent of open windows. Capture units, tolerance, object-ID set digest, object and layer counts, open and invalid objects, names, hidden objects, planar and cylindrical faces. Compare definition pieces separately. Inspect a sample and counterexample of each family in the active document. List the intended gains, protected features and checks before edits.

### Read a first inventory

With a verified `rhino_target`, execute [survey.cs](../scripts/survey.cs) via the current skill's absolute `@/skills/…/scripts/survey.cs` path. This is a diagnostic. The number of candidates says nothing about how many replacements are justified. Compare layer samples, open parts, geometry counts and potential gains before and after. Use the project language and units. For the next 40 layers pass `argv=["40"]`. Continue until the remaining count is zero. If discovery fails, read the script and use the same API inline or in a project file.

Use `profiles.Objects()` for top-level inventory and `profiles.Measure(brep)` on a valid body to investigate unlike pieces or compare repeat sections. The inventory includes hidden and locked active objects. Respect locks. Enumerate worksession references, linked files, definitions and nested occurrences separately. The measure gives an approximate oriented box. Length ≥ Width ≥ Thickness. Axis, Start, End, Center, WidthAxis, ThicknessAxis and ZRatio describe that box. Check actual section cuts, host contacts, clearances and shape before assigning function. InnerLoops counts inner face loops. A through-bore often contributes two. Tunnels estimates independent passages on a connected closed shell from its Euler characteristic and can be null. A pierced plate and a tube may give the same count. Verify actual hole axes, bores and mates before assigning a type. Include extrusions, curves, meshes, invalid and open objects in the remaining inventory.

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

Distinguish radial fit at original vertices from departure between them. Even an exact fit departs from the chords. Compare measured departure with the expected sag of the actual angular steps, mating clearances and intended section. Use separate evidence per family. A single distance cutoff across all sizes can reject well-supported large circles or erase detailed small profiles. Respect any explicit deviation limit. Check bore centers, radii, remaining wall, open space, bounding envelope and unaffected details. Reject interference, unintended rounding, material or subobject loss. A small number of polygons by itself proves no roundness. If the proposal is unavailable, try a locally fitted analytic section or another supported reconstruction based on the actual features. Keep an accurate original when ambiguity remains.

### Run a reversible trial in the working copy

Use the [recovery program](../scripts/recover.cs) with the C# tool. Do this while the working file is still easy to restore. There is no requirement to wait for a new user decision when the requested scope covers recovery and the evidence supports the change.

1. With no arguments the program only builds detached proposals. Use `argv=["preview","32"]` for the next page. Check eligible, protected and error counts. Keys identify sets of current members by source path and outer or bore features. Inspect the reported high-departure example, other extremes and mating surfaces. A group key carries no judgment on intent.
2. For a supported group pass `argv=["apply","<key from the current preview>"]`. Multiple keys are separate strings. Start with one confirmed family. To separate mixed uses, adapt `Eligible` or `Family` in a working program and preview again. For exact individual selection see the loop below. The program checks every requested key before writing. Keys detect changes in membership and geometry in that document. Remeasure if the host, clearance, attributes or project constraints change.
3. Replace keeps the original object identity. Verify the actual resulting sections, analytic faces, bores and relevant attributes independently. Extend a proven method to remaining families. An interrupted operation can leave partial changes. Inspect the current file, then rerun preview. A stale key or zero replacements is not a completed repair.

The program excludes locks, history dependencies, geometry user data and per-face overrides. Check other dependencies separately. Use a suitable separate procedure for protected details, worksession references, definition contents or blocks. See [native plane cuts](https://developer.rhino3d.com/api/rhinocommon/rhino.geometry.intersect.intersection/brepplane) and [object replacement](https://developer.rhino3d.com/api/rhinocommon/rhino.docobjects.tables.objecttable/replace).

### Adapt the operation to a custom selection

Use the measured envelope, neighbors and actual losses to decide. A request to preserve the input file leaves the independent working file available for evidence-backed changes. A user's geometry freeze applies to the working file too. Compare detached proposals for a typical member and a near miss. For ambiguous flats or cells, test a section or sibling before retaining them.

For a confirmed family, use a project script. This fragment assumes a verified set of current, editable IDs, with `before` holding their approved geometry CRC values. Confirm the live working document, each owner's identity, attributes, groups and subobject dependencies first. Adapt the shape operation to the feature you proved.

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

Run in recoverable groups. Read back affected IDs independently, compare actual surfaces, bores, protected edges and fits. If interrupted, reconcile before resuming. Keep each exception local. When simple recovery misses a family, test whether coplanar splits, triangulated end caps, skew cuts or another topology hide the feature. Try cleaning a duplicate before fitting or derive the shape from sections. Document the measured reason for remaining polygonal or open parts.

## Finish at the file

Read effective appearance before moving objects. For layer-based inheritance reuse existing indices such as `Layer.RenderMaterialIndex` and color. Split conflicting leaves by justified function or use an existing per-object index when necessary. Avoid cloning a material or assigning a new render material per piece. Compare effective names, material identities, display colors, overrides, parent visibility and group membership. Do not silently show a previously hidden assembly.

For large imports use `save_rhino_document` with `save_small=true` when omitting regenerable render meshes is appropriate. Inspect the saved .3dm again. Check the file digest, ID coverage, physical versus auxiliary counts, residual faceted candidates, actual analytic surfaces, open and invalid parts, effective visibility, names and functional separation. The disk summary bounds its layer list. Follow any omitted detail with native queries. For independent per-object file comparison enumerate `foreach (var o in archive.Objects)` on a verified read-only File3dm when authorized. Reopening the active document may just reuse memory. Report what actually improved and any remaining groups. File size alone earns no conclusion.

McNeel references for maintenance include [SketchUp import](https://docs.mcneel.com/rhino/8/help/en-us/fileio/sketchup_skp_import_export.htm), [MeshToNURB](https://docs.mcneel.com/rhino/8/help/en-us/commands/meshtonurb.htm) and [RhinoCommon](https://developer.rhino3d.com/api/rhinocommon/). The procedure is local.
