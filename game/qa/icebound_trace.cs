using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var publication = Path.GetFullPath(args[0]);
var output = args[1];
var mode = args[2];
var server = Hash(File.ReadAllBytes(Path.Combine(publication, "PrismYard.Server.dll")));
if (server != Hash(File.ReadAllBytes(typeof(Player).Assembly.Location)))
{
    throw new InvalidOperationException("Wrong publication");
}
var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("montreal");
var mesh = await BotNavigationMesh.Load(world);
var options = new JsonSerializerOptions(JsonSerializerDefaults.Web);
var busy = new HashSet<int>();
var goals = new Dictionary<string, (string Team, int Slot, BotPoint End)>();
using var previous = JsonDocument.Parse(File.ReadAllText(args[3]));
foreach (var item in previous.RootElement.GetProperty("turns").GetProperty("unchangedContacts").EnumerateArray())
{
    if (item.GetProperty("world").GetString() != world.Key)
    {
        continue;
    }
    string team = item.GetProperty("team").GetString()!;
    int slot = item.GetProperty("slot").GetInt32();
    string target = item.GetProperty("target").GetString()!;
    var spawn = world.Spawn(team == "cyan" ? "amber" : "cyan", slot);
    var end = new BotPoint(spawn.X, spawn.Z);
    if (target != "opposing-spawn")
    {
        var room = world.Rooms.Single(r => r.Id == target);
        end = new BotPoint(room.X, room.Z);
    }
    goals.Add($"{team[0]}{slot + 1}/{target}", (team, slot, end));
}

int[][] schedules =
[
    [13, 19, 15, 21, 12, 20, 17, 16],
    [37, 52, 44, 57, 62, 49, 58, 41],
    [2, 6, 29, 48, 1, 11, 13, 31],
    [3, 71, 36, 100, 5, 43, 2, 56]
];
if (mode is "trace" or "burst")
{
    var traces = new Dictionary<string, object>();
    foreach (var (name, (team, slot, goal)) in goals)
    {
        if (mode == "burst" && name != "c2/opposing-spawn")
        {
            continue;
        }
        var actor = new Player("Visitor", team, slot: slot);
        actor.Respawn(world);
        var route = new BotRoute();
        var frames = new List<object>();
        var plans = new List<object>();
        var start = BotPoint.At(actor);
        int ms = 0;
        for (int tick = 0; tick < 7200; tick++)
        {
            int dt = schedules[3][tick % 8];
            var now = mode == "burst" ? TimeSpan.FromMilliseconds(ms) : TimeSpan.FromSeconds(tick / 60d);
            double seconds = mode == "burst" ? dt / 1000d : 1d / 60;
            ms += dt;
            if (route.NeedsPlan(now, goal))
            {
                route.Plan(mesh, BotPoint.At(actor), goal, busy, now);
                plans.Add(new
                {
                    tick,
                    cells = route.Cells.ToArray(),
                    points = route.Cells.Select(c => mesh.Point(c)).ToArray()
                });
            }
            var motion = Inputs.Motion(actor);
            double vx0 = Inputs.VelocityX(motion);
            double vz0 = Inputs.VelocityZ(motion);
            int prev = route.Cursor;
            route.Steer(actor, mesh, now, null);
            var target = route.Arrived ? (BotPoint?)null : mesh.Point(route.Cells[route.Cursor]);
            double forward = Inputs.Forward(actor);
            double strafe = Inputs.Strafe(actor);
            var sweep = Predict(actor, vx0, vz0, forward, strafe, seconds);
            actor.Move(seconds, world);
            if (!actor.Grounded || !world.CanOccupy(actor.X, actor.Z) ||
                Math.Abs(sweep.X - actor.X) + Math.Abs(sweep.Z - actor.Z) > 1e-10)
            {
                throw new InvalidDataException($"Off path at {name}/{tick}");
            }
            var vx = Inputs.VelocityX(motion);
            var vz = Inputs.VelocityZ(motion);
            frames.Add(new
            {
                tick,
                actor.X,
                actor.Y,
                actor.Z,
                actor.Yaw,
                actor.IsMoving,
                contacts = actor.WallContactSequence,
                speed = double.Hypot(vx, vz),
                prev,
                route.Cursor,
                target,
                vx0,
                vz0,
                vx,
                vz,
                forward,
                strafe,
                sweep.Detail
            });
            if (route.Arrived)
            {
                break;
            }
        }
        if (!route.Arrived || BotPoint.At(actor).Distance(goal) > .8)
        {
            throw new InvalidDataException("Goal missed");
        }
        traces[name] = new
        {
            team,
            slot,
            actor.Model,
            actor.Loadout.ActiveSlot,
            start,
            goal,
            plans,
            frames
        };
    }
    Save(new
    {
        server,
        world.MapRevision,
        radius = Arena.PlayerRadius,
        surfaces = world.WalkSurfaces,
        traces
    });
    return;
}

