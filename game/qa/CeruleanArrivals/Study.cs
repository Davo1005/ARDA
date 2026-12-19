using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    private const string StudyKey = "lisbon", StudyName = "Cerulean Lift", StudyFile = "cerulean";
    private static bool FocusPair(int cyan, int amber) => (cyan, amber) is (8,3) or (8,6);
    private const double FocusScreenX = -7.5, FocusScreenZ = -23;
    private static async Task WriteSignedReturns(string publication, string output)
    {
        await CeruleanReturn.Write(publication, output);
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get(StudyKey);
        var mesh = await BotNavigationMesh.Load(world);
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY == s.EndY && s.StartY > 0);
        var parked = Spawn(world, "amber", 2);
        var cases = new List<object>();
        foreach (bool cyanA in new[] { true, false })
        {
            var shooter = new Racer(world, deck, "cyan", 7, cyanA);
            var aimed = new Racer(world, deck, "amber", 5, !cyanA);
            var samples = new List<object>();
            for (int tick = 0; tick <= 60; tick++)
            {
                if (tick > 0)
                {
                    shooter.Move(world, mesh, deck, tick);
                    aimed.Move(world, mesh, deck, tick);
                }
                samples.Add(new
                {
                    tick, cyan = Pose(shooter.Body, "c8"), amber = Pose(aimed.Body, "a6"),
                    aimedAtA6 = BodyChord(world, shooter.Body, aimed.Body, parked),
                    aimedAtParkedA3 = Direction(world, mesh, shooter.Body, parked)
                });
            }
            cases.Add(new { cyanMark = cyanA ? "A":"B", samples });
        }
        var prefix = output[..^"-returns.json".Length];
        File.WriteAllText(prefix + "-interception.json", JsonSerializer.Serialize(new
        {
            world = world.Key, world.MapRevision, parked = Pose(parked,"a3"), cases
        }, Format) + "\n");
    }
}
