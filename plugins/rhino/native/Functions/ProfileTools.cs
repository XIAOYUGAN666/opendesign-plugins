using Rhino;
using Rhino.DocObjects;
using Rhino.Geometry;

namespace RhinoMcpBridge.Functions;

/// <summary>Geometry evidence for RhinoCommon scripts. No application-specific labels or document writes.</summary>
public sealed class ProfileTools(RhinoDoc document)
{
    /// <summary>Top-level document objects. Hidden and locked are included, definition pieces and reference worksessions are not.</summary>
    public RhinoObject[] Objects() => document.Objects.GetObjectList(InventorySettings()).ToArray();

    // The default ObjectTable iterator omits hidden items. Keep inventory and
    // observation separate from the scope of an edit or selection.
    internal static ObjectEnumeratorSettings InventorySettings() => new()
    {
        NormalObjects = true, HiddenObjects = true, LockedObjects = true, ActiveObjects = true,
        ReferenceObjects = false, IdefObjects = false, DeletedObjects = false, VisibleFilter = false
    };

    /// <summary>Resolve display and material bindings on a live object without relying on material table positions.</summary>
    public AppearanceMeasure Appearance(RhinoObject obj, bool front = true)
    {
        if (obj is null || obj.IsDeleted || obj.Document?.RuntimeSerialNumber != document.RuntimeSerialNumber)
            throw new ArgumentException("Use a current object from the bound document.", nameof(obj));
        var material = obj.GetMaterial(front);
        var render = obj.GetRenderMaterial(front);
        var attributes = obj.Attributes;
        return new AppearanceMeasure(attributes.DrawColor(document).ToArgb(),
            attributes.ColorSource.ToString(), attributes.MaterialSource.ToString(),
            material?.Name, material?.DiffuseColor.ToArgb(), material?.Transparency,
            render?.Id, render?.RenderHash);
    }

    /// <summary>Propose analytic faces for complete matching polygonal rings. Does not edit the source.</summary>
    public RoundProposal Round(Brep shape) => RoundFeatures.Propose(shape, document.ModelAbsoluteTolerance);

    /// <summary>Approximate local spans from edge/face frames. Endpoints are box centers, not design centerlines.</summary>
    public ProfileMeasure Measure(Brep shape)
    {
        if (shape is null || !shape.IsValid)
            throw new ArgumentException("Inspect or repair the invalid B-rep before measuring.", nameof(shape));
        double tolerance = document.ModelAbsoluteTolerance;
        var bounds = shape.GetBoundingBox(true);
        Plane best = new(bounds.Center, Vector3d.XAxis, Vector3d.YAxis);
        var local = shape.GetBoundingBox(best);
        var directions = new List<Vector3d>();
        bool allStraight = shape.Edges.All(e => e.IsLinear(tolerance));
        int planar = 0, cylinder = 0, holes = 0;
        foreach (var f in shape.Faces)
        {
            if (f.IsPlanar(tolerance)) planar++;
            else if (f.IsCylinder(tolerance)) cylinder++;
            holes += f.Loops.Count(l => l.LoopType == BrepLoopType.Inner);
        }
        var points = allStraight && planar == shape.Faces.Count
            ? shape.Vertices.Select(v => v.Location).ToArray() : null;
        void Consider(Plane plane)
        {
            if (!plane.IsValid) return;
            var box = points is {Length: > 0}
                ? new BoundingBox(points, Transform.PlaneToPlane(plane, Plane.WorldXY))
                : shape.GetBoundingBox(plane);
            if (!box.IsValid || (box.Volume > local.Volume ||
                (box.Volume == local.Volume && box.Area >= local.Area))) return;
            best = plane;
            local = box;
        }

        // An analytic rod can have only circular rims and a seam, with no
        // straight edge on a planar face. Its cylinder provides the missing axis.
        if (cylinder > 0)
        {
            var normals = new List<Vector3d>();
            foreach (var face in shape.Faces)
            {
                if (!face.TryGetCylinder(out var tube, tolerance) ||
                    normals.Any(n => n.IsParallelTo(tube.Axis, 1e-6) != 0)) continue;
                normals.Add(tube.Axis);
                Consider(new Plane(bounds.Center, tube.Axis));
            }
        }
        // Look at several directions so diagonal cuts and notches need not determine the frame.
        foreach (var edge in shape.Edges.Where(e => e.IsLinear(tolerance))
                     .OrderByDescending(e => e.PointAtStart.DistanceToSquared(e.PointAtEnd)))
        {
            var x = edge.PointAtEnd - edge.PointAtStart;
            if (!x.Unitize() || directions.Any(d => d.IsParallelTo(x, 1e-6) != 0)) continue;
            directions.Add(x);
            foreach (int index in edge.AdjacentFaces())
            {
                if (!shape.Faces[index].TryGetPlane(out Plane side, tolerance)) continue;
                var plane = new Plane(bounds.Center, x, Vector3d.CrossProduct(side.Normal, x));
                Consider(plane);
            }
            if (directions.Count == 12) break;
        }
        var d = local.Diagonal;
        var axes = new[] { (d.X, best.XAxis), (d.Y, best.YAxis), (d.Z, best.ZAxis) }
            .OrderByDescending(pair => pair.Item1).ToArray();
        var center = best.PointAt(local.Center.X, local.Center.Y, local.Center.Z);
        return new ProfileMeasure(center, axes[0].Item2, axes[1].Item2, axes[2].Item2,
            axes[0].Item1, axes[1].Item1, axes[2].Item1, shape.IsSolid,
            shape.Faces.Count, planar, cylinder, holes, Tunnels(shape, holes));
    }

    // For a single connected closed shell, chi = V - E + F - inner loops.
    // The genus counts independent passages. A tube and a one-hole plate
    // both have one. It does not determine purpose or fastener count.
    private static int? Tunnels(Brep b, int innerLoops)
    {
        if (!b.IsSolid || !b.IsManifold || b.Faces.Count == 0) return null;
        int twice = 2 - b.Vertices.Count + b.Edges.Count - b.Faces.Count + innerLoops;
        if (twice < 0 || twice % 2 != 0) return null;
        var visited = new HashSet<int> { 0 };
        var open = new Stack<int>();
        open.Push(0);
        while (open.Count > 0)
        {
            var face = b.Faces[open.Pop()];
            if (face.Loops.Any(loop => loop.LoopType != BrepLoopType.Outer &&
                                      loop.LoopType != BrepLoopType.Inner)) return null;
            foreach (int neighbor in face.AdjacentFaces())
                if (visited.Add(neighbor)) open.Push(neighbor);
        }
        return visited.Count == b.Faces.Count ? twice / 2 : null;
    }
}

public sealed record AppearanceMeasure(int DrawArgb, string ColorSource, string MaterialSource,
    string? MaterialName, int? DiffuseArgb, double? Transparency, Guid? RenderId, uint? RenderHash);

public sealed record ProfileMeasure(Point3d Center, Vector3d Axis, Vector3d WidthAxis,
    Vector3d ThicknessAxis, double Length, double Width, double Thickness, bool IsSolid,
    int FaceCount, int PlanarFaces, int CylinderFaces, int InnerLoops, int? Tunnels)
{
    public Point3d Start => Center - Axis * (Length * .5);
    public Point3d End => Center + Axis * (Length * .5);
    public double ZRatio => Math.Abs(Axis.Z);
}