if (mode == "rates")
{
    // Compare the unaffected starting seats on the same four destinations.
    // The detailed 60 Hz and timing runs keep the original 26 visits.
    var controls = goals.Keys.Select(key => key.Split('/')[1]).Distinct().ToArray();
    foreach (string team in new[] { "cyan", "amber" })
    {
        for (int slot = 0; slot < 8; slot++)
        {
            var spawn = world.Spawn(team == "cyan" ? "amber" : "cyan", slot);
            foreach (string target in controls)
            {
                var end = new BotPoint(spawn.X, spawn.Z);
                if (target != "opposing-spawn")
                {
                    var room = world.Rooms.Single(r => r.Id == target);
                    end = new BotPoint(room.X, room.Z);
                }
                goals.TryAdd($"{team[0]}{slot + 1}/{target}", (team, slot, end));
            }
        }
    }
    int[] rates = [20, 30, 40, 50, 60];
    var trials = new List<object>();
    foreach (var (name, (team, slot, goal)) in goals)
    {
        foreach (bool fixedYaw in new[] { false, true })
        {
            foreach (int hz in rates)
            {
                trials.Add(Visit(name, team, slot, goal, hz, -1, 0, fixedYaw));
            }
            for (int schedule = 0; schedule < schedules.Length; schedule++)
            {
                for (int phase = 0; phase < schedules[schedule].Length; phase++)
                {
                    trials.Add(Visit(name, team, slot, goal, 0, schedule, phase, fixedYaw));
                }
            }
        }
    }
    Save(new
    {
        server,
        world.MapRevision,
        rates,
        schedules,
        trials
    });
    return;
}
if (mode == "bench")
{
    var batches = new List<object>();
    for (int round = -4; round < 13; round++)
    {
        foreach (bool burst in new[] { false, true })
        {
            long plan = 0;
            long steer = 0;
            long move = 0;
            long allocated = 0;
            long planBytes = 0;
            int steps = 0;
            int contacts = 0;
            foreach (var (team, slot, goal) in goals.Values)
            {
                var actor = new Player("Visitor", team, slot: slot);
                actor.Respawn(world);
                var route = new BotRoute();
                var start = BotPoint.At(actor);
                var memory = GC.GetAllocatedBytesForCurrentThread();
                var begin = Stopwatch.GetTimestamp();
                route.Plan(mesh, start, goal, busy, TimeSpan.Zero);
                plan += Stopwatch.GetTimestamp() - begin;
                planBytes += GC.GetAllocatedBytesForCurrentThread() - memory;
                int ms = 0;
                for (int tick = 0; tick < 7200; tick++)
                {
                    int dt = schedules[3][tick % 8];
                    var now = burst ? TimeSpan.FromMilliseconds(ms) : TimeSpan.FromSeconds(tick / 60d);
                    double seconds = burst ? dt / 1000d : 1d / 60;
                    ms += dt;
                    memory = GC.GetAllocatedBytesForCurrentThread();
                    begin = Stopwatch.GetTimestamp();
                    route.Steer(actor, mesh, now, null);
                    steer += Stopwatch.GetTimestamp() - begin;
                    allocated += GC.GetAllocatedBytesForCurrentThread() - memory;
                    steps++;
                    begin = Stopwatch.GetTimestamp();
                    actor.Move(seconds, world);
                    move += Stopwatch.GetTimestamp() - begin;
                    if (route.Arrived)
                    {
                        break;
                    }
                }
                if (!route.Arrived || BotPoint.At(actor).Distance(goal) > .8)
                {
                    throw new InvalidDataException("Benchmark arrival failed");
                }
                contacts += actor.WallContactSequence;
            }
            if (round >= 0)
            {
                batches.Add(new
                {
                    round,
                    burst,
                    plan,
                    steer,
                    move,
                    steps,
                    allocated,
                    planBytes,
                    contacts
                });
            }
        }
    }
    Save(new
    {
        server,
        world.MapRevision,
        frequency = Stopwatch.Frequency,
        batches
    });
    return;
}
throw new ArgumentException(mode);

