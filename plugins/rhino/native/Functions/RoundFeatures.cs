using Rhino.Geometry;

namespace RhinoMcpBridge.Functions;

/// <summary>A matched side band. Errors are measured against the two proposed end circles, in model units.</summary>
public sealed record RoundFeature(bool Outside, int Sides, Point3d Start, Point3d End,
    double Radius, double MaxVertexError, double MaxChordSag);

/// <summary>An unattached candidate. The caller owns Shape. MaxDeviation includes a modeling tolerance.</summary>
public sealed record RoundProposal(Brep? Shape, int OuterRounds, int Bores, double MaxDeviation,
    double VolumeDelta, string Reason)
{
    public IReadOnlyList<RoundFeature> Features { get; init; } = Array.Empty<RoundFeature>();
}

internal static class RoundFeatures
{
    private sealed record Ring(BrepLoop Loop, Point3d[] Points, Circle Circle, int[] Walls,
        double Area);

    private sealed record Pair(Ring A, Ring B, Circle BaseCircle, double Height, RoundFeature Feature)
    {
        public bool Outside => Feature.Outside;
        public double Increment => (Outside ? 1 : -1) * Height *
            (Math.PI * BaseCircle.Radius * BaseCircle.Radius - (A.Area + B.Area) / 2);
    }

    private static RoundProposal Skip(string reason) => new(null, 0, 0, 0, 0, reason);

    public static RoundProposal Propose(Brep original, double tolerance)
    {
        if (original is null || !original.IsValid || !original.IsSolid || !original.IsManifold)
            return Skip("A valid closed manifold is required.");
        if (!(tolerance > 0)) return Skip("Check document tolerance.");
        var rims = new List<Ring>();
        foreach (var face in original.Faces)
        {
            if (!face.TryGetPlane(out _, tolerance)) continue;
            foreach (var loop in face.Loops)
                if (TryRim(original, loop, tolerance) is { } ring) rims.Add(ring);
        }
        var pairs = new List<Pair>();
        var walls = new HashSet<int>();
        foreach (var candidates in rims.GroupBy(r => r.Walls[0]))
        {
            var rimsHere = candidates.ToArray();
            if (rimsHere.Length != 2 || !rimsHere[0].Walls.SequenceEqual(rimsHere[1].Walls) ||
                Match(rimsHere[0], rimsHere[1], tolerance) is not { } pair) continue;
            if (pair.A.Walls.Any(walls.Contains)) return Skip("Overlapping side bands.");
            walls.UnionWith(pair.A.Walls);
            pairs.Add(pair);
        }
        if (pairs.Count == 0)
            return Skip("No congruent regular rings with a shared prismatic side band.");
        var caps = new HashSet<int>(pairs.SelectMany(p => new[] {p.A.Loop.Face.FaceIndex, p.B.Loop.Face.FaceIndex}));
        if (walls.Overlaps(caps)) return Skip("An end face belongs to another side band.");

        var patches = new List<Brep>();
        var loops = new Dictionary<int, Curve>();
        try
        {
            foreach (var pair in pairs)
            {
                var cylinder = new Cylinder(pair.BaseCircle, pair.Height);
                var wall = cylinder.ToBrep(false, false);
                if (wall is null) return Skip("Cylinder construction failed.");
                patches.Add(wall);
                loops.Add(pair.A.Loop.LoopIndex, new ArcCurve(pair.BaseCircle));
                loops.Add(pair.B.Loop.LoopIndex, new ArcCurve(cylinder.CircleAt(pair.Height)));
            }
            foreach (var face in original.Faces)
            {
                if (walls.Contains(face.FaceIndex)) continue;
                if (!caps.Contains(face.FaceIndex))
                {
                    patches.Add(face.DuplicateFace(false));
                    continue;
                }
                var boundaries = new List<Curve>();
                foreach (var loop in face.Loops)
                {
                    if (!loops.TryGetValue(loop.LoopIndex, out var curve))
                    {
                        curve = loop.To3dCurve();
                        if (curve is null || !curve.IsClosed) return Skip("An unchanged boundary is not closed.");
                        loops.Add(loop.LoopIndex, curve);
                    }
                    boundaries.Add(curve);
                }
                var trimmed = Brep.CreatePlanarBreps(boundaries, tolerance);
                if (trimmed is null || trimmed.Length != 1 || trimmed[0].Faces.Count != 1 ||
                    trimmed[0].Loops.Count != boundaries.Count)
                {
                    if (trimmed is not null) foreach (var part in trimmed) part.Dispose();
                    return Skip("End face would change connectivity or lose an opening.");
                }
                patches.Add(trimmed[0]);
            }

            var joined = Brep.JoinBreps(patches, tolerance);
            if (joined is null || joined.Length != 1)
            {
                if (joined is not null) foreach (var part in joined) part.Dispose();
                return Skip("Rebuilt faces do not join into a single body.");
            }
            using var test = joined[0];
            if (test.SolidOrientation == BrepSolidOrientation.Inward) test.Flip();
            if (!test.IsValid || !test.IsSolid || !test.IsManifold ||
                test.SolidOrientation != BrepSolidOrientation.Outward ||
                test.Faces.Count != original.Faces.Count - walls.Count + pairs.Count)
                return Skip("Validity, orientation or face count changed unexpectedly.");
            double source = Math.Abs(original.GetVolume());
            double delta = test.GetVolume() - source;
            double expected = pairs.Sum(p => p.Increment);
            double margin = source * 1e-6 + pairs.Sum(p => p.Height * p.BaseCircle.Radius * tolerance * 8);
            if (!(source > 0 && Math.Abs(delta - expected) <= margin))
                return Skip("Volume change is inconsistent with the measured chords.");
            var measured = pairs.Select(p => p.Feature).ToArray();
            double deviation = measured.Max(f => Math.Max(f.MaxVertexError, f.MaxChordSag)) + tolerance;
            var oldBox = original.GetBoundingBox(true);
            var newBox = test.GetBoundingBox(true);
            if (!oldBox.IsValid || !newBox.IsValid ||
                oldBox.Min.DistanceTo(newBox.Min) > Math.Sqrt(3) * (deviation + tolerance) ||
                oldBox.Max.DistanceTo(newBox.Max) > Math.Sqrt(3) * (deviation + tolerance))
                return Skip("The body moved outside the original chord envelope.");
            return new RoundProposal(test.DuplicateBrep(), pairs.Count(p => p.Outside),
                pairs.Count(p => !p.Outside), deviation, delta, "Candidate only. Confirm design intent and fit.")
            {
                Features = measured
            };
        }
        finally
        {
            foreach (var patch in patches) patch.Dispose();
            foreach (var loop in loops.Values) loop.Dispose();
        }
    }

