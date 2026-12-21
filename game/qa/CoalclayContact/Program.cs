using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if (args is not [var publication, var output])
    throw new ArgumentException("Specify player publication and output file.");
static string Hash(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));
var server = Hash(typeof(GameRoom).Assembly.Location);
if (server != Hash(Path.Combine(publication, "PrismYard.Server.dll")))
    throw new InvalidDataException("Wrong server.");
var web = Path.Combine(publication, "wwwroot");
var source = new WorldCatalog(web).Get("gyumri");
var layout = source.Frontline!;
var deck = layout.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
var ramps = layout.WalkSurfaces.Where(s => s.StartY != s.EndY).OrderBy(s => s.X).ToArray();
var mesh = await BotNavigationMesh.Load(source);

// Probe a separate moving player for the profile's actual six signed angles.
// These queries keep the real actors' poses and accepted shot sequence intact.
var probe = new Player("Moving reference", "cyan");
probe.Respawn(source);
probe.SetInput(1, 0, 0);
probe.Move(1d / 60, source);
if (FirearmProfile.Accuracy(probe) != "moving") throw new InvalidDataException("Stationary probe");
var pattern = Enumerable.Range(1, 6).Select(_ =>
{
    probe.Loadout.EmitPulse(0);
    return FirearmProfile.For(19).ShotYaw(probe);
}).ToArray();

// Offsets and recorded seats always refer to the physical starts, even after swapping colors.
WorldSpawn[] Rotate(string side, int offset) => Enumerable.Range(0, 8).Select(i =>
{
    var (x, z, yaw) = source.Spawn(side, (i + offset) % 8);
    return new WorldSpawn(x, z, yaw);
}).ToArray();

var cases = new List<Trial>();
foreach (var variant in new[] { "crossing", "cold", "slow", "20Hz", "ramps", "centre", "far", "third", "react", "yard", "pottery" })
foreach (int c in Enumerable.Range(0, 8))
foreach (int a in Enumerable.Range(0, 8))
{
    if (variant != "crossing" && a != c) continue;
    foreach (int mark in variant == "centre" ? new[] { 0 } : new[] { -1, 1 })
    foreach (bool lead in new[] { true, false })
    foreach (bool swap in new[] { false, true })
        cases.Add(new Trial(variant, c, a, mark, lead, swap));
}
var rows = new object[cases.Count];
Parallel.For(0, cases.Count, new ParallelOptions { MaxDegreeOfParallelism = 3 }, i =>
    rows[i] = Run(cases[i]));
