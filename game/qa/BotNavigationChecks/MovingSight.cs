using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    // A contact time cannot distinguish a glance from six seconds of exposure.
    // Use the same standing bodies and aimed pulse as the paired opening suite.
    private sealed class MovingLane(WorldDefinition world, BotNavigationMesh mesh, bool cyanAtA)
    {
        private readonly WalkSurface deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        private readonly List<Racer> runners = [];

        internal void Start()
        {
            foreach (var team in new[] { "cyan", "amber" })
                for (var i = 0; i < 8; i++)
                    runners.Add(new Racer(world, deck, team, i, (team == "cyan") == cyanAtA));
        }

        internal void Advance(int tick)
        {
            if (tick > 0)
                foreach (var runner in runners) runner.Move(world, mesh, deck, tick);
        }

        internal (double X, double Z) FirstCyan => (runners[0].Body.X, runners[0].Body.Z);

        internal bool MovedFrom(MovingLane other, int seat)
        {
            var a = runners[seat].Body;
            var b = other.runners[seat].Body;
            return (a.X, a.Y, a.Z) != (b.X, b.Y, b.Z);
        }

        internal int Directions(int cyan, int amber)
        {
            var c = runners[cyan].Body;
            var a = runners[amber + 8].Body;
            return (Sight(world, mesh, c, a) ? 1 : 0) | (Sight(world, mesh, a, c) ? 2 : 0);
        }
    }

    internal static async Task CompareMovingSight(string key, string baseline, string candidate, string output)
    {
        const int ticks = 6 * Rate;
        var before = new WorldCatalog(Path.Combine(Path.GetFullPath(baseline), "wwwroot")).Get(key);
        var after = new WorldCatalog(Path.Combine(Path.GetFullPath(candidate), "wwwroot")).Get(key);
        var originalMesh = await BotNavigationMesh.Load(before);
        var revisedMesh = await BotNavigationMesh.Load(after);
        var pairs = new List<object>();
        var relocatedSamples = 0;
        int exposed = 0, screened = 0, unchangedVisible = 0, positionChanges = 0, samples = 0;
        foreach (var cyanAtA in new[] { true, false })
        {
            var oldLane = new MovingLane(before, originalMesh, cyanAtA);
            var newLane = new MovingLane(after, revisedMesh, cyanAtA);
            oldLane.Start();
            newLane.Start();
            // Only the relocated cyan racer can change its track. Still count all
            // 16 seats and test every sight ray from their actual positions.
            var relocated = key == "kiln-arcade" && oldLane.FirstCyan == (0, -16)
                && newLane.FirstCyan == (2.25, -16);
            var original = new byte[8, 8, ticks];
            var revised = new byte[8, 8, ticks];
            for (var tick = 0; tick < ticks; tick++)
            {
                oldLane.Advance(tick);
                newLane.Advance(tick);
                for (var seat = 0; seat < 16; seat++)
                {
                    if (!newLane.MovedFrom(oldLane, seat)) continue;
                    positionChanges++;
                    if (relocated && seat == 0) relocatedSamples++;
                }
                for (var i = 0; i < 8; i++)
                for (var j = 0; j < 8; j++)
                {
                    var a = original[i, j, tick] = (byte)oldLane.Directions(i, j);
                    var b = revised[i, j, tick] = (byte)newLane.Directions(i, j);
                    for (int bit = 1; bit <= 2; bit <<= 1)
                    {
                        if ((a & b & bit) != 0) unchangedVisible++;
                        else if ((a & bit) != 0) screened++;
                        else if ((b & bit) != 0) exposed++;
                        samples++;
                    }
                }
            }

            // Include even unchanged starting lines, and report each swap separately.
            for (var i = 0; i < 8; i++)
            for (var j = 0; j < 8; j++)
            {
                var range = Enumerable.Range(0, ticks);
                if (original[i,j,0] == 0 && !range.Any(t => original[i,j,t] != revised[i,j,t])) continue;
                object Summary(byte[,,] row) => new
                {
                    initialMutualTicks = range.TakeWhile(t => row[i,j,t] == 3).Count(),
                    mutualTicks = range.Count(t => row[i,j,t] == 3),
                    cyanSeesAmber = range.Count(t => (row[i,j,t] & 1) != 0),
                    amberSeesCyan = range.Count(t => (row[i,j,t] & 2) != 0)
                };
                pairs.Add(new { cyanAtA, cyan = i + 1, amber = j + 1, prior = Summary(original), current = Summary(revised) });
            }
        }
        var result = new
        {
            key, priorRevision = before.MapRevision, revision = after.MapRevision,
            serverSha256 = Hash(typeof(WorldCatalog).Assembly.Location),
            ticks, rate = Rate, samples, screened, exposed, unchangedVisible, positionChanges, relocatedSamples, pairs
        };
        var path = Path.GetFullPath(output);
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        File.WriteAllText(path, JsonSerializer.Serialize(result, new JsonSerializerOptions { WriteIndented = true }) + "\n");
        Console.WriteLine($"{key}: {samples} directional samples, {screened} screened, {exposed} exposed, {positionChanges} positions changed.");
        if (exposed != 0 || positionChanges != relocatedSamples || (relocatedSamples > 0 && screened == 0))
            throw new InvalidDataException("Unexpected track change, new exposure or ineffective spawn relocation.");
    }
}
