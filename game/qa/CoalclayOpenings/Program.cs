using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

bool rotate = args is [_, _, "--rotate"];
if (!rotate && args.Length != 2)
    throw new ArgumentException("Specify a player publication and scratch directory.");
static string Hash(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));
var publication = args[0];
var output = args[1];
var serverSha256 = Hash(typeof(GameRoom).Assembly.Location);
if (serverSha256 != Hash(Path.Combine(publication, "PrismYard.Server.dll")))
    throw new InvalidDataException("The loaded server differs from the requested publication.");
var web = Path.Combine(publication, "wwwroot");
var source = new WorldCatalog(web).Get("gyumri");
var deck = source.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
var mesh = await BotNavigationMesh.Load(source);
WorldSpawn[] Rotated(string team, int offset) => Enumerable.Range(0, 8).Select(i => {
    var (x,z,yaw) = source.Spawn(team,(i+offset)%8);
    return new WorldSpawn(x,z,yaw);
}).ToArray();
var format = new JsonSerializerOptions(JsonSerializerDefaults.Web);
var results = new List<object>();
Directory.CreateDirectory(output);
foreach (var offset in Enumerable.Range(0, rotate ? 8 : 1))
foreach (var mixed in new[] { false, true })
foreach (var size in new[] { 8, 5 })
foreach (var hz in new[] { 60, 20 })
foreach (var tactic in new[] { "guard", "push", "wave", "rally" })
foreach (var cyanA in new[] { true, false })
foreach (var cyanLead in new[] { true, false })
{
    if (rotate && (mixed || size != 5 || hz != 60 || tactic != "push")) continue;
    string scenario = $"{size}v{size}-{hz}-{tactic}-{(cyanA ? "A" : "B")}-{(cyanLead ? "first" : "second")}";
    if (mixed) scenario += "-mixed";
    var film = !mixed && hz == 60 && size == 8 && cyanA && cyanLead;
    var world = !rotate ? source : new WorldDefinition(web,source.Key,source.Name,source.MapId,source.HalfSize,
        source.Blocks.Take(source.Blocks.Count-source.Frontline.Cover.Count()).ToArray(),
        Rotated("cyan", offset), Rotated("amber", offset),null,
        source.WalkSurfaces.Take(source.WalkSurfaces.Count-source.Frontline.WalkSurfaces.Count()).ToArray(),source.Rooms,source.Frontline);
    if (!world.Blocks.SequenceEqual(source.Blocks) || !world.WalkSurfaces.SequenceEqual(source.WalkSurfaces))
        throw new InvalidDataException("Rotation changed the geometry.");
    var room = new GameRoom("coal", world, size);
    var clock = Room.Clock(room);
    clock.Reset();
    var actors = new List<Actor>();
    for (int i = 0; i < 2 * size; i++)
    {
        var p = room.TryJoin($"Seat {i + 1}") ?? throw new InvalidOperationException("Room not occupied");
        bool cyan = p.Team == "cyan";
        var sign = cyan == cyanA ? -.25 : .25;
        var goal = new BotPoint(deck.X + (deck.Axis == "x" ? sign * deck.Width : 0),
                                deck.Z + (deck.Axis == "z" ? sign * deck.Depth : 0));
        actors.Add(new Actor(p, goal, cyan == cyanLead));
    }

    if (Room.Phase(room) != "playing" || actors.Any(a => a.P.Loadout.ActiveSlot != 19) ||
        actors.Select(a => a.Seat).Distinct().Count() != 2 * size)
        throw new InvalidDataException("Unexpected initial roster or equipment");
    foreach (var a in actors)
    {
        a.Life = a.Opening = a.P.SpawnSequence;
        a.Opponents = actors.Where(b => b.P.Team != a.P.Team).ToArray();
        if (a.Opponents.Length != size) throw new InvalidDataException("Unbalanced teams");
        foreach (var enemy in a.Opponents)
        {
            var p = a.P;
            var yaw = p.Yaw;
            p.SetInput(0, 0, a.Face(enemy));
            if (a.Visible(mesh, enemy) && world.PulseReaches(p, enemy.P))
                throw new InvalidDataException($"Exposed {a.Seat} to {enemy.Seat}");
            p.SetInput(0, 0, yaw);
        }
    }
    void Drain()
    {
        foreach (var a in actors)
        {
            if (a.P.OutboxWasFull) throw new InvalidDataException("Lost messages");
            while (a.P.Outbox.TryRead(out _)) { }
        }
    }
    var frames = new List<object>();
    void Capture(int tick)
    {
        if (!film) return;
        frames.Add(new { tick, players = actors.Select(a => a.P).Select(p => new double[] {
            p.X,p.Y,p.Z,p.Yaw,p.SpawnSequence,p.Loadout.PulseSequence,p.Loadout.Hp,p.Loadout.Armor }).ToArray() });
    }
    Drain();
    Capture(0);
    int tick = 0;
    // The 24-second window spans all clean deck arrivals. A three-point
    // round may finish sooner. Ranks exclude later respawns in either case.
    var damage = new Dictionary<string, object>();
    var scoring = new Dictionary<string, object>();
    var order = actors.OrderBy(a => a.P.Slot).ThenByDescending(a => a.Lead).ToArray();
    var released = new HashSet<string>();
    while (Room.Phase(room) == "playing" && tick < hz * 24)
    {
        foreach (var a in actors)
        {
            var p = a.P;
            if (a.Life != p.SpawnSequence)
            {
                a.Life = p.SpawnSequence;
                a.Route = new BotRoute();
            }
            if (a.Route.NeedsPlan(clock.Elapsed, a.Goal))
                a.Route.Plan(mesh, BotPoint.At(p), a.Goal, Actor.Empty, clock.Elapsed);
            if (a.Route.Cells.Count == 0) throw new InvalidDataException($"Empty plan {a.Seat}");
            a.Route.Steer(p, mesh, clock.Elapsed, null);
            a.Before = BotPoint.At(p);
        }
        Room.Elapsed(clock) = ++tick * Stopwatch.Frequency / hz;
        room.Tick();
        foreach (var a in actors)
        {
            var p = a.P;
            if (!world.CanOccupy(p.X, p.Z) || !p.Grounded) throw new InvalidDataException($"Footing {a.Seat}");
            a.Metres += a.Before.Distance(BotPoint.At(p));
            if (deck.Contains(p.X, p.Z) && Math.Abs(p.Y - deck.StartY) < 1e-7)
            {
                a.GuardLife = p.SpawnSequence;
                if (a.Opening == p.SpawnSequence) a.Arrival ??= tick;
            }
        }

        if (tactic == "wave")
            foreach (var team in new[] { "cyan", "amber" })
                if (actors.Count(a => a.P.Team == team && a.Arrival.HasValue) >= 5)
                    released.Add(team);

        // All controllers choose from the same post-movement positions. Fire in mirrored
        // order and discard commands from a life that ended earlier in the same tick.
        foreach (var a in actors)
        {
            a.Target = null;
            if (tick < hz || tick < a.Next || (tick > hz && tactic == "guard" && a.GuardLife != a.Life)) continue;
            if (tick > hz && tick < 17 * hz && tactic == "rally") continue;
            if (tick > hz && tactic == "wave" && !released.Contains(a.P.Team)) continue;
            a.Target = a.Opponents.Where(b => a.Visible(mesh, b))
                .MinBy(b => (mixed && !a.Lead ? b.P.Loadout.Hp + b.P.Loadout.Armor : 0,
                            BotPoint.At(a.P).Distance(BotPoint.At(b.P))));
            if (a.Target is not null) a.Yaw = a.Face(a.Target);
        }
        foreach (var a in order)
        {
            if (Room.Phase(room) != "playing") break;
            var p = a.P;
            if (p.SpawnSequence != a.Life || (tick != hz && a.Target is null)) continue;
            // At one second fire a single lane shot. Further shots require torso sight.
            if (a.Target is not null) p.SetInput(0, 0, a.Yaw);
            int seq = p.Loadout.PulseSequence;
            foreach (var b in a.Opponents) b.Health = b.P.Loadout.Armor + b.P.Loadout.Hp;
            room.Apply(p, new ClientCommand("pulse", null, null, null));
            a.Next = tick + (mixed && !a.Lead ? 7 * hz / 20 : hz / 4);
            if (p.Loadout.PulseSequence == seq) continue;
            a.Shots++;
            foreach (var b in a.Opponents)
            {
                bool defeated = b.P.SpawnSequence != b.Life && b.KilledAt != tick;
                var lost = defeated ? b.Health : b.Health - b.P.Loadout.Hp - b.P.Loadout.Armor;
                if (lost <= 0) continue;
                var hit = new { tick, source = a.Seat, target = b.Seat, lost };
                damage.TryAdd(p.Team, hit);
                if (!defeated) continue;
                b.KilledAt = tick;
                b.Death ??= tick;
                scoring.TryAdd(p.Team, hit);
            }
        }
        Drain();
        Capture(tick);
    }
    if (actors.Any(a => a.Metres < 1 || a.Shots == 0) || damage.Count == 0)
        throw new InvalidDataException($"Inactive seat or no combat in {scenario}");
    object Team(string team, int score)
    {
        var side = actors.Where(a => a.P.Team == team).OrderBy(a => a.P.Slot).ToArray();
        var times = side.Where(a => a.Arrival.HasValue).Select(a => a.Arrival).Order().ToArray();
        if (score != actors.Where(a => a.P.Team != team).Sum(a => a.P.SpawnSequence - a.Opening) ||
            (score > 0) != scoring.ContainsKey(team)) throw new InvalidDataException("Scoring mismatch");
        return new {
            score, firstDamage = damage.GetValueOrDefault(team), firstScore = scoring.GetValueOrDefault(team),
            arrivals = new[] { 1, 3, 5 }.Select(rank => times.ElementAtOrDefault(rank - 1)),
            seats = side.Select(a => new { a.Seat, a.Arrival, a.Death, a.Shots, metres = Math.Round(a.Metres, 3) })
        };
    }
    if (film)
    {
        var tape = new { hz, world = world.Key, world.MapRevision, serverSha256, scenario,
            actors = actors.Select(a => new { a.Seat, a.P.Team, a.P.Model, slot = 19 }), frames };
        File.WriteAllText(Path.Combine(output, tactic == "guard" ? "camera.json" : tactic + ".json"), JsonSerializer.Serialize(tape, format));
    }
    var cyanResult = Team("cyan", Room.Cyan(room));
    var amberResult = Team("amber", Room.Amber(room));
    var phase = Room.Phase(room);
    if (rotate)
        results.Add(new { offset, scenario, size, hz, tactic, cyanA, cyanLead, mixed, tick, phase,
            cyan = cyanResult, amber = amberResult });
    else
        results.Add(new { scenario, size, hz, tactic, cyanA, cyanLead, mixed, tick, phase,
            cyan = cyanResult, amber = amberResult });
    Console.WriteLine($"{scenario} {tick} ticks, {Room.Cyan(room)}-{Room.Amber(room)}");
}
File.WriteAllText(Path.Combine(output, "rooms.json"),
    JsonSerializer.Serialize(new { source.MapRevision, serverSha256, results }, format));

