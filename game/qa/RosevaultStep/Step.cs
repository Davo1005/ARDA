using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var pub = Path.GetFullPath(args[0]);
var world = new WorldCatalog(Path.Combine(pub, "wwwroot")).Get("yerevan");
var options = new JsonSerializerOptions(JsonSerializerDefaults.Web);
var dllHash = Hash(typeof(GameRoom).Assembly.Location);
if (dllHash != Hash(Path.Combine(pub, "PrismYard.Server.dll"))) throw new Exception("Incorrect server loaded.");
var frames = new List<object>();
var controls = new List<object>();
const int rate = 60, drivenTicks = 18, lastTick = 30;
foreach (var side in new[] { -1, 1 })
    foreach (var sc in new[] { false, true })
        foreach (var tc in new[] { false, true })
            for (int tick = 0; tick <= lastTick; tick++)
            {
                var main = Probe("c5", "a7", sc, tc, side, tick, "occupied", 0);
                if (main.Shot.Recipient != "a3" || main.Shot.Damage != 50)
                    throw new Exception("Moving fixture changed recipient");
                var variants = new Dictionary<string, Shot>();
                foreach (var fx in new[] { "held-c1", "omit-c1", "omit-a3", "duel" })
                {
                    var result = Probe("c5", "a7", sc, tc, side, tick, fx, 0).Shot;
                    if (result.Recipient != (fx is "omit-a3" or "duel" ? null : "a3"))
                        throw new Exception("Invalid control " + fx);
                    variants.Add(fx, result);
                }
                frames.Add(new
                {
                    tick,
                    timeMs = 4500 + tick * 1000d / rate,
                    side = side < 0 ? "left" : "right",
                    sh = "c5",
                    aim = "a7",
                    sc,
                    tc,
                    posture = Posture(sc, tc),
                    hit = main.Shot.Recipient,
                    camera = main.Actors.Single(a => a.Id == "c5"),
                    actors = main.Actors,
                    shot = main.Shot,
                    controls = variants
                });
            }
foreach (var (sh, aim) in new[] { ("c1", "a7"), ("c1", "a3"), ("c5", "a7"), ("c5", "a3"), ("a7", "c1"), ("a7", "c5"), ("a3", "c1"), ("a3", "c5") })
    foreach (var sc in new[] { false, true })
        foreach (var tc in new[] { false, true })
            foreach (var fx in new[] { "occupied", "duel", "omit-a3" }.Where(f => f != "omit-a3" || (sh != "a3" && aim != "a3")))
                foreach (var offset in new[] { 0d, .054 })
                {
                    var result = Probe(sh, aim, sc, tc, 0, 0, fx, offset).Shot;
                    controls.Add(new
                    {
                        sh,
                        aim,
                        sc,
                        tc,
                        posture = Posture(sc, tc),
                        fixture = fx,
                        offset,
                        shot = result
                    });
                }
File.WriteAllText(args[1], JsonSerializer.Serialize(new { release = args[2], world = "yerevan", revision = world.MapRevision, serverSha256 = dllHash, frameRateHz = rate, drivenTicks, lastTick, frames, staticControls = controls }, options));
Console.WriteLine($"{world.MapRevision}: {frames.Count} frames, five independently accepted shots per frame, {controls.Count} static controls.");

(Actor[] Actors, Shot Shot) Probe(string sh, string aim, bool sc, bool tc, int side, int tick, string fixture, double offset)
{
    var room = new GameRoom("private-step", world, 8);
    for (int i = 0; i < 16; i++)
    {
        string seat = (i % 2 == 0 ? "c" : "a") + (i / 2 + 1);
        var joined = room.TryJoin(seat, "wayfinder")!;
        if (seat != $"{joined.Team[0]}{joined.Slot + 1}")
            throw new Exception("Seat mismatch");
    }
    var roster = Access.Players(room);
    var source = roster.Single(p => p.Name == sh);
    var target = roster.Single(p => p.Name == aim);
    var c1 = roster.Single(p => p.Name == "c1");
    var spawnX = c1.X;
    var spawnZ = c1.Z;
    var spawnYaw = c1.Yaw;
    var speed = 0d;
    if (c1.Crouching || c1.Sprinting)
        throw new Exception("C1 spawned with a modified stance");
    if (fixture == "duel")
        roster.RemoveAll(p => p != source && p != target);
    if (fixture.StartsWith("omit-"))
        roster.RemoveAll(p => p.Name == fixture[5..]);
    if (tick > 0 && fixture != "held-c1" && roster.Contains(c1))
    {
        for (int i = 1; i <= tick; i++)
        {
            var prior = c1.X;
            c1.SetMovementInput(0, i <= drivenTicks ? side : 0, spawnYaw, false, false);
            c1.Move(1d / rate, world);
            speed = Math.Abs(c1.X - prior) * rate;
            if (c1.Z != spawnZ || c1.Yaw != spawnYaw || c1.WallContactSequence != 0 || !c1.Grounded || !world.CanOccupy(c1.X, c1.Z))
                throw new Exception("Unclear step");
        }
    }
    double dx = target.X - source.X, dz = target.Z - source.Z;
    var yaw = Math.Atan2(dx, dz) + Math.Atan2(offset, double.Hypot(dx, dz));
    source.SetMovementInput(0, 0, yaw, sc, false);
    target.SetMovementInput(0, 0, target.Yaw, tc, false);
    var actors = roster.Select(p => new Actor(p.Name, p.Team, p.Slot + 1, p.Model, p.X, p.Y, p.Z, p.Yaw, p.Crouching, p.Sprinting, p.Grounded, p.IsMoving, p.TorsoY, p.Loadout.ActiveSlot, p.SpawnSequence, p.Loadout.PulseSequence, p.WallContactSequence, p == c1 ? speed : 0, p == c1 ? Math.Abs(c1.X - spawnX) : 0)).ToArray();
    var pre = roster.ToDictionary(p => p, p => p.Loadout.Hp + p.Loadout.Armor);
    var seq = source.Loadout.PulseSequence;
    room.Apply(source, new ClientCommand("pulse", null, null, null));
    if (source.Loadout.PulseSequence != seq + 1)
        throw new Exception("Shot rejected");
    var hit = roster.SingleOrDefault(p => p.Loadout.Hp + p.Loadout.Armor != pre[p]);
    var damage = hit == null ? 0 : pre[hit] - hit.Loadout.Hp - hit.Loadout.Armor;
    return (actors, new(true, seq, source.Loadout.PulseSequence, hit?.Name, damage, yaw));
}
static string Posture(bool s, bool t) => (s ? "C" : "S") + (t ? "C" : "S");
static string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
internal record Actor(string Id, string Team, int Seat, string ModelId, double X, double Y, double Z, double Yaw, bool Crouching, bool Sprinting, bool Grounded, bool IsMoving, double TorsoY, int ActiveSlot, int SpawnSequence, int PulseSequence, int WallContactSequence, double WalkSpeedMps, double HorizontalTravelM);
internal record Shot(bool Accepted, int SequenceBefore, int SequenceAfter, string? Recipient, int Damage, double Yaw);
internal static class Access
{
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "players")] internal static extern ref List<Player> Players(GameRoom room);
}
