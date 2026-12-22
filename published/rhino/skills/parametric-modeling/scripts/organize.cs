// Read-only by default. Inspect groups before assigning a function. No file operations.
// map [offset pageSize layerFilter] or detail [offset pageSize layerFilter].
// preview/apply: each additional string is selectors=path|label|basis[|RecordKind].
// Select by current group keys or @GUID. Only direct, independent occurrences.
var mode = argv.FirstOrDefault() ?? "map";
bool plan = mode=="preview" || mode=="apply";
bool compact = mode=="map";
if (!plan && !compact && mode!="detail") throw new ArgumentException("Use map, detail, preview or apply.");
var args = plan ? Array.Empty<string>() : argv.Skip(1).ToArray();
int offset = args.Length > 0 ? int.Parse(args[0]) : 0;
int page = args.Length > 1 ? int.Parse(args[1]) : (compact ? 96 : 24);
string focus = args.Length > 2 ? args[2] : "";
if (offset < 0 || page < 1 || args.Length > 3) throw new ArgumentException("Use offset, page size, layer filter.");
var objects = profiles.Objects().ToDictionary(o => o.Id);
var tol = doc.ModelAbsoluteTolerance;
var angle = doc.ModelAngleToleranceRadians;
var paths = doc.Layers.Where(l=>!l.IsDeleted).ToDictionary(l=>l.FullPath,StringComparer.OrdinalIgnoreCase);
bool Protected(RhinoObject o) => o.IsLocked || o.IsReference || o.Attributes.IsInstanceDefinitionObject ||
    o is InstanceObject || o.Geometry==null || !o.Geometry.IsValid || doc.Layers[o.Attributes.LayerIndex].IsLocked ||
    doc.Layers[o.Attributes.LayerIndex].IsReference;
bool Registered(RhinoObject o) => !string.IsNullOrWhiteSpace(o.Attributes.GetUserString("RecordID"));
string PathOf(RhinoObject o) => doc.Layers[o.Attributes.LayerIndex].FullPath;
string Id(Guid id) => id.ToString("N").Substring(0,8);

string Inclination(Vector3d v) => v.IsParallelTo(Vector3d.ZAxis, angle) != 0 ? "vertical"
    : v.IsPerpendicularTo(Vector3d.ZAxis, angle) ? "horizontal" : "oblique";
// Relative proportions split the sample, never assign function. Dimensions are approximate.
string Spans(double length, double width, double depth) =>
    width <= tol ? "thin" : depth <= tol ? "sheet"
    : length / width >= width / depth ? "length-led" : "width-led";
string Crossings(Brep body,Vector3d axis)
{
    var evidence = new HashSet<string>();
    foreach (var face in body.Faces)
    {
        if (!face.Loops.Any(l=>l.LoopType == BrepLoopType.Inner) || !face.TryGetPlane(out var p,tol)) continue;
        evidence.Add(p.Normal.IsParallelTo(axis,angle)!=0 ? "long" :
            p.Normal.IsPerpendicularTo(axis,angle) ? "cross" : "skew");
    }
    return evidence.Count==0 ? "" : " rims=" + string.Join("+", evidence.OrderBy(x=>x));
}
// Compare three interior stations. Drift is an observation, not an assertion of curvature.
string Stations(Brep body,Point3d start,Vector3d width,Vector3d depth,Vector3d span)
{
    var centers = new List<Point3d>();
    var sizes = new List<Vector3d>();
    foreach (var t in new[]{.2,.5,.8})
    {
        var frame = new Plane(start+t*span,width,depth);
        var box=BoundingBox.Unset;
        Rhino.Geometry.Intersect.Intersection.BrepPlane(body,frame,tol,out var parts,out _);
        if (parts==null) return "broken";
        try { foreach(var c in parts) box.Union(c.GetBoundingBox(frame)); }
        finally { foreach(var c in parts) c.Dispose(); }
        if(!box.IsValid) return "broken";
        centers.Add(box.Center);
        sizes.Add(box.Diagonal);
    }
    var drift = centers[1].DistanceTo((centers[0]+centers[2])*.5);
    var variable = sizes.Any(s=>(s-sizes[1]).Length > 2*tol);
    return (drift>2*tol ? "drift" : "aligned") + (variable ? "+var" : "");
}
var rows = new List<(string Layer, Guid Id, string Clue, double L, double W, double T,
    Point3d A, Point3d B, BoundingBox Box)>();
