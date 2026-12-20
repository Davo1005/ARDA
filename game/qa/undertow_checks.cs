// Exercise published BotRoute directly. This visitor never substitutes steering.
using System.Diagnostics;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var world = new WorldCatalog(Path.Combine(args[0], "wwwroot")).Get("salt-archive");
var mesh = await BotNavigationMesh.Load(world);
var shelf = new BotPoint(30.5, -2.85);
var reports = new List<object>();

foreach (int hz in new[] { 20, 60 })
foreach (string order in new[] { "direct", "return", "shelf", "east24" })
{
    bool reverse = order == "return";
    bool circuit = order is "shelf" or "east24";
    if (circuit && hz != 60) continue;
    // Warm the planner, then time 11 batches of 16 runs on the same static mesh.
    for (int warm = 0; warm < 32; warm++) Replay(false);
    var witness = Replay(true);
    var batches = new List<object>();
    for (int i = 0; i < 11; i++)
    {
        long steer = 0, allocated = 0, plan = 0;
        for (int j = 0; j < 16; j++)
        {
            var run = Replay(false);
            if (run.steps != witness.steps || run.contacts != witness.contacts || run.plans != witness.plans)
                throw new InvalidDataException("Nonrepeatable steering");
            steer += run.steer;
            plan += run.plan;
            allocated += run.allocated;
        }
        batches.Add(new { steer, plan, allocated });
    }
    reports.Add(new { hz, order, witness.steps, witness.contacts, witness.plans, witness.trace,
                      witness.plannedAt, witness.touchedAt, batches });

    Run Replay(bool capture)
    {
        var actor = new Player("Archive", "amber", slot: 0);
        actor.Respawn(world);
        var start = BotPoint.At(actor);
        var route = new BotRoute();
        var busy = new HashSet<int>();
        var plans = new List<int>();
        var touches = new List<int>();
        var path = new MemoryStream();
        using var writer = new BinaryWriter(path);
        long steer = 0, allocated = 0, plan = 0;
        int back = reverse ? 1350 * hz / 1000 : 0;
        for (int step = 0; step < 75 * hz; step++)
        {
            var now = TimeSpan.FromSeconds((double)step / hz);
            var goal = reverse && step >= 1300 * hz / 1000 && step < back ? start : shelf;
            if ((!circuit || step % 24 == 0) && route.NeedsPlan(now, goal))
            {
                var t = Stopwatch.GetTimestamp();
                route.Plan(mesh, BotPoint.At(actor), goal, busy, now);
                plan += Stopwatch.GetTimestamp() - t;
                plans.Add(step);
            }
            int previous = actor.WallContactSequence;
            long beforeBytes = GC.GetAllocatedBytesForCurrentThread();
            long before = Stopwatch.GetTimestamp();
            route.Steer(actor, mesh, now, order == "shelf" ? null : Math.PI / 2);
            steer += Stopwatch.GetTimestamp() - before;
            allocated += GC.GetAllocatedBytesForCurrentThread() - beforeBytes;
            actor.Move(1d / hz, world);
            if (!actor.Grounded || !world.CanOccupy(actor.X, actor.Z)) throw new InvalidDataException();
            if (previous != actor.WallContactSequence) touches.Add(step + 1);
            if (capture)
            {
                writer.Write(actor.X);
                writer.Write(actor.Z);
                writer.Write(actor.Yaw);
                writer.Write(route.Cursor);
                writer.Write(actor.WallContactSequence);
            }
            if (step >= back && route.Arrived && BotPoint.At(actor).Distance(shelf) < .5)
            {
                var trace = capture ? Convert.ToHexStringLower(SHA256.HashData(path.ToArray())) : "";
                return new(step + 1, touches.Count, plans.Count, trace, plans, touches, steer, plan, allocated);
            }
        }
        throw new InvalidDataException("No arrival");
    }
}

var library = typeof(BotRoute).Assembly.Location;
var assembly = Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(library)));
var report = new { world.MapRevision, assembly, frequency = Stopwatch.Frequency, reports };
File.WriteAllText(args[1], JsonSerializer.Serialize(report, new JsonSerializerOptions(JsonSerializerDefaults.Web)));

record Run(int steps, int contacts, int plans, string trace, List<int> plannedAt, List<int> touchedAt,
           long steer, long plan, long allocated);
