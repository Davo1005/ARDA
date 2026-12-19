using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var publication = Path.GetFullPath(args[0]);
var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("depot");
var release = args[2];
var serverSha256 = FileHash(typeof(GameRoom).Assembly.Location);
if (serverSha256 != FileHash(Path.Combine(publication, "PrismYard.Server.dll")))
    throw new InvalidDataException("Loaded server does not match the publication.");

const int previewLastTick = 15;
var frames = new List<object>();
var controls = new List<object>();
foreach (var (shooter, aim, aimSign) in new[] { ("c5", "a5", 1), ("a5", "c5", -1) })
foreach (bool shooterCrouched in new[] { false, true })
foreach (bool targetCrouched in new[] { false, true })
{
    var posture = (shooterCrouched ? "C" : "S") + (targetCrouched ? "C" : "S");
    foreach (var magnitude in new[] { 360, 378, 432 })
    {
        int offsetMm = aimSign * magnitude;
        bool chord = magnitude == 360;
        for (int tick = 0; tick <= previewLastTick; tick++)
        {
            var sample = Probe("east", tick, offsetMm, chord, true);
            frames.Add(new { tick, timeMs = 4500 + tick * 1000d / 60, side = "east", sh = shooter, aim, posture,
                sc = shooterCrouched, tc = targetCrouched, offsetMm, chord, hit = sample.Shot.Recipient,
                sample.Camera, sample.Actors, sample.Shot });
        }
    }
    // These native controls stay outside the browser frame set.
    foreach (var (action, amount, chord) in new[] {
        ("east-centre", 0, false), ("east-inner", 180, true),
        ("west", 378, false), ("west", 432, false),
        ("return", 360, true), ("return", 378, false), ("return", 432, false),
        ("east-continue", 360, true), ("east-continue", 378, false), ("east-continue", 432, false) })
    {
        var cap = action == "return" ? 43 : action == "east-continue" ? 220 : previewLastTick;
        for (int tick = action == "east-continue" ? previewLastTick + 1 : 0; tick <= cap; tick++)
        {
            var result = Probe(action, tick, aimSign * amount, chord, false);
            controls.Add(new { action, tick, sh = shooter, aim, posture, offsetMm = aimSign * amount, chord,
                result.Camera.X, result.Camera.Y, result.Camera.Z, result.Camera.Yaw, result.Camera.WallContactSequence,
                result.Camera.WalkSpeedMps, result.Shot, result.NearestSeatM });
            if (action == "east-continue" && (result.Camera.WallContactSequence > 0 || result.NearestSeatM < .9)) break;
            if (action == "east-continue" && tick == cap) throw new InvalidDataException("East continuation exceeded its limit.");
            if (action == "return" && tick == cap && (Math.Abs(result.Camera.X - 7) > 1e-8 || result.Camera.WalkSpeedMps > 1e-8))
                throw new InvalidDataException("Symmetric braking failed to return to spawn.");
        }
    }

    Observation Probe(string action, int tick, int signedMm, bool chord, bool captureActors)
    {
        var room = new GameRoom("switchyard-step", world, 8);
        // Player.Move advances the fixture by exact ticks. Apply must not advance it again on wall time.
        FixtureClock.Get(room).Reset();
        var players = new List<Player>();
        for (int i = 0; i < 16; i++)
        {
            string name = (i % 2 == 0 ? "c" : "a") + (i / 2 + 1);
            var p = room.TryJoin(name, "wayfinder")!;
            if (name != $"{p.Team[0]}{p.Slot + 1}") throw new InvalidDataException("Unexpected seat assignment.");
            players.Add(p);
        }
        var source = players.Single(p => p.Name == shooter);
        var target = players.Single(p => p.Name == aim);
        target.SetMovementInput(0, 0, target.Yaw, targetCrouched, false);
        double actualTravel = 0, speed = 0, startZ = source.Z;

        double CurrentYaw()
        {
            double dx = target.X - source.X, dz = target.Z - source.Z;
            double distance = double.Hypot(dx, dz), offset = signedMm / 1000d;
            return Math.Atan2(dx, dz) + (chord ? Math.Asin(offset / distance) : Math.Atan2(offset, distance));
        }

        int lastDirection = 0;
        for (int step = 1; step <= tick; step++)
        {
            int direction = action == "west" ? -1 : 1;
            if (action == "return")
                direction = step <= 15 ? 1 : step <= 21 ? 0 : step <= 36 ? -1 : 0;
            lastDirection = direction;
            double yaw = CurrentYaw();
            // Resolve the world-X strafe into the input axes for the current camera yaw.
            source.SetMovementInput(direction * Math.Sin(yaw), direction * Math.Cos(yaw), yaw, shooterCrouched, false);
            var oldX = source.X;
            source.Move(1d / 60, world);
            double distance = Math.Abs(source.X - oldX);
            actualTravel += distance;
            speed = 60 * distance;
            if (Math.Abs(source.Z - startZ) > 1e-9 || !source.Grounded || !world.CanOccupy(source.X, source.Z))
                throw new InvalidDataException("Player left its east-west ground lane.");
        }
        double firingYaw = CurrentYaw();
        source.SetMovementInput(lastDirection * Math.Sin(firingYaw), lastDirection * Math.Cos(firingYaw), firingYaw, shooterCrouched, false);
        Actor Snapshot(Player p) => new(p.Name, p.Team, p.Slot + 1, p.Model,
            p.X, p.Y, p.Z, p.Yaw, p.Crouching, p.Sprinting, p.Grounded, p.IsMoving, p.TorsoY,
            p.Loadout.ActiveSlot, p.SpawnSequence, p.Loadout.PulseSequence, p.WallContactSequence,
            p == source ? speed : 0, p == source ? actualTravel : 0);
        var camera = Snapshot(source);
        double neighbor = players.Where(p => p != source).Min(p => double.Hypot(p.X - source.X, p.Z - source.Z));
        var roster = captureActors ? players.Select(Snapshot).ToArray() : [];
        var before = players.ToDictionary(p => p, p => p.Loadout.Hp + p.Loadout.Armor);
        int sequence = source.Loadout.PulseSequence;
        room.Apply(source, new ClientCommand("pulse", null, null, null));
        if (source.Loadout.PulseSequence != sequence + 1) throw new InvalidDataException("Pulse rejected.");
        var hit = players.SingleOrDefault(p => before[p] != p.Loadout.Hp + p.Loadout.Armor);
        int damage = hit == null ? 0 : before[hit] - hit.Loadout.Hp - hit.Loadout.Armor;
        return new(camera, roster, new(true, sequence, source.Loadout.PulseSequence, hit?.Name, damage, source.Yaw), neighbor);
    }
}
var report = new { release, world = "depot", revision = world.MapRevision, serverSha256, frameRateHz = 60, previewLastTick, frames, controls };
File.WriteAllText(args[1], JsonSerializer.Serialize(report, new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"{world.MapRevision}: {frames.Count} preview shots, {controls.Count} control shots.");
if (args.Length == 5)
{
    await SwitchyardReturn.Write(publication, args[3], sheltered: true);
    await OpeningRaces.WriteStepTracks(world, args[4]);
}

static string FileHash(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));
internal sealed record Actor(string Id, string Team, int Seat, string ModelId, double X, double Y, double Z, double Yaw,
    bool Crouching, bool Sprinting, bool Grounded, bool IsMoving, double TorsoY, int ActiveSlot, int SpawnSequence,
    int PulseSequence, int WallContactSequence, double WalkSpeedMps, double HorizontalTravelM);
internal sealed record Shot(bool Accepted, int SequenceBefore, int SequenceAfter, string? Recipient, int Damage, double Yaw);
internal sealed record Observation(Actor Camera, Actor[] Actors, Shot Shot, double NearestSeatM);

internal static class FixtureClock
{
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "clock")]
    internal static extern ref Stopwatch Get(GameRoom room);
}
