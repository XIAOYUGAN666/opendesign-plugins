// Read-only. Compare families within each current or proposed destination.
// Edit Bucket to look up a proposed path by object Id. Set focus and offset for details.
string Bucket(RhinoObject o) => doc.Layers[o.Attributes.LayerIndex].FullPath;
string focus = "";
int offset = 0, page = 48;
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
var families = layers.Where(x => x.Path.IndexOf(focus,StringComparison.OrdinalIgnoreCase) >= 0)
    .SelectMany(x => x.Groups.OrderBy(g => g.Count()).ThenBy(g => g.Key, StringComparer.Ordinal))
    .ToList();
output.AppendLine($"objects={rows.Count} errors={rows.Count(x=>!x.Box.IsValid)} units={doc.ModelUnitSystem} " +
    $"layers={layers.Count} contrastLayers={layers.Count(x=>x.Groups.Count>1)} groupsInFocus={families.Count} " +
    $"offset={offset} remaining={Math.Max(0,families.Count-offset-page)}");
output.AppendLine("L/W/T or non-Brep box diagonal. nearest = id prefix @ box gap. Check true ends, contacts and function.");
foreach (var group in families.Skip(offset).Take(page))
{
    var r = group.OrderBy(x=>x.L).ThenBy(x=>x.Id).First();
    var dims = RangeOf(group.Select(x=>x.L));
    if (r.W > 0) dims += "/" + RangeOf(group.Select(x=>x.W)) + "/" + RangeOf(group.Select(x=>x.T));
    var leads = Nearest(r.A,r.Id);
    if (r.A != r.B) leads += "," + Nearest(r.B,r.Id);
    output.AppendLine($"{r.Layer} n={group.Count()} {r.Clue} span={dims} example={r.Id} nearest={leads}");
}
