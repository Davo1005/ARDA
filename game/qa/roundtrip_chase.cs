using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if (args is not [var publication, var pursuitFile, var output])
    throw new ArgumentException("Specify publication, Rimshift output and destination.");
using var pursuit = JsonDocument.Parse(File.ReadAllBytes(pursuitFile));
var assembly = Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(typeof(GameRoom).Assembly.Location)));
if (assembly != pursuit.RootElement.GetProperty("assembly").GetString())
    throw new InvalidDataException("Rimshift and diagnostic loaded different servers.");
var catalog = new WorldCatalog(Path.Combine(publication, "wwwroot"));
var rows = new List<object>();
var rooms = new List<object>();
// Replay affected seats only. The independent Rimshift input spans all 384.
var affected = pursuit.RootElement.GetProperty("runs").EnumerateArray()
    .Where(row => row.GetProperty("contacts").GetInt32() > 0)
    .GroupBy(row => row.GetProperty("world").GetString()!).ToArray();
foreach (var world in catalog.Worlds)
{
    var group = affected.FirstOrDefault(g => g.Key == world.Key);
    var mesh = await BotNavigationMesh.Load(world);
    var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY == s.EndY);
    var centre = new BotPoint(deck.X, deck.Z);
    foreach (int hz in new[] { 20, 60 })
    {
        if (group == null && hz != 20) continue;
        rooms.Add(Rooms.Run(world, GameRoom.ClassicMode, hz));
        if (group == null) continue;
        if (world.Key == "opal-viaduct") rooms.Add(Rooms.Run(world, GameRoom.RelayMode, hz));
        foreach (var row in group)
        {
            var team = row.GetProperty("team").GetString()!;
            var slot = row.GetProperty("slot").GetInt32();
            var runner = new Player("Runner", team == "cyan" ? "amber" : "cyan", slot: slot);
            var chaser = new Player("Pursuit", team, slot: slot);
            runner.Respawn(world);
            chaser.Respawn(world);
            var route = new BotRoute();
            var follow = new BotRoute();
            var busy = new HashSet<int>();
            var trace = new List<Step>();
            int tick = 0, plans = 0;
            for (; tick < 60 * hz; tick++)
            {
                var now = TimeSpan.FromSeconds((double)tick / hz);
                bool Move(Player p, BotRoute path, BotPoint goal)
                {
                    bool plan = path.NeedsPlan(now, goal);
                    if (plan) path.Plan(mesh, BotPoint.At(p), goal, busy, now);
                    path.Steer(p, mesh, now, null);
                    p.Move(1d / hz, world);
                    if (!p.Grounded || !world.CanOccupy(p.X, p.Z) || path.Cells.Count == 0)
                        throw new InvalidDataException("Invalid pursuit step");
                    return plan;
                }
                Move(runner, route, centre);
                var before = BotPoint.At(chaser);
                var speed = chaser.WalkVelocity;
                var contacts = chaser.WallContactSequence;
                bool planned = Move(chaser, follow, BotPoint.At(runner));
                if (planned) plans++;
                var waypoint = follow.Arrived ? BotPoint.At(chaser) : mesh.Point(follow.Cells[follow.Cursor]);
                trace.Add(new Step(before, BotPoint.At(chaser), speed, waypoint, planned,
                    contacts != chaser.WallContactSequence,
                    Arena.TouchesWall(chaser.X, chaser.Z, world, 1e-9, chaser.Y) ? Hit.Block(world, chaser) : -1));
                if (route.Arrived && follow.Arrived && !follow.NeedsPlan(now, BotPoint.At(runner))) break;
            }
            if (tick >= hz * 60 || (hz == 60 && (tick != row.GetProperty("tick").GetInt32() ||
                plans != row.GetProperty("calls").GetInt32() ||
                chaser.WallContactSequence != row.GetProperty("contacts").GetInt32())))
                throw new InvalidDataException("Pursuit did not reproduce or reach its destination");
            // Continuous contact, speed and displacement measure different outcomes.
            var contactsInRun = new List<object>();
            for (int i = 0; i < trace.Count; i++)
            {
                var t = trace[i];
                if (!t.Contact) continue;
                if (t.Block < 0) throw new InvalidDataException("Unidentified wall");
                var block = world.Blocks[t.Block];
                int clear = trace.FindIndex(i + 1, v => v.Block != t.Block);
                int progress = trace.FindIndex(i + 1, v => v.End.Distance(t.End) >= .1);
                int replan = trace.FindIndex(i + 1, v => v.Plan);
                if (clear < 0 || progress < 0) throw new InvalidDataException("No recovery");
                int slow = trace.Skip(i + 1).TakeWhile(v => v.Start.Distance(v.End) * hz < .25).Count();
                contactsInRun.Add(new
                {
                    tick = i, index = t.Block, x = t.End.X, z = t.End.Z, vx = t.Velocity.X, vz = t.Velocity.Z,
                    goalX = t.Waypoint.X, goalZ = t.Waypoint.Z, block,
                    touching = clear - i, slow, progress = progress - i, replan
                });
            }
            rows.Add(new { world = world.Key, world.MapRevision, seat = Hit.Label(chaser), hz, plans, tick,
                gap = BotPoint.At(chaser).Distance(BotPoint.At(runner)), contacts = contactsInRun });
        }
    }
}
File.WriteAllText(output, JsonSerializer.Serialize(new { assembly, rows, rooms },
    new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true }));

