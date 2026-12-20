using PrismYard.Server;

// Rotate and reflect the same isolated tangent. The mesh receives only
// synthetic boxes. The published web root supplies the versioned renderer.
internal static class TypebarGeometry
{
    public static async Task Check(string root)
    {
        foreach (var alongX in new[] { false, true })
        foreach (var side in new[] { -1, 1 })
        {
            BotPoint Point(double distance, double cross = 0) =>
                alongX ? new(distance, cross) : new(cross, distance);
            ArenaBlock Box(int sign) => alongX
                ? new(0, sign, 1.6, 1.1, 1) : new(sign, 0, 1.1, 1.6, 1);
            Task<BotNavigationMesh> Mesh(params ArenaBlock[] blocks) =>
                BotNavigationMesh.Load(new WorldDefinition(root, "depot", "Fixture", "fixture",
                    5, blocks, [(0d, 0d)]));

            var open = await Mesh(Box(side));
            var tight = await Mesh(Box(side), Box(-side));
            foreach (var dir in new[] { -1, 1 })
            {
                var start = Point(-dir * 3);
                var end = Point(dir * 3);
                var next = Point(dir * 3, side * .4);
                if (open.ClearTangent(start, end, next, alongX) != Point(dir * 3, -side * .01))
                    throw new InvalidOperationException("Wrong side of the wall.");
                if (tight.ClearTangent(start, end, next, alongX) is not null)
                    throw new InvalidOperationException("Offset entered the opposite wall.");
                if (open.ClearTangent(Point(0), end, next, alongX) is not null ||
                    open.ClearTangent(start, Point(dir), next, alongX) is not null)
                    throw new InvalidOperationException("Offset requires room past both ends.");
                if (open.ClearTangent(Point(-dir * 3, -side * .02),
                        Point(dir * 3, -side * .02), next, alongX) is not null)
                    throw new InvalidOperationException("A clear line should keep its heading.");
            }
        }
        Console.WriteLine("Eight reflected approaches and their controls passed.");
    }
}