File.WriteAllText(output, JsonSerializer.Serialize(new { source.MapRevision, server, pattern,
        blocks = source.Blocks.Take(source.Blocks.Count - layout.Cover.Length).Select(b => new[] { b.X, b.Z, b.W, b.D }),
        rows },
    new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"Captured {rows.Length} occupied Coalclay openings.");

object Run(Trial trial)
{
    int hz = trial.Variant == "20Hz" ? 20 : 60;
    int retry = trial.Variant == "slow" ? 27 : hz / 4;
    var c = Rotate("cyan", trial.C);
    var a = Rotate("amber", trial.A);
    var world = new WorldDefinition(web, source.Key, source.Name, source.MapId, source.HalfSize,
        source.Blocks.SkipLast(layout.Cover.Length).ToArray(), trial.Swap ? a : c, trial.Swap ? c : a, null,
        source.WalkSurfaces.SkipLast(layout.WalkSurfaces.Length).ToArray(), source.Rooms, layout);
    if (!world.Blocks.SequenceEqual(source.Blocks) || !world.WalkSurfaces.SequenceEqual(source.WalkSurfaces))
        throw new InvalidDataException("Only spawn assignments may change.");
    var room = new GameRoom("coal", world, 5);
    var clock = Access.Clock(room);
    clock.Reset();
    var actors = new List<Actor>();
    for (int i = 0; i < 10; i++)
    {
        var p = room.TryJoin($"Seat {i}")!;
        bool cyan = (p.Team == "cyan") != trial.Swap;
        var slot = (p.Slot + (cyan ? trial.C : trial.A)) % 8;
        var seat = (cyan ? "C" : "A") + (slot + 1);
        var goal = (cyan ? trial.Mark : -trial.Mark);
        double x = trial.Variant == "ramps" ? ramps[goal < 0 ? 0 : 1].X : deck.X + goal * deck.Width / 4;
        var spawn = source.Spawn(cyan ? "cyan" : "amber", slot);
        if ((p.X, p.Z, p.Yaw) != spawn || p.Loadout.ActiveSlot != 19)
            throw new InvalidDataException("Unexpected seat or weapon.");
        var actor = new Actor(p, seat, cyan, new BotPoint(x, deck.Z));
        actor.Via = trial.Variant switch
        {
            "yard" => new BotPoint(-.08, 4.7),
            "pottery" => new BotPoint(9.8, .3),
            _ => null
        };
        actors.Add(actor);
    }
    foreach (var actor in actors)
    {
        actor.Life = actor.P.SpawnSequence;
        actor.Enemies = actors.Where(b => b.Cyan != actor.Cyan).ToArray();
        if (actor.Enemies.Length != 5 || actor.Enemies.Any(e => actor.Visible(mesh, e) &&
            world.PulseReaches(actor.P, e.P, actor.Face(e))))
            throw new InvalidDataException("Spawn contact or unbalanced room.");
        while (actor.P.Outbox.TryRead(out _)) { }
    }
    var order = actors.OrderBy(b => b.P.Slot).ThenByDescending(b => b.Cyan == trial.Lead).ToArray();
    var sides = new[] { new Side(), new Side() };
    int tick = 0;
    while (tick < hz * 12 && Access.Phase(room) == "playing" && sides.Any(s => s.Hit is null))
    {
        foreach (var b in actors)
        {
            if (b.Life != b.P.SpawnSequence)
            {
                b.Route = new BotRoute();
                b.Life = b.P.SpawnSequence;
            }
            if (b.Via is { } waypoint && BotPoint.At(b.P).Distance(waypoint) <= 1) b.Via = null;
            var goal = b.Via ?? b.Goal;
            if (b.Route.NeedsPlan(clock.Elapsed, goal))
                b.Route.Plan(mesh, BotPoint.At(b.P), goal, Actor.Empty, clock.Elapsed);
            if (b.Route.Cells.Count == 0) throw new InvalidDataException("No path.");
            b.Route.Steer(b.P, mesh, clock.Elapsed, null);
        }
        Access.Elapsed(clock) = ++tick * Stopwatch.Frequency / hz;
        room.Tick();
        bool lane = (trial.Variant != "cold" && tick == hz) || (trial.Variant == "third" && tick == 2 * hz);
        foreach (var b in actors)
        {
            var side = sides[b.Cyan ? 0 : 1];
            b.Target = null;
            if (b.Next > tick && side.Sight is not null) continue;
            double best = double.PositiveInfinity;
            foreach (var e in b.Enemies)
            {
                if (!b.Visible(mesh, e)) continue;
                side.Sight ??= tick;
                b.FirstSight ??= tick;
                if (b.Next > tick || (trial.Variant == "react" && tick < b.FirstSight + 6)) continue;
                var key = BotPoint.At(b.P).Distance(BotPoint.At(e.P)) * (trial.Variant == "far" ? -1 : 1);
                if (key >= best) continue;
                best = key;
                b.Target = e;
                b.Yaw = b.Face(e);
            }
        }
        foreach (var b in order)
        {
            var p = b.P;
            if (Access.Phase(room) != "playing") break;
            if (b.Life != p.SpawnSequence || (!lane && b.Target is null)) continue;
            if (b.Target is not null) p.SetInput(0, 0, b.Yaw);
            var seq = p.Loadout.PulseSequence;
            foreach (var e in b.Enemies) e.Health = e.P.Loadout.Hp + e.P.Loadout.Armor;
            room.Apply(p, new ClientCommand("pulse", null, null, null));
            if (p.Loadout.PulseSequence != seq + 1) throw new InvalidDataException("Cadence changed.");
            b.Next = tick + retry;
            var side = sides[b.Cyan ? 0 : 1];
            var victim = b.Enemies.SingleOrDefault(e => e.Health > e.P.Loadout.Hp + e.P.Loadout.Armor ||
                (e.Life != e.P.SpawnSequence && e.DefeatedAt != tick));
            if (victim != null)
            {
                if (victim.Life != victim.P.SpawnSequence) victim.DefeatedAt = tick;
                if (side.Hit is null)
                {
                    side.Hit = tick;
                    side.Pair = b.Seat + "-" + victim.Seat;
                }
                if (lane) throw new InvalidDataException("Initial pulse hit a player.");
            }
            if (lane || (side.Shot != null && (trial.Variant != "crossing" || side.Sight != tick))) continue;
            var target = b.Target!;
            if (target.Life != target.P.SpawnSequence) throw new InvalidDataException("Stale first target.");
            var profile = FirearmProfile.For(19);
            var yaw = profile.ShotYaw(p);
            var offset = yaw - b.Yaw;
            bool Reaches(double angle) => world.PulseReaches(p, target.P, angle);
            if (!Reaches(b.Yaw)) throw new InvalidDataException("Visible centre ray blocked.");
            int phaseMask = 0;
            for (int j = 0; j < pattern.Length; j++)
                if (Reaches(b.Yaw + pattern[j])) phaseMask |= 1 << j;
            object? blocker = null;
            if (!Reaches(yaw))
            {
                var (dx, dz) = Math.SinCos(yaw);
                if (Arena.TryTargetDistance(p, target.P, dx, dz, out var distance, out var along))
                {
                    var slope = (target.P.TorsoY - p.TorsoY) / along;
                    var obstruction = world.TracePulse(p.X, p.TorsoY, p.Z, dx, dz, slope, distance);
                    if (obstruction is { } point)
                    {
                        var id = Enumerable.Range(0, source.Blocks.Count - layout.Cover.Length)
                            .FirstOrDefault(i => Arena.PulseBlockEntry(p.X, p.Z, dx, dz, distance, source.Blocks[i]) == point.Distance, -1);
                        blocker = new { id, x = Math.Round(p.X + dx * point.Distance, 5),
                            z = Math.Round(p.Z + dz * point.Distance, 5) };
                    }
                }
            }
            if (side.Shot is not null)
            {
                side.Additional.Add(new { source = b.Seat, target = target.Seat, phaseMask, blocker,
                    spread = Reaches(yaw), reflected = Reaches(b.Yaw - offset), victim = victim?.Seat });
                continue;
            }
            side.Shot = new
            {
                source = b.Seat, target = target.Seat, tick, yawOffset = Math.Round(offset, 6),
                centred = true, phaseMask, blocker, spread = Reaches(yaw), reflected = Reaches(b.Yaw - offset),
                victim = victim?.Seat, pos = new[] { p.X, p.Z, target.P.X, target.P.Z }.Select(x => Math.Round(x, 5))
            };
        }
        foreach (var b in actors)
        {
            if (b.P.OutboxWasFull || !b.P.Grounded || !world.CanOccupy(b.P.X, b.P.Z))
                throw new InvalidDataException("Lost state or invalid footing.");
            while (b.P.Outbox.TryRead(out _)) { }
        }
    }
    return new { trial, hz, retry, tick, c = sides[0], a = sides[1] };
}

internal record Trial(string Variant, int C, int A, int Mark, bool Lead, bool Swap);
internal class Side
{
    public int? Sight { get; set; }
    public int? Hit { get; set; }
    public List<object> Additional { get; } = [];
    public string? Pair { get; set; }
    public object? Shot { get; set; }
}
internal class Actor(Player p, string seat, bool cyan, BotPoint goal)
{
    internal static readonly HashSet<int> Empty = [];
    internal Player P => p;
    internal string Seat => seat;
    internal bool Cyan => cyan;
    internal BotPoint Goal => goal;
    internal Actor[] Enemies = [];
    internal BotPoint? Via;
    internal int? FirstSight;
    internal Actor? Target;
    internal BotRoute Route = new();
    internal int Life, Health, DefeatedAt, Next;
    internal double Yaw;
    internal double Face(Actor b) => Math.Atan2(b.P.X - P.X, b.P.Z - P.Z);
    internal bool Visible(BotNavigationMesh mesh, Actor b) =>
        mesh.Visible(BotPoint.At(P), BotPoint.At(b.P), P.TorsoY, b.P.TorsoY);
}
internal static class Access
{
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "clock")]
    internal static extern ref Stopwatch Clock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "_elapsed")]
    internal static extern ref long Elapsed(Stopwatch clock);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "phase")]
    internal static extern ref string Phase(GameRoom room);
}
