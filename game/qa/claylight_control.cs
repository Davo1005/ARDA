using System.Text.Json;
using PrismYard.Server;

if (args.Length != 2) throw new ArgumentException("Pass the publication and a scratch JSON path.");
await OpeningRaces.MeasurePresence(Path.GetFullPath(args[0]), args[1]);

internal static partial class OpeningRaces
{
    internal static async Task MeasurePresence(string folder, string output)
    {
        var server = Hash(Path.Combine(folder, "PrismYard.Server.dll"));
        if (Hash(typeof(Player).Assembly.Location) != server)
            throw new InvalidDataException("Mixed server builds.");
        var catalog = new WorldCatalog(Path.Combine(folder, "wwwroot"));
        var sectors = new List<object>();
        foreach (var (key, name) in SectorsFor("openings"))
        {
            var world = catalog.Get(key);
            if (ZoneCatalog.ForWorld(key) != null) throw new InvalidDataException("Review scoring support.");
            try
            {
                _ = new GameRoom("deck-test", world, 1, mode: GameRoom.ZoneControlMode);
                throw new InvalidDataException("This sector now accepts Zone Control.");
            }
            catch (GameSeatException) { }

            // Run the original unextended measurement separately against the same assembly.
            var reference = MeasureSector(world, name);
            var mesh = await BotNavigationMesh.Load(world);
            var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
            bool OnDeck(Player p) => p.Grounded && deck.Contains(p.X, p.Z) &&
                                     Math.Abs(p.Y - deck.StartY) < 1e-7;
            var races = new List<object>();
            foreach (var cyanA in new[] { true, false })
            for (int c = 0; c < 8; c++)
            for (int a = 0; a < 8; a++)
            {
                var cyan = new Racer(world, deck, "cyan", c, cyanA);
                var amber = new Racer(world, deck, "amber", a, !cyanA);
                int? contact = null;
                var intervals = new List<char>(Rate*5);
                int overlaps = 0, bothOverlaps = 0;
                for (int tick = 0; tick <= 95 * Rate; tick++)
                {
                    if (tick > 0)
                    {
                        cyan.Move(world, mesh, deck, tick);
                        amber.Move(world, mesh, deck, tick);
                    }
                    // The original sight probe mutates facing. Stop probing once
                    // both have entered, just as the original paired race stops.
                    var bothEntered = cyan.Entered.HasValue && amber.Entered.HasValue;
                    if (contact == null && (!bothEntered || Math.Max(cyan.Entered!.Value, amber.Entered!.Value) == tick)
                        && (Sight(world, mesh, cyan.Body, amber.Body) || Sight(world, mesh, amber.Body, cyan.Body)))
                        contact = tick;

                    if (intervals.Count < 5 * Rate && (cyan.Entered.HasValue || amber.Entered.HasValue))
                    {
                        var left = OnDeck(cyan.Body);
                        var right = OnDeck(amber.Body);
                        intervals.Add(left ? (right ? 'X' : 'C') : (right ? 'A' : '-'));
                        if (BotPoint.At(cyan.Body).Distance(BotPoint.At(amber.Body)) < 2 * Arena.PlayerRadius)
                        {
                            overlaps++;
                            if (left && right) bothOverlaps++;
                        }
                    }
                    if (intervals.Count == 5 * Rate && bothEntered) break;
                }
                if (intervals.Count != 5*Rate || cyan.Entered is null || amber.Entered is null)
                    throw new InvalidDataException("Incomplete occupancy trace.");
                races.Add(new { mark = cyanA ? "A" : "B", cyanSeat = c+1, amberSeat = a+1, contact,
                    cyanTick = cyan.Entered, amberTick = amber.Entered, trace = new string(intervals.ToArray()),
                    overlaps, bothOverlaps });
            }
            sectors.Add(new { name, reference, races });
        }
        var record = new { server, rate = Rate, sectors, dock = await DockSix(catalog.Get("harbor")),
            clock = ClockChecks(catalog.Get("opal-viaduct")) };
        File.WriteAllText(output, JsonSerializer.Serialize(record, new JsonSerializerOptions(JsonSerializerDefaults.Web)));
    }

    private static async Task<object> DockSix(WorldDefinition world)
    {
        var mesh = await BotNavigationMesh.Load(world);
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        var tracks = new Dictionary<string, List<object>>();
        foreach (var team in new[] {"cyan", "amber"})
        foreach (var markA in new[] {true, false})
        {
            var racer = new Racer(world, deck, team, 5, markA);
            var actor = racer.Body;
            var trace = new List<object>();
            for (int tick = 0; tick <= 90 * Rate; tick++)
            {
                if (tick > 0) racer.Move(world, mesh, deck, tick);
                trace.Add(new {tick, actor.X, actor.Y, actor.Z, actor.Yaw, racer.Route.Cursor,
                    actor.WallContactSequence, metres = racer.MetresWalked});
                if (racer.Entered.HasValue) break;
            }
            tracks[$"{team[0]}6-{(markA ? "A" : "B")}"] = trace;
        }
        return tracks;
    }

    private static object ClockChecks(WorldDefinition world)
    {
        _ = new GameRoom("clock-test", world, 1, mode: GameRoom.ZoneControlMode);
        var zone = ZoneCatalog.ForWorld(world.Key)!;
        if (!zone.Contains(zone.X + zone.Radius, zone.Z) || zone.Contains(zone.X + zone.Radius + .001, zone.Z))
            throw new InvalidDataException("Zone boundary changed.");
        var cases = new List<object>();
        foreach (string team in new[] { "cyan", "amber" })
        foreach (int interruptMs in new[] {999, 1000, 1001})
        {
            static TimeSpan At(int ms) => TimeSpan.FromMilliseconds(ms);
            var hold = new ZoneHoldClock();
            hold.Reset(TimeSpan.Zero);
            hold.ObserveOwner(team, TimeSpan.Zero);
            int earnedAtContest = hold.Advance(null, At(interruptMs));
            int earnedDuringContest = hold.Advance(team, At(interruptMs + 1100));
            int after999 = hold.Advance(team, At(interruptMs + 2099));
            int after1000 = hold.Advance(team, At(interruptMs + 2100));
            if (earnedAtContest != interruptMs/1000 || earnedDuringContest != 0 || after999 != 0 || after1000 != 1)
                throw new InvalidDataException("Incorrect scoring boundary.");
            cases.Add(new {team, interruptMs, earnedAtContest, earnedDuringContest, after999, after1000});
        }
        return new { world = "Opal Viaduct", zone.Radius, cases };
    }
}
