using System.IO.Compression;
using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    // Keep the original first-arrival ledgers intact. Extend each moving path as far as
    // its slowest opponent, then replay with each player held on the first deck tick.
    internal static async Task RelayCapture(string pub, string prefix, string release, bool panels = false)
    {
        string serverSha256 = Hash(typeof(Player).Assembly.Location);
        if (serverSha256 != Hash(Path.Combine(pub, "PrismYard.Server.dll")))
            throw new InvalidDataException("Wrong assembly for the relay");
        var world = new WorldCatalog(Path.Combine(pub, "wwwroot")).Get("yerevan");
        var mesh = await BotNavigationMesh.Load(world);
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        var assignments = new List<object>();
        var movingPanels = new List<object>();
        var heldPanels = new List<object>();
        var damage = new List<object>();
        var bystander = Spawn(world, "amber", 6);
        static bool CheckShot(int c, int a, int tick) => (c, a) switch
        {
            (2, 8) => tick is >= 276 and <= 295,
            (1, 4) => tick is >= 129 and <= 131,
            (5, 3) => tick is >= 108 and <= 110,
            (1, 2) => tick is >= 106 and <= 109,
            (3, 5) => tick is >= 30 and <= 32,
            (3, 6) => tick is >= 34 and <= 36,
            (1 or 5, 7) => tick is 0 or 1,
            _ => false
        };
        var trials = new List<object>();
        var tracks = new Dictionary<string, List<double[]>>();

        void Record(string name, Player player, int tick)
        {
            if (!tracks.TryGetValue(name, out var rows)) tracks.Add(name, rows = []);
            double[] pose = [player.X, player.Y, player.Z, player.TorsoY];
            if (tick == rows.Count) rows.Add(pose);
            else if (!rows[tick].SequenceEqual(pose)) throw new InvalidDataException($"Different path on {name} tick {tick}");
        }
        foreach (bool cyanA in new[] { true, false })
        for (int c = 1; c <= 8; c++)
        for (int a = 1; a <= 8; a++)
        {
            string cyanMark = cyanA ? "A" : "B", amberMark = cyanA ? "B" : "A";
            var samples = new List<object>();
            var live = new List<int[]>();
            var held = new List<int[]>();
            bool focus = (c, a) is (3, 1) or (5, 3) or (1, 3);
            foreach (bool hold in new[] { false, true })
            {
                var left = new Racer(world, deck, "cyan", c - 1, cyanA);
                var right = new Racer(world, deck, "amber", a - 1, !cyanA);
                bool panel = panels && (hold ? (c, a) == (2, 8) :
                    (c, a) is (2, 8) or (5, 3) or (1, 4) or (1, 2) or (3, 5) or (3, 6) or (1, 7) or (5, 7));
                var frames = new List<object>();
                var tape = new List<(Motion C, Motion A)>();
                object? frozen = null;
                for (int tick = 0; ; tick++)
                {
                    if (tick > Rate * 90) throw new InvalidDataException("Relay race timeout");
                    if (tick > 0)
                    {
                        if (!hold || left.Entered is null) left.Move(world, mesh, deck, tick);
                        if (!hold || right.Entered is null) right.Move(world, mesh, deck, tick);
                    }
                    var cyan = left.Body;
                    var amber = right.Body;
                    if (panel && tick <= 300)
                    {
                        if (tick > 0) tape.Add((Motion.Capture(cyan), Motion.Capture(amber)));
                        if (CheckShot(c, a, tick))
                        {
                            int? freeze = hold ? left.Entered : null;
                            damage.Add(new { c, a, mark = cyanMark, hold, tick,
                                amber7 = c == 2 && a == 8 ? BodyChord(world, cyan, amber, bystander) : null,
                                duel = SampleRoom(world, cyan, amber, tape, "duel", freeze),
                                full = SampleRoom(world, cyan, amber, tape, "occupied", freeze) });
                        }
                        object cp = Pose(cyan, $"c{c}");
                        // Hold the entry pose, including its travel yaw. Sight() aims separately.
                        if (hold && left.Entered.HasValue) cp = frozen ??= cp;
                        frames.Add(new { tick, seconds = tick / (double)Rate, cyan = cp,
                            amber = Pose(amber, $"a{a}"), cyanToAmber = Direction(world, mesh, cyan, amber),
                            amberToCyan = Direction(world, mesh, amber, cyan) });
                    }
                    if (!hold)
                    {
                        Record($"c{c}-{cyanMark}", cyan, tick);
                        Record($"a{a}-{amberMark}", amber, tick);
                        if (focus && tick <= 170)
                            samples.Add(new { tick, seconds = tick / (double)Rate, cyan = Pose(cyan, $"c{c}"),
                                amber = Pose(amber, $"a{a}"), cyanToAmber = Direction(world, mesh, cyan, amber),
                                amberToCyan = Direction(world, mesh, amber, cyan) });
                    }
                    bool clear = Sight(world, mesh, cyan, amber);
                    if (clear != Sight(world, mesh, amber, cyan))
                        throw new InvalidDataException("Unexpected directional difference");
                    if (clear) IncludeTick(hold ? held : live, tick);
                    if (left.Entered.HasValue && right.Entered.HasValue) break;
                }
                if (panel)
                {
                    var windows = hold ? held : live;
                    (hold ? heldPanels : movingPanels).Add(new { cyanMark, amberMark, pair = $"c{c}-a{a}",
                        cyanSeat = c, amberSeat = a, samples = frames, first = windows[0][0],
                        cyanWindows = windows, amberWindows = windows });
                }
            }
            trials.Add(new { cyan = c, amber = a, cyanMark, amberMark, moving = live, held });
            if (focus) assignments.Add(new { cyanMark, amberMark, pair = $"c{c}-a{a}", cyanSeat = c, amberSeat = a,
                samples, first = live[0][0], cyanWindows = live, amberWindows = live });
        }
        File.WriteAllText(prefix + "-rosevault-relay.json", JsonSerializer.Serialize(new {
            release, world = world.Key, world.MapRevision, serverSha256, tickRate = Rate, assignments }, Format));
        if (panels)
            foreach (var (file, rows) in new[] {
                ("panels", movingPanels), ("panels-held", heldPanels), ("panel-damage", damage) })
                File.WriteAllText(prefix + $"-rosevault-{file}.json", JsonSerializer.Serialize(new {
                    release, world = world.Key, world.MapRevision, serverSha256, tickRate = Rate, assignments = rows }, Format));
        using var zip = new GZipStream(File.Create(prefix + "-rosevault-extended.json.gz"), CompressionLevel.Optimal);
        JsonSerializer.Serialize(zip, new { release, world.MapRevision, serverSha256, tracks, trials }, Format);
    }
}
