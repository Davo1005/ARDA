namespace PrismYard.Server;

internal sealed record WalkSurface(double X, double Z, double Width, double Depth, string Axis, double StartY, double EndY)
{
    // Some legacy meshes are solid masonry. Others are suspended floors with
    // playable space underneath, so only marked surfaces stop pulses.
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingDefault)]
    public bool BlocksPulse { get; init; }

    internal bool IsValid(double halfSize) =>
        Axis is "x" or "z" && Width > 0 && Depth > 0
        && Math.Abs(X) + Width / 2 <= halfSize && Math.Abs(Z) + Depth / 2 <= halfSize
        && double.IsFinite(StartY) && double.IsFinite(EndY) && double.IsFinite(EndY - StartY);

    internal bool Contains(double x, double z) =>
        x >= X - Width / 2 && x <= X + Width / 2 && z >= Z - Depth / 2 && z <= Z + Depth / 2;

    internal double HeightAt(double x, double z)
    {
        var fraction = Axis == "x" ? (x - X) / Width + 0.5 : (z - Z) / Depth + 0.5;
        return double.Lerp(StartY, EndY, Math.Clamp(fraction, 0, 1));
    }
}

internal sealed partial class WorldDefinition
{
    public IReadOnlyList<WalkSurface> WalkSurfaces { get; }

    public double GroundHeight(double x, double z)
    {
        // The first matching surface wins. Keep its order without allocating
        // a read-only collection enumerator for each ground sample.
        foreach (var surface in surfaceData)
        {
            if (surface.Contains(x, z))
            {
                return surface.HeightAt(x, z);
            }
        }
        return 0;
    }

    // The radius-expanded arena walls are swept first. Surface tops join freely at
    // matching edges. A vertical rise at an exposed edge acts as a ledge.
    internal double SweepGround(double start, double end, double across, bool alongX,
        double feetY, out bool crossedDrop)
    {
        var limit = SweepToEdge(start, end, across, alongX, feetY, out var dropDistance);
        crossedDrop = double.IsFinite(dropDistance);
        return limit;
    }

    internal double SweepToEdge(double start, double end, double across, bool alongX,
        double feetY, out double dropDistance)
    {
        dropDistance = double.PositiveInfinity;
        if (start == end || WalkSurfaces.Count == 0)
        {
            return end;
        }
        var direction = Math.Sign(end - start);
        var firstDrop = double.PositiveInfinity;
        foreach (var surface in surfaceData)
        {
            var perpendicular = alongX ? surface.Z : surface.X;
            var halfSpan = (alongX ? surface.Depth : surface.Width) / 2;
            if (Math.Abs(across - perpendicular) > halfSpan)
            {
                continue;
            }
            var center = alongX ? surface.X : surface.Z;
            var halfLength = (alongX ? surface.Width : surface.Depth) / 2;
            CheckEdge(center - halfLength);
            CheckEdge(center + halfLength);
        }
        if (firstDrop <= Math.Abs(end - start))
        {
            dropDistance = firstDrop;
        }
        return end;

        void CheckEdge(double edge)
        {
            var distance = direction * (edge - start);
            if (distance < 0 || distance > direction * (end - start) + Arena.PlayerRadius)
            {
                return;
            }
            var lower = Math.BitDecrement(edge);
            var upper = Math.BitIncrement(edge);
            var before = Height(direction > 0 ? lower : upper);
            var after = Height(direction > 0 ? upper : lower);
            const double tolerance = 1e-8;
            if (after > Math.Max(before, feetY) + tolerance)
            {
                var clearance = Math.Max(0, distance - Arena.PlayerRadius);
                if (clearance < direction * (end - start))
                {
                    end = start + direction * clearance;
                }
            }
            else if (before > after + tolerance)
            {
                firstDrop = Math.Min(firstDrop, distance);
            }
        }

        double Height(double position) => alongX ? GroundHeight(position, across) : GroundHeight(across, position);
    }
}