    private static Ring? TryRim(Brep shape, BrepLoop loop, double tol)
    {
        int n = loop.Trims.Count;
        if (n < 12 || loop.LoopType is not (BrepLoopType.Outer or BrepLoopType.Inner)) return null;
        var points = new Point3d[n];
        var band = new HashSet<int>();
        for (int i = 0; i < n; i++)
        {
            var trim = loop.Trims[i];
            var edge = trim.Edge;
            if (edge == null || !edge.IsLinear(tol)) return null;
            points[i] = trim.IsReversed() ? edge.PointAtEnd : edge.PointAtStart;
            var adjacent = edge.AdjacentFaces().Where(k => k != loop.Face.FaceIndex).ToArray();
            if (adjacent.Length != 1 || !band.Add(adjacent[0])) return null;
            var wall = shape.Faces[adjacent[0]];
            if (wall.Loops.Count != 1 || wall.OuterLoop.Trims.Count != 4 ||
                !wall.IsPlanar(tol) || wall.OuterLoop.Trims.Any(t => t.Edge is null || !t.Edge.IsLinear(tol)))
                return null;
        }
        if (!Circle.TryFitCircleToPoints(points, out Circle circle) || !circle.IsValid ||
            circle.Radius < tol * 20) return null;
        double chord = 2 * circle.Radius * Math.Sin(Math.PI / n);
        double maxError = Math.Min(tol * 2, chord * .005);
        double area = 0;
        int sign = 0;
        for (int i = 0; i < n; i++)
        {
            var a = points[i];
            var b = points[(i+1)%n];
            if (a.DistanceTo(circle.ClosestPoint(a)) > maxError ||
                Math.Abs(a.DistanceTo(b) - chord) > maxError * 2) return null;
            var cross = Vector3d.CrossProduct(a - circle.Center, b - circle.Center);
            var oriented = cross * circle.Normal;
            if (oriented == 0 || (i != 0 && Math.Sign(oriented) != sign)) return null;
            sign = Math.Sign(oriented);
            area += Math.Abs(oriented) * .5;
        }
        return new Ring(loop, points, circle, band.OrderBy(i => i).ToArray(), area);
    }

    private static Pair? Match(Ring a, Ring b, double tol)
    {
        if (a.Loop.Face.FaceIndex == b.Loop.Face.FaceIndex || a.Loop.LoopType != b.Loop.LoopType ||
            Math.Abs(a.Circle.Radius - b.Circle.Radius) > tol) return null;
        var translation = b.Circle.Center - a.Circle.Center;
        double height = translation.Length;
        if (height <= tol * 4 || !translation.Unitize()) return null;
        double radius = (a.Circle.Radius + b.Circle.Radius) * .5;
        if (Vector3d.CrossProduct(translation, a.Circle.Normal).Length * radius > tol ||
            Vector3d.CrossProduct(translation, b.Circle.Normal).Length * radius > tol) return null;
        var plane = new Plane(a.Circle.Center, translation);
        var circle = new Circle(plane, radius);
        Vector3d move = translation * height;
        // Congruence includes angular alignment, not just radii and vertex counts.
        var axisX = a.Points[0] + move;
        int n = b.Points.Length;
        int start = Array.FindIndex(b.Points, p => p.DistanceTo(axisX) <= tol * 2);
        if (start < 0) return null;
        int step = b.Points[(start + 1) % n].DistanceTo(a.Points[1] + move) <= tol * 2 ? 1 : -1;
        var end = new Cylinder(circle, height).CircleAt(height);
        double vertexError = 0, sag = 0;
        void Observe(Ring rim, Circle target, int i)
        {
            var p = rim.Points[i];
            var mid = (p + rim.Points[(i + 1) % n]) * .5;
            vertexError = Math.Max(vertexError, p.DistanceTo(target.ClosestPoint(p)));
            sag = Math.Max(sag, mid.DistanceTo(target.ClosestPoint(mid)));
        }
        for (int i = 0; i < n; i++)
        {
            if ((a.Points[i] + move).DistanceTo(b.Points[(start + i*step + n) % n]) > tol * 2) return null;
            Observe(a, circle, i);
            Observe(b, end, i);
        }
        if (vertexError > tol) return null;
        var feature = new RoundFeature(a.Loop.LoopType == BrepLoopType.Outer, n, circle.Center,
            end.Center, radius, vertexError, sag);
        return new Pair(a, b, circle, height, feature);
    }
}
