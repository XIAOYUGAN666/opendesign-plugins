using System.Text.Json;
using Grasshopper.Kernel;
using Grasshopper.Kernel.Types;
using Rhino.DocObjects;
using Rhino.Geometry;

namespace RhinoMcpBridge.Functions;

internal static class GrasshopperOutputs
{
    private const string ComponentIdKey = "component_id";

    private sealed record Placement(string ComponentId, GeometryBase Geometry, RhinoObject? Existing, int LayerIndex);

    [McpCommand("gh_apply_outputs", ReadOnly = false, SupportsDryRun = false)]
    internal static object Apply(RequestContext context, JsonElement parameters)
    {
        var rhino = context.RhinoDocument;
        var definition = context.RequireGrasshopperDocument();
        if (rhino.RuntimeSerialNumber != NativeFunctions.Property(parameters, "rhino_document_id").GetUInt32()
            || definition.DocumentID != NativeFunctions.Id(parameters, "gh_document_id"))
        {
            throw new NativeCommandException("documentMismatch", "The current Rhino or Grasshopper document changed. Read both active document identities again.");
        }

        var objects = NativeFunctions.Objects(context)
            .Select(item => (Id: item.Attributes.GetUserString(ComponentIdKey), Object: item))
            .Where(item => !string.IsNullOrWhiteSpace(item.Id))
            .ToLookup(item => item.Id!, item => item.Object, StringComparer.Ordinal);
        var ids = new HashSet<string>(StringComparer.Ordinal);
        var placements = new List<Placement>();
        foreach (var output in NativeFunctions.Property(parameters, "outputs").EnumerateArray())
        {
            context.CancellationToken.ThrowIfCancellationRequested();
            var componentId = NativeFunctions.Text(output, "component_id")!.Trim();
            if (componentId.Length == 0 || !ids.Add(componentId))
                throw new NativeCommandException("invalidParameters", "Each output in a batch requires a distinct component ID.");

            var matches = objects[componentId].Take(2).ToArray();
            if (matches.Length > 1)
                throw new NativeCommandException("ambiguousComponentId", "The Rhino document contains more than one object with a requested component ID.");
            var existing = matches.SingleOrDefault();
            var layerIndex = existing?.Attributes.LayerIndex ?? (NativeFunctions.Has(output, "layer")
                ? NativeFunctions.RequireLayer(context, output, nameKey: "layer").Index
                : rhino.Layers.CurrentLayerIndex);
            placements.Add(new Placement(componentId, ReadGeometry(definition, output), existing, layerIndex));
        }

        return NativeFunctions.Mutate(context, "Apply Grasshopper outputs", () => new
        {
            rhino_document_id = rhino.RuntimeSerialNumber,
            gh_document_id = definition.DocumentID,
            objects = placements.Select(item => Place(context, item)).ToArray(),
        });
    }

    private static GeometryBase ReadGeometry(GH_Document definition, JsonElement output)
    {
        var selector = NativeFunctions.Text(output, "instance_id")!;
        var owner = GrasshopperOperations.ResolveSelector(definition, selector);
        if (owner is IGH_ActiveObject active && (active.Locked || active.RuntimeMessageLevel == GH_RuntimeMessageLevel.Error))
            throw new NativeCommandException("unsolvedGrasshopperOutput", "The selected Grasshopper output cannot be used while its component is disabled or has errors.");

        var port = GrasshopperOperations.ResolvePort(owner, output, "output", "output_index", "output_name");
        var indices = NativeFunctions.Property(output, "branch").EnumerateArray().Select(value => value.GetInt32()).ToArray();
        var path = port.VolatileData.Paths.FirstOrDefault(candidate => candidate.Indices.SequenceEqual(indices));
        var branch = path is null ? null : port.VolatileData.get_Branch(path);
        var itemIndex = NativeFunctions.Integer(output, "item_index");
        if (branch is null || itemIndex < 0 || itemIndex >= branch.Count)
            throw new NativeCommandException("grasshopperOutputNotFound", "The selected output branch or item does not have data. Solve and read the output again.");

        var valueInBranch = branch[itemIndex];
        var data = valueInBranch is IGH_Goo goo ? goo.ScriptVariable() : valueInBranch;
        GeometryBase? geometry = data switch
        {
            GeometryBase value => value.Duplicate(),
            Point3d value => new Point(value),
            Line value => new LineCurve(value),
            Polyline value => new PolylineCurve(value),
            Circle value => value.ToNurbsCurve(),
            Arc value => new ArcCurve(value),
            Rectangle3d value => value.ToNurbsCurve(),
            Box value => value.ToBrep(),
            _ => null,
        };
        return geometry is { IsValid: true } ? geometry
            : throw new NativeCommandException("unsupportedGeometry", "The selected output item is not valid Rhino geometry.");
    }

    private static object Place(RequestContext context, Placement item)
    {
        context.CancellationToken.ThrowIfCancellationRequested();
        var table = context.RhinoDocument.Objects;
        var id = item.Existing?.Id ?? Guid.Empty;
        var change = "unchanged";
        if (item.Existing is null)
        {
            using var attributes = context.RhinoDocument.CreateDefaultAttributes();
            attributes.Name = item.ComponentId;
            attributes.LayerIndex = item.LayerIndex;
            attributes.SetUserString(ComponentIdKey, item.ComponentId);
            id = NativeFunctions.AddGeometry(context, item.Geometry, attributes);
            change = "created";
        }
        else if (!GeometryBase.GeometryEquals(item.Existing.Geometry, item.Geometry))
        {
            if (!table.Replace(id, item.Geometry, ignoreModes: false))
                throw new NativeCommandException("geometryModifyFailed", "Rhino could not replace the existing component geometry.");
            change = "updated";
        }

        var stored = table.FindId(id);
        if (stored?.Attributes.GetUserString(ComponentIdKey) != item.ComponentId)
            throw new NativeCommandException("geometryReadbackFailed", "The resulting Rhino object could not be read back with the expected component ID.");
        return new
        {
            component_id = item.ComponentId,
            object_id = id,
            change,
            geometry_type = NativeFunctions.GeometryType(stored.Geometry),
        };
    }
}
