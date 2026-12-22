using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Rhino.DocObjects;
using Rhino.FileIO;
using Rhino.Geometry;

namespace RhinoMcpBridge.Functions;

/// <summary>Inspect the saved 3DM archive independently of any in-memory document.</summary>
internal static class ArchiveSummary
{
    private sealed record LayerState(string Path, bool Visible, bool Locked);
    private const int LayerLimit = 80;

    [McpCommand("inspect_rhino_archive", ReadOnly = true, SupportsDryRun = false)]
    internal static object Inspect(RequestContext context, JsonElement parameters) =>
        Read(ModelDocumentFiles.ExistingPath(parameters, ".3dm"), context.CancellationToken);

    internal static object Read(string path, CancellationToken token)
    {
        token.ThrowIfCancellationRequested();
        // Hold the same file for hashing and inspection. Do not report a verified
        // digest if a different writer can replace it between these two operations.
        using var file = File.Open(path, FileMode.Open, FileAccess.Read, FileShare.Read);
        using var archive = File3dm.Read(path)
            ?? throw new NativeCommandException("archiveReadFailed", "The saved 3DM could not be read.");
        var tolerance = archive.Settings.ModelAbsoluteTolerance;
        var layers = archive.AllLayers.ToDictionary(layer => layer.Id);
        var states = layers.Values.ToDictionary(layer => layer.Index, LayerInfo);
        var ids = new HashSet<Guid>();
        var counts = new SortedDictionary<string, int>(StringComparer.Ordinal);
        var geometry = new SortedDictionary<string, int>(StringComparer.Ordinal);
        int hidden = 0, locked = 0, definitionPieces = 0, unnamed = 0, tagged = 0, invalid = 0;
        int solid = 0, open = 0, faces = 0, planar = 0, cylinders = 0, withCylinder = 0;
        foreach (var item in archive.Objects)
        {
            token.ThrowIfCancellationRequested();
            if (item?.Attributes is not { } a || item.Geometry is not { } shape ||
                a.ObjectId == Guid.Empty || !ids.Add(a.ObjectId) || !states.TryGetValue(a.LayerIndex, out var state))
                throw Incomplete();
            Count(counts, state.Path);
            Count(geometry, shape.ObjectType.ToString());
            if (!state.Visible || !a.Visible || a.Mode == ObjectMode.Hidden) hidden++;
            if (state.Locked || a.Mode == ObjectMode.Locked) locked++;
            if (a.IsInstanceDefinitionObject) definitionPieces++;
            if (string.IsNullOrWhiteSpace(a.Name)) unnamed++;
            if (a.UserStringCount > 0) tagged++;
            if (!shape.IsValid) { invalid++; continue; }
            if (shape is not Brep brep) continue;
            if (brep.IsSolid) solid++;
            else open++;
            faces += brep.Faces.Count;
            var before = cylinders;
            foreach (var face in brep.Faces)
            {
                if (face.IsPlanar(tolerance)) planar++;
                else if (face.IsCylinder(tolerance)) cylinders++;
            }
            if (cylinders != before) withCylinder++;
        }
        if (ids.Count != archive.Objects.Count) throw Incomplete();
        token.ThrowIfCancellationRequested();
        using var sha = SHA256.Create();
        string idList = string.Join("\n", ids.Select(x => x.ToString("D")).OrderBy(x => x, StringComparer.Ordinal));
        return new
        {
            file_name = Path.GetFileName(path),
            bytes = file.Length,
            sha256 = Hex(sha.ComputeHash(file)),
            object_ids_sha256 = Hex(sha.ComputeHash(Encoding.ASCII.GetBytes(idList))),
            units = archive.Settings.ModelUnitSystem.ToString(),
            tolerance,
            objects = ids.Count, definition_pieces = definitionPieces,
            layers = layers.Count, nonempty_layers = counts.Count, materials = archive.AllMaterials.Count,
            by_layer = counts.Take(LayerLimit).Select(kv => new { path = kv.Key, count = kv.Value }).ToArray(),
            omitted_layers = Math.Max(0, counts.Count - LayerLimit), geometry,
            hidden, locked, unnamed, tagged, invalid,
            solid_breps = solid, open_breps = open, brep_faces = faces,
            planar_faces = planar, cylinder_faces = cylinders, breps_with_cylinders = withCylinder,
        };

        LayerState LayerInfo(Layer layer)
        {
            var parts = new Stack<string>();
            bool visible = true, isLocked = false;
            while (true)
            {
                if (parts.Count >= layers.Count) throw Incomplete();
                parts.Push(layer.Name);
                visible &= layer.IsVisible;
                isLocked |= layer.IsLocked;
                if (layer.ParentLayerId == Guid.Empty) break;
                if (!layers.TryGetValue(layer.ParentLayerId, out var parent)) throw Incomplete();
                layer = parent;
            }
            return new LayerState(string.Join("::", parts), visible, isLocked);
        }
    }

    private static string Hex(byte[] bytes) => BitConverter.ToString(bytes).Replace("-", "").ToLowerInvariant();

    private static void Count(IDictionary<string, int> counts, string key) =>
        counts[key] = counts.TryGetValue(key, out var previous) ? previous + 1 : 1;

    private static NativeCommandException Incomplete() =>
        new("archiveReadIncomplete", "Incomplete object, duplicate identity or invalid layer in the saved 3DM. Check the file before editing.");
}
