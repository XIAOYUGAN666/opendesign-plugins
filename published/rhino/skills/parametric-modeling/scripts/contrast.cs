// Read-only. Compare families within each current or proposed destination.
// Optional argv = [offset, page-size, path-substring]. Edit Bucket in a project copy for proposed paths.
string Bucket(RhinoObject o) => doc.Layers[o.Attributes.LayerIndex].FullPath;
int offset = argv.Length > 0 ? int.Parse(argv[0]) : 0;
int page = argv.Length > 1 ? int.Parse(argv[1]) : 32;
string focus = argv.Length > 2 ? argv[2] : "";
if (offset < 0 || page < 1 || argv.Length > 3) throw new ArgumentException("Use offset, page-size, path-substring.");
var tol = doc.ModelAbsoluteTolerance;
var angle = doc.ModelAngleToleranceRadians;
string Inclination(Vector3d v) => v.IsParallelTo(Vector3d.ZAxis, angle) != 0 ? "vertical"
    : v.IsPerpendicularTo(Vector3d.ZAxis, angle) ? "horizontal" : "oblique";
// Relative proportions split the sample, never assign function. Dimensions are approximate.
string Spans(double length, double width, double depth) =>
    width <= tol ? "thin" : depth <= tol ? "sheet"
    : length / width >= width / depth ? "length-led" : "width-led";
var rows = new List<(string Layer, Guid Id, string Clue, double L, double W, double T,
    Point3d A, Point3d B, BoundingBox Box)>();
foreach (var obj in profiles.Objects())
{
    var path = Bucket(obj);
    try
    {
        var g = obj.Geometry;
        if (g == null || !g.IsValid) throw new ArgumentException();
        var box = g.GetBoundingBox(true);
        if (!box.IsValid) throw new ArgumentException();
        if (g is Brep shape)
        {
            var m = profiles.Measure(shape);
            var clue = Spans(m.Length,m.Width,m.Thickness) + " along=" + Inclination(m.Axis)
                + " normal=" + Inclination(m.ThicknessAxis) + " passages=" + (m.Tunnels?.ToString() ?? "?")
                + (m.CylinderFaces > 0 ? " cylinder" : m.PlanarFaces < m.FaceCount ? " curved" : "")
                + (m.IsSolid ? "" : " open");
            rows.Add((path,obj.Id,clue,m.Length,m.Width,m.Thickness,m.Start,m.End,box));
        }
        else
        {
            var curve = g as Curve;
            rows.Add((path,obj.Id,g.ObjectType.ToString(),box.Diagonal.Length,0,0,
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
output.AppendLine($"objects={rows.Count} errors={rows.Count(x=>!x.Box.IsValid)} units={doc.ModelUnitSystem} " +
    $"layers={layers.Count} contrastLayers={layers.Count(x=>x.Groups.Count>1)} groupsInFocus={families.Count} " +
    $"offset={offset} remaining={Math.Max(0,families.Count-offset-page)}");
output.AppendLine("L/W/T, |axis.Z| and Z range or non-Brep box diagonal. nearest = id prefix @ box gap. Confirm contacts.");
if (offset == 0)
{
    output.AppendLine("Layer totals (objects/groups) " + string.Join("  ", selected.Take(40).Select(x =>
        $"{x.Path}={x.Groups.Sum(g=>g.Count())}/{x.Groups.Count}")) + $" layersOmitted={Math.Max(0,selected.Count-40)}");
}
foreach (var group in families.Skip(offset).Take(page))
{
    var r = group.OrderBy(x=>x.L).ThenBy(x=>x.Id).First();
    var dims = RangeOf(group.Select(x=>x.L));
    if (r.W > 0) dims += "/" + RangeOf(group.Select(x=>x.W)) + "/" + RangeOf(group.Select(x=>x.T));
    var leads = Nearest(r.A,r.Id);
    if (r.A != r.B) leads += "," + Nearest(r.B,r.Id);
    var spans = group.Where(x=>x.A.IsValid && x.A.DistanceTo(x.B)>tol).ToArray();
    var axis = spans.Length==0 ? "-" : RangeOf(spans.Select(x=>Math.Abs(x.A.Z-x.B.Z)/x.A.DistanceTo(x.B)));
    var z = r.Box.IsValid ? RangeOf(group.SelectMany(x=>new[]{x.Box.Min.Z,x.Box.Max.Z})) : "-";
    output.AppendLine($"{r.Layer} n={group.Count()} {r.Clue} span={dims} axialZ={axis} z={z} example={r.Id} nearest={leads}");
}