foreach (var obj in objects.Values)
{
    var path = PathOf(obj);
    try
    {
        var g = obj.Geometry;
        if (g == null || !g.IsValid) throw new ArgumentException();
        var box = g.GetBoundingBox(true);
        if (!box.IsValid) throw new ArgumentException();
        var state = Protected(obj) ? " protected" : Registered(obj) ? " registered" : "";
        if (g is Brep shape)
        {
            var m = profiles.Measure(shape);
            var use = Spans(m.Length,m.Width,m.Thickness);
            var clue = use + " along=" + Inclination(m.Axis) + " normal=" + Inclination(m.ThicknessAxis)
                + " passages=" + (m.Tunnels?.ToString() ?? "?")
                + (m.CylinderFaces > 0 ? " cylinder" : m.PlanarFaces < m.FaceCount ? " curved" : "")
                + (m.InnerLoops > 0 ? Crossings(shape,m.Axis) : "")
                + (m.IsSolid ? "" : " open")
                + (Math.Abs(m.Width-m.Thickness)<=tol ? " equal" : "");
            if (use=="length-led" && m.IsSolid && m.Tunnels==0 && m.CylinderFaces==0)
                clue += " " + Stations(shape,m.Start,m.WidthAxis,m.ThicknessAxis,m.End-m.Start);
            rows.Add((path,obj.Id,clue+state,m.Length,m.Width,m.Thickness,m.Start,m.End,box));
        }
        else
        {
            var curve = g as Curve;
            string kind = curve==null ? g.ObjectType.ToString() : curve.IsClosed ? "closed-curve" :
                curve.IsLinear(tol) ? "line" : "open-curve";
            rows.Add((path,obj.Id,kind+state,box.Diagonal.Length,0,0,
                curve?.PointAtStart ?? box.Center,curve?.PointAtEnd ?? box.Center,box));
        }
    }
    catch (Exception ex)
    {
        rows.Add((path,obj.Id,"error=" + ex.GetType().Name,0,0,0,
            Point3d.Unset,Point3d.Unset,BoundingBox.Unset));
    }
}
// Closest other bounding boxes to span ends are leads only. Confirm contact on actual geometry.
string Nearest(Point3d point, Guid id)
{
    if (!point.IsValid) return "-";
    var candidate = rows.Where(x => x.Id != id && x.Box.IsValid)
        .Select(x => (x.Id, D: point.DistanceTo(x.Box.ClosestPoint(point))))
        .OrderBy(x => x.D).ThenBy(x => x.Id).FirstOrDefault();
    return candidate.Id == Guid.Empty ? "-" : $"{candidate.Id.ToString("N").Substring(0,8)}@{candidate.D:G3}";
}
string RangeOf(IEnumerable<double> values)
{
    var a = values.Min(); var b = values.Max();
    return b-a <= tol ? $"{a:G5}" : $"{a:G5}..{b:G5}";
}
var layers = rows.GroupBy(x => x.Layer)
    .Select(g => new {Path=g.Key, Groups=g.GroupBy(x => x.Clue).ToList()})
    .OrderByDescending(x => x.Groups.Count).ThenBy(x => x.Path, StringComparer.Ordinal).ToList();
// Interleave sources. First cover the largest family on each, then the rarest and the rest.
// A busy source cannot crowd a simpler one out of every early page.
var selected = layers.Where(x => x.Path.IndexOf(focus,StringComparison.OrdinalIgnoreCase) >= 0).ToList();
var families = selected.SelectMany(layer => {
        var ordered = layer.Groups.OrderBy(g => g.Count()).ThenBy(g => g.Key, StringComparer.Ordinal).ToList();
        return new[]{ordered.Last()}.Concat(ordered.Take(ordered.Count-1))
            .Select((group,index)=>(group,index));
    }).OrderBy(x=>x.index).Select(x=>x.group).ToList();
