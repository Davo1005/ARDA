namespace PrismYard.Server;

internal sealed record ArenaBlock(double X, double Z, double W, double D, double H);

internal static class Arena
{
    public const double HalfSize = 15;
    public const double PlayerRadius = 0.45;
    // The two halves share the same cover and flank widths. The center lane stays open.
    public static IReadOnlyList<ArenaBlock> Blocks { get; } =
    [
        new(-6, 0, 2, 3, 3), new(6, 0, 2, 3, 3),
        new(-10.5, -5, 3, 1.5, 1.6), new(10.5, -5, 3, 1.5, 1.6),
        new(-10.5, 5, 3, 1.5, 1.6), new(10.5, 5, 3, 1.5, 1.6),
        new(-4, -11, 1.5, 2, 2.4), new(4, -11, 1.5, 2, 2.4),
        new(-4, 11, 1.5, 2, 2.4), new(4, 11, 1.5, 2, 2.4)
    ];

    public static bool CanOccupy(double x, double z) => CanOccupy(x, z, HalfSize, Blocks);

    internal static bool CanOccupy(double x, double z, double halfSize, IReadOnlyList<ArenaBlock> blocks,
        double feetY = double.NegativeInfinity)
    {
        return Math.Abs(x) <= halfSize - PlayerRadius
            && Math.Abs(z) <= halfSize - PlayerRadius
            && !blocks.Any(block => block.H > feetY && OverlapsFootprint(block, x, z));
    }

    internal static bool OverlapsFootprint(ArenaBlock block, double x, double z) =>
        InsideSpan(x, block.X, block.W) && InsideSpan(z, block.Z, block.D);

    private static bool InsideSpan(double position, double center, double size)
    {
        var clearance = size / 2 + PlayerRadius;
        return position > center - clearance && position < center + clearance;
    }

    internal static bool TouchesWall(double x, double z, WorldDefinition world, double tolerance = 0,
        double feetY = double.NegativeInfinity)
    {
        var edge = world.HalfSize - PlayerRadius - tolerance;
        if (Math.Abs(x) >= edge || Math.Abs(z) >= edge)
        {
            return true;
        }
        foreach (var block in world.Blocks)
        {
            if (world.WalkSurfaces.Count > 0 && feetY >= block.H)
            {
                continue;
            }
            var halfX = block.W / 2 + PlayerRadius + tolerance;
            var halfZ = block.D / 2 + PlayerRadius + tolerance;
            if (x >= block.X - halfX && x <= block.X + halfX && z >= block.Z - halfZ && z <= block.Z + halfZ)
            {
                return true;
            }
        }
        return false;
    }

    internal static double SweepAxis(double start, double desired, double across, bool alongX, WorldDefinition world)
    {
        var ground = alongX ? world.GroundHeight(start, across) : world.GroundHeight(across, start);
        return SweepPlayerAxis(start, desired, across, alongX, world, ground);
    }

    internal static double SweepPlayerAxis(double start, double desired, double across, bool alongX,
        WorldDefinition world, double feetY)
    {
        var limit = world.HalfSize - PlayerRadius;
        var end = Math.Clamp(desired, -limit, limit);
        if (start == end)
        {
            return end;
        }

        foreach (var block in world.SweepBlocks)
        {
            var overlaps = alongX ? InsideSpan(across, block.Z, block.D) : InsideSpan(across, block.X, block.W);
            if (!overlaps)
            {
                continue;
            }

            var center = alongX ? block.X : block.Z;
            var clearance = (alongX ? block.W : block.D) / 2 + PlayerRadius;
            if (world.WalkSurfaces.Count > 0 && feetY >= block.H)
            {
                continue;
            }
            if (end > start && start <= center - clearance)
            {
                end = Math.Min(end, center - clearance);
            }
            else if (end < start && start >= center + clearance)
            {
                end = Math.Max(end, center + clearance);
            }
        }
        return end;
    }

    public static bool PulseReaches(Player source, Player target) => PulseReaches(source, target, Blocks);

    internal static bool PulseReaches(Player source, Player target, IReadOnlyList<ArenaBlock> blocks)
    {
        var directionX = Math.Sin(source.Yaw);
        var directionZ = Math.Cos(source.Yaw);
        return TryTargetDistance(source, target, directionX, directionZ, out var distance, out _) &&
            !blocks.Any(block => PulseBlockEntry(source.X, source.Z, directionX, directionZ, distance, block).HasValue);
    }

    internal static bool TryTargetDistance(Player source, Player target, double directionX, double directionZ,
        out double distance, out double alongRay)
    {
        distance = 0;
        var offsetX = target.X - source.X;
        var offsetZ = target.Z - source.Z;
        alongRay = offsetX * directionX + offsetZ * directionZ;
        var perpendicular = offsetX * directionZ - offsetZ * directionX;
        if (Math.Abs(perpendicular) > PlayerRadius)
        {
            return false;
        }

        var halfChord = Math.Sqrt(PlayerRadius * PlayerRadius - perpendicular * perpendicular);
        if (alongRay + halfChord < 0)
        {
            return false;
        }

        distance = Math.Max(0, alongRay - halfChord);
        return true;
    }

    internal static double? PulseBlockEntry(double x, double z, double dx, double dz, double distance, ArenaBlock block)
    {
        var entry = 0d;
        var exit = distance;
        return ClipToAxis(x, dx, block.X - block.W / 2, block.X + block.W / 2, ref entry, ref exit)
            && ClipToAxis(z, dz, block.Z - block.D / 2, block.Z + block.D / 2, ref entry, ref exit) ? entry : null;
    }

    internal static bool ClipToAxis(double origin, double direction, double min, double max, ref double entry, ref double exit)
    {
        if (Math.Abs(direction) < 1e-12)
        {
            return origin >= min && origin <= max;
        }

        var first = (min - origin) / direction;
        var second = (max - origin) / direction;
        entry = Math.Max(entry, Math.Min(first, second));
        exit = Math.Min(exit, Math.Max(first, second));
        return entry <= exit;
    }
}
