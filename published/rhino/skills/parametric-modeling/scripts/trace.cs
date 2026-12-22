// Read-only. Supply sample GUIDs in argv. Use for contrasting likely roles, not a contact proof.
var objects = profiles.Objects().ToDictionary(o=>o.Id);
if (argv.Length==0) throw new ArgumentException("Pass sample GUIDs from contrast or recover in argv.");
var neighbors = objects.Values.Where(o=>o.Geometry is Brep b && b.IsValid)
    .Select(o=>(Obj:o, Box:o.Geometry.GetBoundingBox(true))).Where(x=>x.Box.IsValid).ToArray();
string LayerOf(RhinoObject o) => doc.Layers[o.Attributes.LayerIndex].FullPath;
string XYZ(Point3d p) => $"{p.X:G7},{p.Y:G7},{p.Z:G7}";
string Leads(Point3d pt, Guid id)
{
    if (!pt.IsValid) return "-";
    // An enclosing box gives a lower bound. Compare actual surface points on nearby bodies.
    var candidates = neighbors.Where(x=>x.Obj.Id!=id)
        .Select(x=>(x.Obj,Lower:x.Box.ClosestPoint(pt).DistanceTo(pt))).OrderBy(x=>x.Lower);
    var hits = new List<(RhinoObject Obj, double Gap)>();
    foreach(var x in candidates)
    {
        if (hits.Count>=4 && x.Lower>hits.Last().Gap) break;
        var on = ((Brep)x.Obj.Geometry).ClosestPoint(pt);
        if (!on.IsValid) continue;
        hits.Add((x.Obj,on.DistanceTo(pt)));
        hits = hits.OrderBy(h=>h.Gap).ThenBy(h=>h.Obj.Id).Take(4).ToList();
    }
    return string.Join(" ",hits.Select(h=>$"{LayerOf(h.Obj)}#{h.Obj.Id.ToString("N").Substring(0,8)}@{h.Gap:G4}"));
}
string Cut(Brep b, Plane section)
{
    var box = BoundingBox.Unset;
    bool hit=Rhino.Geometry.Intersect.Intersection.BrepPlane(b,section,doc.ModelAbsoluteTolerance,out var loops,out var points);
    try
    {
        if (!hit || loops==null || loops.Length==0) return "-";
        foreach(var c in loops) box.Union(c.GetBoundingBox(section));
        return box.IsValid ? $"{box.Diagonal.X:G5}x{box.Diagonal.Y:G5}@({box.Center.X:G4},{box.Center.Y:G4})" : "-";
    }
    finally
    {
        if (loops!=null) foreach(var c in loops) c.Dispose();
    }
}
output.AppendLine($"{doc.ModelUnitSystem} |axis.Z|. Cuts at 20/50/80% = envelope@(local center). Leads = nearest Brep surfaces at end samples.");
foreach(var arg in argv.Distinct())
{
    if (!Guid.TryParse(arg,out var id) || !objects.TryGetValue(id,out var obj))
    {
        output.AppendLine($"not found {arg}"); continue;
    }
    output.AppendLine($"{id} {LayerOf(obj)} {obj.Geometry?.ObjectType} {obj.Attributes.Name}");
    if (!(obj.Geometry is Brep b) || !b.IsValid) continue;
    try
    {
        var m=profiles.Measure(b);
        var cuts=new[]{0.2,0.5,0.8}.Select(t=>Cut(b,new Plane(m.Start+m.Axis*(t*m.Length),m.WidthAxis,m.ThicknessAxis)));
        output.AppendLine($"span={m.Length:G6} axialZ={m.ZRatio:G6} passages={m.Tunnels} cuts={string.Join(" ",cuts)}");
        foreach(var end in new []{m.Start,m.End})
        {
            var probe=b.ClosestPoint(end);
            output.AppendLine($"at={XYZ(probe)} support leads {Leads(probe,id)}");
        }
    }
    catch(Exception e) { output.AppendLine($"inspect {id} {e.GetType().Name}"); }
}