internal sealed class Actor(Player player, BotPoint goal, bool lead)
{
    internal static readonly HashSet<int> Empty = [];
    internal Player P => player;
    internal BotPoint Goal => goal;
    internal bool Lead => lead;
    internal string Seat => (P.Team == "cyan" ? "C" : "A") + (P.Slot + 1);
    internal BotRoute Route = new();
    internal BotPoint Before;
    internal Actor[] Opponents = [];
    internal Actor? Target;
    internal int Life, Opening, GuardLife, Health, Next, Shots, KilledAt;
    internal int? Arrival, Death;
    internal double Metres, Yaw;
    internal double Face(Actor b) => Math.Atan2(b.P.X - P.X, b.P.Z - P.Z);
    internal bool Visible(BotNavigationMesh mesh, Actor b) =>
        mesh.Visible(BotPoint.At(P), BotPoint.At(b.P), P.TorsoY, b.P.TorsoY);
}

internal static class Room
{
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "clock")]
    internal static extern ref Stopwatch Clock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "_elapsed")]
    internal static extern ref long Elapsed(Stopwatch clock);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "phase")]
    internal static extern ref string Phase(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "cyanScore")]
    internal static extern ref int Cyan(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "amberScore")]
    internal static extern ref int Amber(GameRoom room);
}
