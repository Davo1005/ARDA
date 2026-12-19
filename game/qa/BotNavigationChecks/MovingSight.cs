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

    internal enum Starts { Fixed, Boarding, Courier, Dock, Tuner, Winch, Boom }

    internal static async Task CompareMovingSight(string key, string baseline, string candidate, string output, Starts starts = Starts.Fixed)
    {
        const int ticks = 6 * Rate;
        var before = new WorldCatalog(Path.Combine(Path.GetFullPath(baseline), "wwwroot")).Get(key);
        var after = new WorldCatalog(Path.Combine(Path.GetFullPath(candidate), "wwwroot")).Get(key);
        var originalMesh = await BotNavigationMesh.Load(before);
        var revisedMesh = await BotNavigationMesh.Load(after);
        bool SignedSeat(int index) => starts switch {
            Starts.Courier or Starts.Tuner or Starts.Winch => index == 0,
            Starts.Boarding => index % 8 is 0 or 7,
            Starts.Dock => index is 0 or 8,
            Starts.Boom => index is 6 or 12,
            _ => false
        };
        var compareStarts = starts != Starts.Fixed;
        if (compareStarts)
        {
            var expected = starts switch {
                Starts.Boom => "stockholm", Starts.Winch => "opal-viaduct",
                Starts.Tuner => "rio-de-janeiro", Starts.Dock => "harbor", Starts.Courier => "tokyo", Starts.Boarding => "depot",
                _ => throw new ArgumentOutOfRangeException(nameof(starts))
            };
            if (key != expected || !before.Blocks.SequenceEqual(after.Blocks) ||
                !before.WalkSurfaces.SequenceEqual(after.WalkSurfaces))
                throw new InvalidDataException("Relocated starts require the same cover and crossing.");
            for (var seat = 0; seat < 16; seat++)
            {
                var team = seat < 8 ? "cyan" : "amber";
                var a = before.Spawn(team, seat % 8);
                var b = after.Spawn(team, seat % 8);
                var valid = !SignedSeat(seat) ? a == b : starts switch {
                    Starts.Boom when seat == 6 => a == (-12, -19, 0) && b == (-12, -19.5, 0),
                    Starts.Boom => a == (10, -14, 0) && b == (10.5, -13, 0),
                    Starts.Winch => a == (0, -20, 0) && b == (-5, -19.25, 0),
                    Starts.Tuner => a == (1, -14, 0) && b == (5.25, -13.5, 0),
                    Starts.Courier => a == (0, -19, 0) && b == (3.6, -18.4, 0),
                    Starts.Boarding => a.X == 0 && b == (2.15, a.Z, a.Yaw),
                    Starts.Dock when seat == 0 => a == (0, -8, 0) && b == (-2.35, -7.2, 0),
                    Starts.Dock => a == (0, 8, Math.PI) && b == (-4.5, 5.6, Math.PI),
                    _ => false
                };
                if (!valid) throw new InvalidDataException($"Unexpected start for {team} seat {seat % 8 + 1}.");
            }
        }
        var openingChecks = new List<bool>();
        var pairs = new List<object>();
        var relocatedSamples = 0;
        int exposed = 0, screened = 0, unchangedVisible = 0, positionChanges = 0, samples = 0;
        foreach (var cyanAtA in new[] { true, false })
        {
            var oldLane = new MovingLane(before, originalMesh, cyanAtA);
            var newLane = new MovingLane(after, revisedMesh, cyanAtA);
            oldLane.Start();
            newLane.Start();
            // Count all 16 seats and test every ray from actual positions.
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
                    if ((relocated && seat == 0) || SignedSeat(seat)) relocatedSamples++;
                }
                for (var i = 0; i < 8; i++)
                for (var j = 0; j < 8; j++)
                {
                    var a = original[i, j, tick] = (byte)oldLane.Directions(i, j);
                    var b = revised[i, j, tick] = (byte)newLane.Directions(i, j);
                    if (compareStarts)
                    {
                        var open = starts != Starts.Boom && SignedSeat(i) && (j == 0 || ((starts is Starts.Courier or Starts.Boarding) && j == 7));
                        if (tick == 0 && (b != 0 || a != (open ? 3 : 0)))
                            throw new InvalidDataException("Unexpected original or remaining open pair.");
                        if (starts == Starts.Boom && tick < Rate && b != 0)
                            throw new InvalidDataException("Ferry runners saw an opponent in the opening second.");
                        if (starts == Starts.Dock && tick < Rate && i == 0 && j == 0 && b != 0)
                            throw new InvalidDataException("Pier leads saw each other in the opening second.");
                        if ((starts is Starts.Courier or Starts.Tuner or Starts.Winch) && tick < Rate && i == 0 && b != 0)
                            throw new InvalidDataException("Cyan lead left cover during the first second.");
                        if (!SignedSeat(i) && !SignedSeat(j + 8) && a != b)
                            throw new InvalidDataException("Unmoved pair changed its sightline.");
                    }
                    for (int bit = 1; bit <= 2; bit <<= 1)
                    {
                        if ((a & b & bit) != 0) unchangedVisible++;
                        else if ((a & bit) != 0) screened++;
                        else if ((b & bit) != 0) exposed++;
                        samples++;
                    }
                }
            }

            if (compareStarts && starts != Starts.Boom)
            {
                foreach (var end in new[] { Rate, ticks })
                {
                    int Visible(byte[,,] rays)
                    {
                        var count = 0;
                        for (var i = 0; i < 8; i++)
                        for (var j = 0; j < 8; j++)
                        for (var tick = 0; tick < end; tick++)
                            count += rays[i, j, tick] switch { 0 => 0, 3 => 2, _ => 1 };
                        return count;
                    }
                    openingChecks.Add(Visible(revised) < Visible(original));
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
        if (compareStarts)
        {
            // The ferry starts were already screened. Measure later tradeoffs separately
            // from preserving the opening second and all fourteen unchanged tracks.
            if (starts == Starts.Boom)
            {
                if (positionChanges != relocatedSamples || relocatedSamples == 0)
                    throw new InvalidDataException("The wrong ferry tracks moved.");
                return;
            }
            // Different routes can have sight at different times. Require less
            // total exposure in both assignments and during the opening second.
            if (positionChanges != relocatedSamples || relocatedSamples == 0 ||
                !openingChecks.All(t => t) || screened <= exposed)
                throw new InvalidDataException("Relocation shifted an unsigned track or failed to reduce exposure.");
            return;
        }
        if (exposed != 0 || positionChanges != relocatedSamples || (relocatedSamples > 0 && screened == 0))
            throw new InvalidDataException("Unexpected track change, new exposure or ineffective spawn relocation.");
    }
}