object Visit(string name, string team, int slot, BotPoint goal, int hz, int schedule, int phase, bool fixedYaw)
{
    var actor = new Player("Visitor", team, slot: slot);
    actor.Respawn(world);
    var route = new BotRoute();
    int ms = 0;
    int tick = 0;
    var contacts = new List<object>();
    var plans = new List<string>();
    var footing = new List<object>();
    var counts = new ClampCounts();
    for (; tick < 7200; tick++)
    {
        int dt = hz == 0 ? schedules[schedule][(tick + phase) % 8] : 0;
        var now = hz == 0 ? TimeSpan.FromMilliseconds(ms) : TimeSpan.FromSeconds((double)tick / hz);
        double seconds = hz == 0 ? dt / 1000d : 1d / hz;
        if (route.NeedsPlan(now, goal))
        {
            route.Plan(mesh, BotPoint.At(actor), goal, busy, now);
            plans.Add(Hash(JsonSerializer.SerializeToUtf8Bytes(route.Cells)));
            if (plans.Count > 5)
            {
                break;
            }
        }
        var start = BotPoint.At(actor);
        int walls = actor.WallContactSequence;
        route.Steer(actor, mesh, now, fixedYaw ? 1.27 : null);
        var motion = Inputs.Motion(actor);
        var step = Predict(actor, Inputs.VelocityX(motion), Inputs.VelocityZ(motion),
            Inputs.Forward(actor), Inputs.Strafe(actor), seconds, counts);
        actor.Move(seconds, world);
        if (Math.Abs(actor.X - step.X) + Math.Abs(actor.Z - step.Z) > 1e-10)
        {
            throw new InvalidDataException($"Movement replay diverged at {name}/{tick}");
        }
        var floor = world.GroundHeight(actor.X, actor.Z);
        if (actor.Grounded && Math.Abs(actor.Y - floor) > 1e-9)
        {
            throw new InvalidDataException($"Wrong floor at {name}/{tick}");
        }
        if (!actor.Grounded || !world.CanOccupy(actor.X, actor.Z))
        {
            footing.Add(new
            {
                tick,
                start,
                actor.X,
                actor.Y,
                actor.Z,
                actor.Grounded,
                floor,
                valid = world.CanOccupy(actor.X, actor.Z)
            });
        }
        if (actor.WallContactSequence != walls)
        {
            var blocks = world.Blocks.Select((wall, id) => (wall, id))
                .Where(pair => actor.Y < pair.wall.H &&
                    Math.Abs(actor.X - pair.wall.X) <= pair.wall.W / 2 + Arena.PlayerRadius + 1e-9 &&
                    Math.Abs(actor.Z - pair.wall.Z) <= pair.wall.D / 2 + Arena.PlayerRadius + 1e-9)
                .Select(pair => pair.id).ToArray();
            contacts.Add(new
            {
                tick,
                start,
                actor.X,
                actor.Y,
                actor.Z,
                route.Cursor,
                blocks
            });
        }
        ms += dt;
        if (route.Arrived)
        {
            break;
        }
    }
    return new
    {
        name,
        fixedYaw,
        hz,
        schedule,
        phase,
        tick,
        elapsedMs = hz == 0 ? ms : 1000d * (tick + 1) / hz,
        plans,
        contacts,
        footing,
        counts,
        route.Arrived,
        miss = BotPoint.At(actor).Distance(goal),
        actor.Y
    };
}