internal record Step(BotPoint Start, BotPoint End, (double X, double Z) Velocity, BotPoint Waypoint,
    bool Plan, bool Contact, int Block);

internal static class Rooms
{
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "clock")]
    private static extern ref Stopwatch Clock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "_elapsed")]
    private static extern ref long Elapsed(Stopwatch clock);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "consoleBots")]
    private static extern ref HashSet<Player> Bots(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "phase")]
    private static extern ref string Phase(GameRoom room);

    private record Frame(BotPoint Point, int Spawn, int Shots, int Contacts, int Block);

    internal static object Run(WorldDefinition world, string mode, int hz)
    {
        var room = new GameRoom("roundtrip", world, 8, mode: mode);
        var clock = Clock(room);
        clock.Reset();
        var host = room.TryJoin("Observer")!;
        room.Apply(host, new("console", null, null, null, Command: "bot add 15"));
        var bots = Bots(room).OrderBy(Hit.Label).ToArray();
        if (bots.Length != 15 || Phase(room) != "playing") throw new InvalidDataException("Missing bots");

        // Keep controller, opponent choice, ally reservations, reload and damage processing live.
        var history = bots.ToDictionary(p => p, _ => new List<Frame>());
        void Record(Player p)
        {
            if (!world.CanOccupy(p.X, p.Z)) throw new InvalidDataException("Invalid room position");
            int block = p.WallContactSequence == 0 ? -1 : Hit.Block(world, p);
            history[p].Add(new Frame(BotPoint.At(p), p.SpawnSequence,
                p.Loadout.PulseSequence, p.WallContactSequence, block));
        }
        foreach (var bot in bots) Record(bot);
        int ticks = 0;
        while (ticks < 90 * hz && Phase(room) == "playing")
        {
            Elapsed(clock) = ++ticks * Stopwatch.Frequency / hz;
            room.Tick();
            while (host.Outbox.TryRead(out _)) { }
            foreach (var bot in bots) Record(bot);
        }
        if (Phase(room) != "finished" || host.OutboxWasFull)
            throw new InvalidDataException("Unfinished round or dropped state");

        var events = new List<object>();
        foreach (var bot in bots)
        {
            var frames = history[bot];
            for (int i = 1; i <= ticks; i++)
            {
                var f = frames[i];
                if (frames[i - 1].Contacts == f.Contacts) continue;
                int progress = frames.FindIndex(i + 1, next => next.Point.Distance(f.Point) >= .1);
                if (f.Block < 0 || progress < 0 || frames[progress].Spawn != f.Spawn)
                    throw new InvalidDataException($"No movement after contact at {world.Key}/{Hit.Label(bot)}/{i}");
                int clear = frames.FindIndex(i + 1, next => next.Block != f.Block);
                events.Add(new
                {
                    seat = Hit.Label(bot), tick = i, index = f.Block, x = f.Point.X, z = f.Point.Z,
                    progress = progress - i, touching = clear < 0 ? (int?)null : clear - i,
                    shotsUntilProgress = frames[progress].Shots - f.Shots
                });
            }
        }
        return new { world = world.Key, mode, hz, ticks, shots = bots.Sum(p => p.Loadout.PulseSequence), events };
    }
}

internal static class Hit
{
    internal static string Label(Player p) => (p.Team == "cyan" ? "C" : "A") + (p.Slot + 1);

    internal static int Block(WorldDefinition world, Player p)
    {
        for (int i = 0; i < world.Blocks.Count; i++)
        {
            var b = world.Blocks[i];
            if (b.H <= p.Y) continue;
            if (Math.Abs(b.X - p.X) <= b.W / 2 + Arena.PlayerRadius + 1e-8 &&
                Math.Abs(b.Z - p.Z) <= b.D / 2 + Arena.PlayerRadius + 1e-8) return i;
        }
        return -1;
    }
}
