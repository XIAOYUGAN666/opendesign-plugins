// Read-only. Supply sample GUIDs or unique prefixes of at least 8 hex digits in argv. Use for contrasting likely roles, not a contact proof.
var objects = profiles.Objects().ToDictionary(o=>o.Id);
if (argv.Length==0) throw new ArgumentException("Pass sample IDs from organize or recover in argv.");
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
// Compare opposed, detached round proposals only. A signed radial gap is not a general contact check.
var bands=new Dictionary<Guid,(Point3d A,Point3d B,bool Outside,double R,int Sides,double Fit,double Sag)[]>();
(Point3d A,Point3d B,bool Outside,double R,int Sides,double Fit,double Sag)[] Bands(RhinoObject o)
{
    if(!bands.TryGetValue(o.Id,out var measures))
    {
        var p=profiles.Round((Brep)o.Geometry);
        using var candidate=p.Shape;
        measures=p.Features.Select(f=>(f.Start,f.End,f.Outside,f.Radius,f.Sides,f.MaxVertexError,f.MaxChordSag)).ToArray();
        bands[o.Id]=measures;
    }
    return measures;
}
void Mates(RhinoObject o)
{
    var self=Bands(o);
    if(self.Length==0) return;
    var tol=doc.ModelAbsoluteTolerance;
    var region=o.Geometry.GetBoundingBox(true);
    region.Inflate(2*tol);
    var nearby=neighbors.Where(x=>x.Obj.Id!=o.Id && BoundingBox.Intersection(region,x.Box).IsValid).ToArray();
    foreach(var f in self)
    {
        var axis=f.B-f.A;
        var length=axis.Length;
        if(!axis.Unitize()) continue;
        string Kind(bool outer)=>outer?"stock":"bore";
        output.AppendLine($"trial {Kind(f.Outside)} D={2*f.R:G6} from={XYZ(f.A)} to={XYZ(f.B)} " +
            $"sides={f.Sides} vertexError={f.Fit:G4} sag={f.Sag:G5}");
        foreach(var peer in nearby)
        foreach(var other in Bands(peer.Obj))
        {
            if(f.Outside==other.Outside) continue;
            var a=other.A-f.A; var b=other.B-f.A;
            var miss=Math.Max(Vector3d.CrossProduct(a,axis).Length,Vector3d.CrossProduct(b,axis).Length);
            if(miss>tol) continue;
            double lo=Math.Max(0,Math.Min(a*axis,b*axis));
            double hi=Math.Min(length,Math.Max(a*axis,b*axis));
            if(hi-lo<=tol) continue;
            double gap=f.Outside ? other.R-f.R : f.R-other.R;
            output.AppendLine($"  mate {peer.Obj.Id.ToString("N").Substring(0,8)} {Kind(other.Outside)} D={2*other.R:G6} " +
                $"radialGap={gap:G6} axisMiss={miss:G4} overlap={hi-lo:G6}");
        }
    }
}
Guid Resolve(string arg)
{
    if(Guid.TryParse(arg,out var full)) return full;
    if(arg.Length<8) return Guid.Empty;
    var found=objects.Keys.Where(id=>id.ToString("N").StartsWith(arg,StringComparison.OrdinalIgnoreCase)).Take(2).ToList();
    return found.Count==1 ? found[0] : Guid.Empty;
}
output.AppendLine($"{doc.ModelUnitSystem} |axis.Z|. Cuts at 20/50/80% = envelope@(local center). Leads = nearest Brep surfaces at end samples.");
output.AppendLine("Trial fits only compare overlapping coaxial stock and bore proposals. Check other contacts separately.");
foreach(var arg in argv.Distinct())
{
    var id=Resolve(arg);
    if (id==Guid.Empty || !objects.TryGetValue(id,out var obj))
    {
        output.AppendLine($"not found {arg}"); continue;
    }
    output.AppendLine($"{id} {LayerOf(obj)} {obj.Geometry?.ObjectType} {obj.Attributes.Name}");
    if (!(obj.Geometry is Brep b) || !b.IsValid) continue;
    try
    {
        Mates(obj);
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