// Keys bind the observed membership to one live document. They are change detectors, not identities.
string KeyFor(IEnumerable<Guid> ids)
{
    uint seed=RhinoMath.CRC32(doc.RuntimeSerialNumber,tol);
    seed=RhinoMath.CRC32(seed,angle);
    foreach(var id in ids.OrderBy(x=>x))
    {
        seed=RhinoMath.CRC32(seed,id.ToByteArray());
        seed=RhinoMath.CRC32(seed,BitConverter.GetBytes(objects[id].RuntimeSerialNumber));
        var a=objects[id].Attributes;
        seed=RhinoMath.CRC32(seed,Encoding.UTF8.GetBytes(PathOf(objects[id])));
        seed=RhinoMath.CRC32(seed,Encoding.UTF8.GetBytes(a.Name??""));
        foreach(var g in a.GetGroupList()??Array.Empty<int>()) seed=RhinoMath.CRC32(seed,BitConverter.GetBytes(g));
        // User strings can carry role and ownership corrections without a new object serial.
        var notes=a.GetUserStrings();
        if(notes!=null)
            foreach(var k in notes.AllKeys.OrderBy(x=>x,StringComparer.Ordinal))
                seed=RhinoMath.CRC32(seed,Encoding.UTF8.GetBytes(k+"\0"+notes[k]+"\0"));
    }
    return seed.ToString("X8");
}
var keys=families.Select(group=>KeyFor(group.Select(x=>x.Id))).ToArray();
if (!plan)
{
    output.AppendLine($"objects={rows.Count} registered={objects.Values.Count(Registered)} protected={objects.Values.Count(Protected)} " +
        $"errors={rows.Count(x=>!x.Box.IsValid)} units={doc.ModelUnitSystem} layers={layers.Count} " +
        $"contrastLayers={layers.Count(x=>x.Groups.Count>1)} groupsInFocus={families.Count} " +
        $"offset={offset} remaining={Math.Max(0,families.Count-offset-page)}");
    output.AppendLine("Group clues only. Size=L/W/T or non-Brep box diagonal. Z=world range. dz=abs(axis.Z). " +
        "Rims refer to long axis. Confirm roles with trace. Detail includes nearest id prefix @ box gap.");
    var visible = families.Skip(offset).Take(page).ToArray();
    foreach (var layer in selected.Where(l=>visible.Any(g=>l.Path==g.First().Layer)))
    {
        var l=paths[layer.Path];
        output.AppendLine($"L{l.Index} {layer.Path} objects={layer.Groups.Sum(g=>g.Count())} groups={layer.Groups.Count} " +
            $"visible={l.IsVisible} sampleMaterial={profiles.Appearance(objects[layer.Groups[0].First().Id]).MaterialName}");
    }
    var i=offset;
    foreach (var group in visible)
    {
        var order=group.OrderBy(x=>x.L).ThenBy(x=>x.Id).ToList();
        var r=order[0];
        var dims=RangeOf(group.Select(x=>x.L));
        if (r.W>0) dims+="/"+RangeOf(group.Select(x=>x.W))+"/"+RangeOf(group.Select(x=>x.T));
        var spans=group.Where(x=>x.A.IsValid && x.A.DistanceTo(x.B)>tol).ToArray();
        var axis=spans.Length==0 ? "-" : RangeOf(spans.Select(x=>Math.Abs(x.A.Z-x.B.Z)/x.A.DistanceTo(x.B)));
        var z=r.Box.IsValid ? RangeOf(group.SelectMany(x=>new[]{x.Box.Min.Z,x.Box.Max.Z})) : "-";
        string lead=$"key={keys[i++]} n={group.Count()} L{paths[r.Layer].Index}";
        string clue=r.Clue;
        if (compact) clue=clue.Replace("length-led","long").Replace("width-led","broad")
            .Replace("along=","").Replace("normal=","n:").Replace("passages=","p:")
            .Replace("horizontal","H").Replace("vertical","V").Replace("oblique","O");
        string sample=compact ? Id(r.Id) : r.Id.ToString();
        output.Append($"{lead} {clue} size={dims} dz={axis} Z={z} example={sample}");
        if(order.Count>1) output.Append($" longest={Id(order.Last().Id)}");
        if(!compact)
        {
            output.Append($" {r.Layer} nearest={Nearest(r.A,r.Id)}");
            if (r.A!=r.B) output.Append(","+Nearest(r.B,r.Id));
        }
        output.AppendLine();
    }
    if(offset+page<families.Count) output.AppendLine($"next argv: {mode} {offset+page} {page} {focus}");
    output.AppendLine("Assign independent objects with preview or apply, then one or more keys=path|label|basis[|RecordKind]. " +
        "Example IDs feed trace, not whole-group decisions. Retain ambiguous parts until they are resolved.");
}
else
{
    var assignments=new Dictionary<Guid,(string Path, string Label, string Basis, string Kind)>();
    var unassigned=objects.Values.Count(o=>!Registered(o));
    var existingIds=new HashSet<string>(objects.Values.Select(o=>o.Attributes.GetUserString("RecordID"))
        .Where(x=>!string.IsNullOrWhiteSpace(x)),StringComparer.OrdinalIgnoreCase);
    var touched=new List<(Guid Id,ObjectAttributes Before)>();
    var created=new List<int>();
    bool Displayed(RhinoObject o) => o.Attributes.Visible && !o.IsHidden && doc.Layers[o.Attributes.LayerIndex].IsVisible;
    string Record(Guid id) => "R-"+id.ToString("N");
    IEnumerable<Guid> Select(string selector)
    {
        if (selector.StartsWith("@"))
        {
            var match=objects.Keys.Where(id=>id.ToString("N").StartsWith(selector.Substring(1).Replace("-",""),
                StringComparison.OrdinalIgnoreCase)).Take(2).ToArray();
            if (selector.Length<9 || match.Length!=1) throw new ArgumentException("ambiguous or missing object "+selector);
            return match;
        }
        var indices=Enumerable.Range(0,keys.Length).Where(i=>StringComparer.OrdinalIgnoreCase.Equals(keys[i],selector)).ToArray();
        if(indices.Length!=1) throw new ArgumentException("stale or ambiguous group "+selector);
        return families[indices[0]].Select(x=>x.Id);
    }
    void Propose(string row)
    {
        var sides=row.Split(new[]{'='},2);
        if (sides.Length!=2) throw new ArgumentException("Use keys=path|label|basis[|RecordKind].");
        var data=sides[1].Split('|').Select(x=>x.Trim()).ToArray();
        if ((data.Length!=3 && data.Length!=4) || data.Any(string.IsNullOrWhiteSpace))
            throw new ArgumentException("Supply a path, display name and supporting evidence.");
        var parts=data[0].Split(new[]{"::"},StringSplitOptions.None);
        if (parts.Length!=4 || parts.Any(part=>string.IsNullOrWhiteSpace(part) || part!=part.Trim() ||
            part.Contains(":") || part.Any(char.IsControl)) || parts[0].Length<4 ||
            !char.IsDigit(parts[0][0]) || !char.IsDigit(parts[0][1]) || parts[0][2]!='_')
            throw new ArgumentException("Use NN_System::Category::Type::Subtype.");
        string kind=data.Length==3 ? "Element" : data[3];
        if (kind!="Element" && kind!="Reference" && kind!="Spatial")
            throw new ArgumentException("RecordKind is Element, Reference or Spatial.");
        foreach (var id in sides[0].Split(',').SelectMany(x=>Select(x.Trim())))
        {
            var o=objects[id];
            if (Protected(o) || Registered(o) || existingIds.Contains(Record(id)))
                throw new ArgumentException($"protected or registered {id}. Inspect identity and ownership.");
            if (assignments.ContainsKey(id)) throw new ArgumentException($"multiple assignments for {id}");
            assignments.Add(id,(data[0],data[1],data[2],kind));
        }
    }
    void CheckBranch(string path, bool visible)
    {
        var full="";
        foreach (var token in path.Split(new[]{"::"},StringSplitOptions.None))
        {
            full=(full.Length==0 ? "" : full+"::")+token;
            if (!paths.TryGetValue(full,out var l)) continue;
            if (l.FullPath!=full || l.IsLocked || l.IsReference || (!l.IsVisible && visible))
                throw new ArgumentException("conflicting case, locked or hidden destination "+full);
        }
    }
    Layer Leaf(string path, Layer source, bool visible)
    {
        var parent=Guid.Empty;
        var full="";
        foreach(var token in path.Split(new[]{"::"},StringSplitOptions.None))
        {
            full=(full.Length==0 ? "" : full+"::")+token;
            if(!paths.TryGetValue(full,out var layer))
            {
                var item=new Layer { Name=token, ParentLayerId=parent };
                if(full==path)
                {
                    item.IsVisible=visible;
                    item.Color=source.Color;
                    item.RenderMaterialIndex=source.RenderMaterialIndex;
                    item.LinetypeIndex=source.LinetypeIndex;
                    item.PlotColor=source.PlotColor;
                    item.PlotWeight=source.PlotWeight;
                }
                int index=doc.Layers.Add(item);
                if(index<0) throw new InvalidOperationException($"Create failed at {full}");
                created.Add(index);
                layer=doc.Layers[index];
                if(layer.FullPath!=full) throw new InvalidOperationException($"Check layer {full}");
                paths.Add(full,layer);
            }
            parent=layer.Id;
        }
        return paths[path];
    }
    ObjectAttributes Prepare(Guid id)
    {
        var o=objects[id];
        var values=assignments[id];
        var parts=values.Path.Split(new[]{"::"},StringSplitOptions.None);
        var a=o.Attributes.Duplicate();
        void Field(string key,string value)
        {
            string old=a.GetUserString(key);
            if(!string.IsNullOrEmpty(old) && old!=value) throw new ArgumentException($"conflicting {key} for {id}");
            if(old!=value && !a.SetUserString(key,value)) throw new InvalidOperationException($"Cannot set {key}");
        }
        if(!string.IsNullOrEmpty(a.Name) && string.IsNullOrEmpty(a.GetUserString("SourceName")))
            Field("SourceName",a.Name);
        if(string.IsNullOrEmpty(a.GetUserString("SourceLayer"))) Field("SourceLayer",PathOf(o));
        Field("SourceObjectId",id.ToString());
        Field("RecordID",Record(id));
        Field("GeometryID","G-"+id.ToString("N"));
        Field("RecordKind",values.Kind);
        Field("Name",values.Label);
        Field("Evidence",values.Basis);
        Field("System",parts[0].Substring(3));
        Field("Category",parts[1]); Field("Type",parts[2]); Field("Subtype",parts[3]);
        bool element=values.Kind=="Element";
        Field("CountAsElement",element ? "true" : "false");
        Field("Disposition",element ? "Retained" : values.Kind);
        var identity=element ? "E-"+id.ToString("N") : Record(id);
        if(element) Field("ElementID",identity);
        a.Name=identity+"_"+values.Label;
        return a;
    }
    try
    {
        if (argv.Length<2) throw new ArgumentException("Supply at least one assignment.");
        if(mode=="apply" && doc.IsReadOnly) throw new ArgumentException("Document is read-only.");
        foreach(var row in argv.Skip(1)) Propose(row);
        var drafted=assignments.Keys.ToDictionary(id=>id, Prepare);
        var leaves=assignments.Keys.GroupBy(id=>assignments[id].Path,StringComparer.OrdinalIgnoreCase).ToArray();
        foreach(var group in leaves)
        {
            if(group.Any(id=>assignments[id].Path!=group.Key)) throw new ArgumentException("Inconsistent layer case.");
            CheckBranch(group.Key,group.Any(id=>Displayed(objects[id])));
            output.AppendLine($"leaf={group.Key} n={group.Count()} sample={group.First()}");
        }
        output.AppendLine($"mode={mode} selected={assignments.Count} leaves={leaves.Length}");
        if (mode=="apply")
        {
            foreach(var group in leaves)
            {
                var src=doc.Layers[objects[group.First()].Attributes.LayerIndex];
                var dst=Leaf(group.Key,src,group.Any(id=>Displayed(objects[id])));
                foreach (var id in group)
                {
                    var o=doc.Objects.FindId(id);
                    if(o==null || o.RuntimeSerialNumber!=objects[id].RuntimeSerialNumber || Protected(o))
                        throw new InvalidOperationException($"Inspect stale object {id}");
                    var shown=Displayed(o);
                    var before=profiles.Appearance(o);
                    var source=doc.Layers[o.Attributes.LayerIndex];
                    var a=drafted[id];
                    if(a.ColorSource==ObjectColorSource.ColorFromLayer && source.Color!=dst.Color)
                    {
                        a.ObjectColor=source.Color;
                        a.ColorSource=ObjectColorSource.ColorFromObject;
                    }
                    if(a.MaterialSource==ObjectMaterialSource.MaterialFromLayer &&
                        source.RenderMaterialIndex!=dst.RenderMaterialIndex)
                    {
                        a.MaterialIndex=source.RenderMaterialIndex;
                        a.MaterialSource=ObjectMaterialSource.MaterialFromObject;
                    }
                    if(a.LinetypeSource==ObjectLinetypeSource.LinetypeFromLayer && source.LinetypeIndex!=dst.LinetypeIndex)
                    {
                        a.LinetypeIndex=source.LinetypeIndex;
                        a.LinetypeSource=ObjectLinetypeSource.LinetypeFromObject;
                    }
                    if(a.PlotColorSource==ObjectPlotColorSource.PlotColorFromLayer && source.PlotColor!=dst.PlotColor)
                    {
                        a.PlotColor=source.PlotColor;
                        a.PlotColorSource=ObjectPlotColorSource.PlotColorFromObject;
                    }
                    if(a.PlotWeightSource==ObjectPlotWeightSource.PlotWeightFromLayer && source.PlotWeight!=dst.PlotWeight)
                    {
                        a.PlotWeight=source.PlotWeight;
                        a.PlotWeightSource=ObjectPlotWeightSource.PlotWeightFromObject;
                    }
                    if(!shown && dst.IsVisible) a.Visible=false;
                    a.LayerIndex=dst.Index;
                    var original=o.Attributes.Duplicate();
                    if(!doc.Objects.ModifyAttributes(id,a,true))
                        throw new InvalidOperationException($"Change failed at {id}");
                    touched.Add((id,original));
                    var result=doc.Objects.FindId(id);
                    var after=profiles.Appearance(result);
                    if(PathOf(result)!=group.Key || result.Attributes.Name!=a.Name || Displayed(result)!=shown ||
                        before.DrawArgb!=after.DrawArgb || before.MaterialName!=after.MaterialName ||
                        before.DiffuseArgb!=after.DiffuseArgb || before.Transparency!=after.Transparency ||
                        before.RenderId!=after.RenderId || before.RenderHash!=after.RenderHash ||
                        result.Attributes.GetUserString("RecordID")!=Record(id) ||
                        !(result.Attributes.GetGroupList()??Array.Empty<int>()).SequenceEqual(original.GetGroupList()??Array.Empty<int>()))
                        throw new InvalidOperationException($"Recheck appearance, grouping and attributes of {id}");
                }
            }
        }
        output.AppendLine($"changed={touched.Count} unregisteredBefore={unassigned}");
    }
    catch (Exception e)
    {
        var unresolved=new List<Guid>();
        foreach(var row in touched.AsEnumerable().Reverse())
            if(!doc.Objects.ModifyAttributes(row.Id,row.Before,true)) unresolved.Add(row.Id);
        int leftover=0;
        foreach(int i in created.AsEnumerable().Reverse()) if(!doc.Layers.Delete(i,true)) leftover++;
        output.AppendLine($"refused {e.Message} change attempts={touched.Count} unreverted={unresolved.Count} leftover layers={leftover}");
        if(unresolved.Count!=0 || leftover!=0)
            throw new InvalidOperationException("Inspect partial changes before continuing: "+string.Join(",",unresolved));
        output.AppendLine("changed=0. Recheck the document before another batch.");
        if (!(e is ArgumentException) || touched.Count!=0 || created.Count!=0) throw;
    }
}