static string Hash(byte[] bytes)
{
    return Convert.ToHexStringLower(SHA256.HashData(bytes));
}

void Save(object data)
{
    File.WriteAllText(output, JsonSerializer.Serialize(data, options));
}

// Independently reproduce the requested planar displacement before solving
// each axis against wall boxes and then walk surfaces. The player moves once.
(double X, double Z, object? Detail) Predict(Player actor, double vx, double vz, double forward,
    double strafe, double seconds, ClampCounts? counts = null)
{
    var (sin, cos) = Math.SinCos(actor.Yaw);
    var speed = 6 * actor.StanceSpeedScale / Math.Max(1, double.Hypot(forward, strafe));
    var targetX = (forward * sin + strafe * cos) * speed;
    var targetZ = (forward * cos - strafe * sin) * speed;
    var dx = targetX - vx;
    var dz = targetZ - vz;
    var rate = forward == 0 && strafe == 0 ? 60 : 30;
    var duration = double.Hypot(dx, dz) / rate;
    var ramp = Math.Min(duration, seconds);
    double Request(double origin, double velocity, double target)
    {
        var finish = ramp == duration ? target : velocity + (target - velocity) * (ramp / duration);
        return origin + ((velocity + finish) * ramp / 2 + finish * (seconds - ramp)) * actor.Loadout.MoveScale;
    }
    var desiredX = Request(actor.X, vx, targetX);
    var desiredZ = Request(actor.Z, vz, targetZ);
    var wallX = Arena.SweepPlayerAxis(actor.X, desiredX, actor.Z, true, world, actor.Y);
    var x = world.SweepGround(actor.X, wallX, actor.Z, true, actor.Y, out var dropX);
    var wallZ = Arena.SweepPlayerAxis(actor.Z, desiredZ, x, false, world, actor.Y);
    var z = world.SweepGround(actor.Z, wallZ, x, false, actor.Y, out var dropZ);
    if (counts is not null)
    {
        counts.WallX += wallX == desiredX ? 0 : 1;
        counts.WallZ += wallZ == desiredZ ? 0 : 1;
        counts.FloorX += x == wallX ? 0 : 1;
        counts.FloorZ += z == wallZ ? 0 : 1;
        counts.Steps++;
        return (x, z, null);
    }
    var detail = x == desiredX && z == desiredZ ? null : new
    {
        actor.X,
        actor.Y,
        actor.Z,
        desiredX,
        desiredZ,
        wallX,
        wallZ,
        dropX,
        dropZ
    };
    return (x, z, detail);
}

sealed class ClampCounts
{
    public int Steps { get; set; }
    public int WallX { get; set; }
    public int WallZ { get; set; }
    public int FloorX { get; set; }
    public int FloorZ { get; set; }
}

static class Inputs
{
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "movement")]
    public static extern ref MovementPhysics Motion(Player actor);

    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "velocityX")]
    public static extern ref double VelocityX(MovementPhysics motion);

    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "velocityZ")]
    public static extern ref double VelocityZ(MovementPhysics motion);

    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "forward")]
    public static extern ref double Forward(Player actor);

    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "strafe")]
    public static extern ref double Strafe(Player actor);
}
