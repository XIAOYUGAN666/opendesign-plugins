// Read-only RhinoCommon survey. Scope is active top-level objects, including hidden and locked.
// The labels below describe observations. Decide function from neighbors and design evidence.
int offset = argv.Length > 0 ? int.Parse(argv[0]) : 0;
if (offset < 0 || argv.Length > 1) throw new ArgumentException("Pass the layer offset only.");
var objects = profiles.Objects();
var rows = new System.Collections.Generic.List<(int Layer, Guid Id, string Type, int Faces,
    int Cylinders, int Outside, int Bores, int Reduction, double Departure, string Material)>();
foreach (var obj in objects)
{
    var layer = obj.Attributes.LayerIndex;
    try
    {
        var look = profiles.Appearance(obj);
        var material = look.RenderId?.ToString() ?? look.MaterialName ?? "default";
        var g = obj.Geometry;
        if (g == null || !g.IsValid || !(g is Brep shape))
        {
            rows.Add((layer, obj.Id, g != null && g.IsValid ? g.ObjectType.ToString() : "invalid",
                0, 0, 0, 0, 0, 0, material));
            continue;
        }
        var faces = shape.Faces.Count;
        var cylinders = shape.Faces.Count(f => f.IsCylinder(doc.ModelAbsoluteTolerance));
        var trial = profiles.Round(shape);
        using var candidate = trial.Shape;
        var family = !shape.IsSolid ? "open" : candidate != null
            ? trial.OuterRounds > 0 ? trial.Bores > 0 ? "hollow?" : "round?" : "bored?"
            : cylinders > 0 ? "analytic" : shape.Faces.Any(f => f.Loops.Count > 1)
            ? "trimmed" : "solid";
        rows.Add((layer, obj.Id, family, faces, cylinders, trial.OuterRounds,
            trial.Bores, faces - (candidate?.Faces.Count ?? faces), trial.MaxDeviation, material));
    }
    catch (Exception)
    {
        rows.Add((layer, obj.Id, "error", 0, 0, 0, 0, 0, 0, ""));
    }
}
var layers = rows.GroupBy(r => r.Layer).OrderByDescending(g => g.Count()).ThenBy(g=>g.Key).ToList();
output.AppendLine($"top={rows.Count} layers={layers.Count} units={doc.ModelUnitSystem} " +
    $"faces={rows.Sum(r=>r.Faces)} cylinders={rows.Sum(r=>r.Cylinders)} " +
    $"open={rows.Count(r=>r.Type=="open")} invalid={rows.Count(r=>r.Type=="invalid")} errors={rows.Count(r=>r.Type=="error")}");
output.AppendLine($"roundCandidates={rows.Count(r=>r.Outside+r.Bores>0)} outside={rows.Sum(r=>r.Outside)} " +
    $"bores={rows.Sum(r=>r.Bores)} possibleFaceReduction={rows.Sum(r=>r.Reduction)} " +
    $"maxChordDeparture={rows.Select(r=>r.Departure).DefaultIfEmpty().Max():G5}");
output.AppendLine($"All rows counted. Geometry only. Layer offset={offset} remaining={Math.Max(0,layers.Count-offset-40)}");
foreach (var g in layers.Skip(offset).Take(40))
{
    var classes = g.GroupBy(x=>x.Type).Select(h => h.Key + "=" + h.Count());
    var sample = g.OrderByDescending(r => r.Reduction).First();
    output.AppendLine($"{g.Key} {doc.Layers[g.Key].FullPath} n={g.Count()} materials={g.Select(x=>x.Material).Distinct().Count()} " +
        string.Join(" ",classes) + $" faces={g.Min(r=>r.Faces)}..{g.Max(r=>r.Faces)} sample={sample.Id}");
}
foreach (var r in rows.Where(x => x.Type=="error" || x.Type=="invalid" || x.Type=="open").Take(8))
    output.AppendLine($"{r.Type} {r.Id}");
