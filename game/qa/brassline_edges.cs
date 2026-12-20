// Replay the archived headings with the published assembly. One room per step,
// so neither a previous pulse nor its push can affect a later walking sample.
using System.Runtime.CompilerServices;
using System.Text.Json;
using PrismYard.Server;

var options = new JsonSerializerOptions(JsonSerializerDefaults.Web);
var server = RoomDamageReplay.ServerHash(args[0]);
var fixtures = JsonSerializer.Deserialize<Dictionary<string, Fixture>>(File.ReadAllBytes(args[1]), options)!;
var worlds = new WorldCatalog(Path.Combine(args[0], "wwwroot"));
var offsets = Enumerable.Range(-8, 17).Select(i => i * .054)
    .Concat(Enumerable.Range(-45, 91).Where(i => i != 0).Select(i => i * .01))
    .Concat([-.44999, .44999]).ToArray();
var rows = new Dictionary<string, object>();
var sweeps = new Dictionary<string, string>();
var maps = new Dictionary<string, string>();
foreach (var (name, test) in fixtures)
{
    var world = worlds.Get(test.World);
    maps[test.World] = world.MapRevision;
    string enemy = test.Team == "amber" ? "a1" : "c1", seat = enemy == "c1" ? "a1" : "c1";
    var legacy = world.Blocks.Count - (world.Frontline?.Cover.Length ?? 0);
    var bearing = Math.Atan2(test.Target[0] - test.Observer[0], test.Target[1] - test.Observer[1]);
    foreach (var stance in new[] { "SS", "CS", "SC", "CC" })
    foreach (int step in test.Steps ?? (stance == "SS" && test.Walk
        ? new[] { 0, -16, -10, -5, 5, 10, 16 } : new[] { 0 }))
    {
        var room = new StationaryDamageRoom(world, _ => "wayfinder");
        var p = room[seat];
        var t = room[enemy];
        Place(p, test.Observer, world);
        Place(t, test.Target, world);
        t.SetMovementInput(0, 0, bearing + Math.PI, stance[1] == 'C', false);
        p.SetMovementInput(0, Math.Sign(step), bearing, stance[0] == 'C', false);
        for (int i = 0; i < Math.Abs(step); i++) p.Move(1.0 / 60, world);
        var walking = p.IsMoving;
        var wallContacts = p.WallContactSequence;
        var yaw = Math.Atan2(t.X - p.X, t.Z - p.Z);
        var distance = double.Hypot(t.X - p.X, t.Z - p.Z);
        string prefix = $"{name}/{stance}/{step}";
        var codes = new char[offsets.Length];
        for (int i = 0; i < offsets.Length; i++)
        {
            double angle = yaw + (i < 17 ? Math.Atan2(offsets[i], distance) : Math.Asin(offsets[i] / distance));
            var recipient = room.FireAt(p, angle, stance[0] == 'C');
            codes[i] = recipient == null ? '.' : recipient == enemy ? '*' : recipient[1];
            bool reaches = world.PulseReaches(p, t);
            if (reaches != (recipient == enemy)) throw new InvalidDataException($"Unexpected recipient {prefix}:{i}");
            if (!((i == 8 && test.Sample) || (step == 0 ? test.Indices.Contains(i) : test.Indices.Length != 0 && i == test.Indices[1]))) continue;
            var (dx, dz) = Math.SinCos(p.Yaw);
            if (!Arena.TryTargetDistance(p, t, dx, dz, out double entry, out double along))
                throw new InvalidDataException($"Target at tangent {prefix}:{i}");
            var side = (t.X - p.X) * dz - (t.Z - p.Z) * dx;
            var dy = (t.TorsoY - p.TorsoY) / along;
            var contact = world.TracePulse(p.X, p.TorsoY, p.Z, dx, dz, dy, entry);
            if (contact.HasValue == reaches) throw new InvalidDataException("Trace mismatches room");
            // Continue the same line two metres past the centre for an
            // independent measurement of where it meets later masonry.
            var first = world.TracePulse(p.X, p.TorsoY, p.Z, dx, dz, dy, along + 2);
            int? index = null;
            if (first is { } found)
            {
                for (int j = 0; j < legacy; j++)
                    if (Arena.PulseBlockEntry(p.X, p.Z, dx, dz, along + 2, world.Blocks[j]) is { } distanceToBlock &&
                        Math.Abs(distanceToBlock - found.Distance) < 1e-8) { index = j; break; }
            }
            rows[$"{prefix}/{i}"] = new {
                shooter = seat, target = enemy, recipient, source = new[] { p.X, p.TorsoY, p.Z },
                goal = new[] { t.X, t.TorsoY, t.Z }, heading = t.Yaw, yaw = p.Yaw, ray = new[] {dx,dy,dz},
                entry, along, side, step, walking, wallContacts, first, index,
                stopped = contact.HasValue, slot = p.Loadout.ActiveSlot
            };
        }
        sweeps[prefix] = new string(codes);
    }
}
File.WriteAllText(args[2], JsonSerializer.Serialize(new { server, maps, offsets, radius=Arena.PlayerRadius, sweeps, rows }, options));
Console.WriteLine($"{rows.Count} traced angles, {sweeps.Count * offsets.Length} full-room shots");

static void Place(Player p, double[] xz, WorldDefinition world)
{
    if (!world.CanOccupy(xz[0], xz[1])) throw new InvalidDataException("Illegal probe");
    X(p) = xz[0];
    Z(p) = xz[1];
    Motion(p).ResetOnSpawn(world, p.X, p.Z);
    if (p.Y != 0) throw new InvalidDataException("Probe above ground");
}

[UnsafeAccessor(UnsafeAccessorKind.Field, Name="<X>k__BackingField")]
static extern ref double X(Player p);
[UnsafeAccessor(UnsafeAccessorKind.Field, Name="<Z>k__BackingField")]
static extern ref double Z(Player p);
[UnsafeAccessor(UnsafeAccessorKind.Field, Name="movement")]
static extern ref MovementPhysics Motion(Player p);
record Fixture(string World, string Team, double[] Observer, double[] Target, int[] Indices, bool Sample, bool Walk, int[]? Steps = null);
