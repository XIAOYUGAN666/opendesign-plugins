// Detached trials by default. Use only in a verified working model. No file operations.
// argv: [] or ["preview", offset] for observations, ["apply", key, ...] for chosen families.
// Copy and narrow Eligible or Family if some members need a different decision.
var mode = argv.FirstOrDefault() ?? "preview";
bool apply = mode == "apply";
if ((!apply && mode != "preview") || (apply ? argv.Length < 2 : argv.Length > 2))
    throw new ArgumentException("Use preview [offset] or apply key [key ...]");
int offset = !apply && argv.Length > 1 ? int.Parse(argv[1]) : 0;
if (offset < 0 || (apply && doc.IsReadOnly)) throw new InvalidOperationException("Check offset and working file.");

bool Eligible(RhinoObject o, Brep b) =>
    o.IsNormal && !o.IsLocked && !o.IsReference && !doc.Layers[o.Attributes.LayerIndex].IsLocked &&
    !o.HasSubobjectMaterials && !o.HasHistoryRecord() && o.HistoryChildren().Length == 0 &&
    !b.HasUserData && !b.Faces.Any(f => !f.PerFaceColor.IsEmpty || f.HasUserData);
string Family(RhinoObject o, int outer, int holes) =>
    $"{doc.Layers[o.Attributes.LayerIndex].FullPath} outer={outer} bores={holes}";
var rows = new List<(string Family, Guid Id, uint Serial, uint Crc, int Saved, double Gap, double Change)>();
int kept = 0, errors = 0, changed = 0;
foreach (var obj in profiles.Objects().OrderBy(o => o.Id))
{
    if (!(obj.Geometry is Brep body)) continue;
    try
    {
        var proposal = profiles.Round(body);
        using var detached = proposal.Shape;
        if (detached == null) continue;
        if (!Eligible(obj,body)) { kept++; continue; }
        rows.Add((Family(obj,proposal.OuterRounds,proposal.Bores), obj.Id, obj.RuntimeSerialNumber,
            body.DataCRC(0), body.Faces.Count - detached.Faces.Count, proposal.MaxDeviation,
            Math.Abs(proposal.VolumeDelta) / Math.Abs(body.GetVolume())));
    }
    catch (Exception e)
    {
        if (++errors <= 6) output.AppendLine($"inspect {obj.Id} {e.GetType().Name}");
    }
}
// Local change detector, not authorization. Recheck both the intended context and actual mating geometry.
var seed = RhinoMath.CRC32(doc.RuntimeSerialNumber, doc.ModelAbsoluteTolerance);
var families = rows.GroupBy(x=>x.Family).OrderBy(g=>g.Key, StringComparer.Ordinal).Select(g => {
    var key = RhinoMath.CRC32(seed,Encoding.UTF8.GetBytes(g.Key));
    foreach (var r in g)
    {
        key = RhinoMath.CRC32(key,r.Id.ToByteArray());
        key = RhinoMath.CRC32(key,BitConverter.GetBytes(r.Serial));
        key = RhinoMath.CRC32(key,BitConverter.GetBytes(r.Crc));
    }
    return (Key:key.ToString("X8"), Members:g);
}).ToArray();
output.AppendLine($"mode={mode} units={doc.ModelUnitSystem} eligible={rows.Count} protected={kept} " +
    $"errors={errors} families={families.Length}");
if (!apply)
{
    foreach (var family in families.Skip(offset).Take(32))
    {
        var g = family.Members;
        var worst = g.OrderByDescending(x=>x.Gap).First();
        output.AppendLine($"key={family.Key} {g.Key} n={g.Count()} faceGain={g.Sum(x=>x.Saved)} " +
            $"maxChord={worst.Gap:G5} maxVolumeRatio={g.Max(x=>x.Change):G4} inspect={worst.Id}");
    }
    output.AppendLine($"remaining={Math.Max(0,families.Length-offset-32)}. Check intent and clearances before apply.");
}
else
{
    var requested = new HashSet<string>(argv.Skip(1),StringComparer.OrdinalIgnoreCase);
    var groups = families.Where(f=>requested.Contains(f.Key)).ToList();
    if (requested.Any(k=>groups.Count(g=>StringComparer.OrdinalIgnoreCase.Equals(g.Key,k))!=1))
        output.AppendLine("stale or ambiguous selection. No edits. Preview the current state again.");
    else
    {
        foreach (var group in groups)
        {
            foreach (var row in group.Members)
            {
                var o = doc.Objects.FindId(row.Id);
                if (o == null || o.RuntimeSerialNumber != row.Serial || !(o.Geometry is Brep b) ||
                    !Eligible(o,b) || b.DataCRC(0) != row.Crc)
                    throw new InvalidOperationException($"Reconcile before continuing at {row.Id}");
                var p = profiles.Round(b);
                using var shape = p.Shape;
                if (shape == null || Family(o,p.OuterRounds,p.Bores) != row.Family)
                    throw new InvalidOperationException($"Recheck proposal at {row.Id}");
                var before = o.Attributes.Duplicate();
                var expected = shape.DataCRC(0);
                if (!doc.Objects.Replace(row.Id,shape))
                    throw new InvalidOperationException($"Replace failed at {row.Id}. Read back this group.");
                var saved = doc.Objects.FindId(row.Id);
                if (saved == null || !(saved.Geometry is Brep result) || !result.IsValid || !result.IsSolid ||
                    result.DataCRC(0)!=expected || saved.Attributes.LayerIndex!=before.LayerIndex ||
                    saved.Attributes.Name!=before.Name || saved.Attributes.MaterialIndex!=before.MaterialIndex ||
                    !(saved.Attributes.GetGroupList() ?? Array.Empty<int>()).SequenceEqual(before.GetGroupList() ?? Array.Empty<int>()))
                    throw new InvalidOperationException($"Inspect partial changes at {row.Id}");
                changed++;
            }
            output.AppendLine($"applied {group.Key} count={group.Members.Count()} sample={group.Members.First().Id}");
        }
    }
}
output.AppendLine($"changed={changed}");
