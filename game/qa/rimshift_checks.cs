using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

// A moving target starts in the corresponding enemy seat and runs to the deck.
// Use two independent walkers so only terrain and BotRoute affect the chase.
if (args is not [var game, var output]) throw new ArgumentException("publication and output");
string Hash(byte[] bytes) => Convert.ToHexString(SHA256.HashData(bytes)).ToLowerInvariant();
var assembly = Hash(File.ReadAllBytes(typeof(BotRoute).Assembly.Location));
if (Hash(File.ReadAllBytes(Path.Combine(game, "PrismYard.Server.dll"))) != assembly)
    throw new InvalidOperationException("Wrong game assembly.");
var catalog = new WorldCatalog(Path.Combine(game, "wwwroot"));
var empty = new HashSet<int>();
var runs = new List<object>();
using var stream = new MemoryStream();
using var trace = new BinaryWriter(stream);
foreach (var world in catalog.Worlds)
{
    var mesh = await BotNavigationMesh.Load(world);
    var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY == s.EndY);
    var centre = new BotPoint(deck.X, deck.Z);
    foreach (var team in new[]{"cyan","amber"})
    for (int slot = 0; slot < 8; slot++)
    {
        var runner = new Player("Runner", team == "cyan" ? "amber" : "cyan", slot:slot);
        var chase = new Player("Pursuit", team, slot:slot);
        runner.Respawn(world);
        chase.Respawn(world);
        var route = new BotRoute();
        var pursuit = new BotRoute();
        int calls = 0, emptyPlans = 0, acquired = -1, tick = 0;
        stream.SetLength(0);
        for (; tick < 3600; tick++)
        {
            var now = TimeSpan.FromSeconds(tick/60d);
            void Step(Player actor, BotRoute path, BotPoint goal)
            {
                bool plan = path.NeedsPlan(now, goal);
                trace.Write(plan);
                if (plan)
                {
                    path.Plan(mesh, BotPoint.At(actor), goal, empty, now);
                    trace.Write(path.Cells.Count);
                    foreach (int cell in path.Cells) trace.Write(cell);
                    if (actor == chase)
                    {
                        calls++;
                        if (path.Cells.Count == 0) emptyPlans++;
                    }
                }
                path.Steer(actor,mesh,now,null);
                actor.Move(1d/60,world);
                if (!actor.Grounded || !world.CanOccupy(actor.X, actor.Z))
                    throw new InvalidOperationException($"Invalid footing at {world.Key}/{team}/{slot}/{tick}");
                trace.Write(path.Cursor);
                trace.Write(actor.X);
                trace.Write(actor.Y);
                trace.Write(actor.Z);
                trace.Write(actor.Yaw);
                trace.Write(actor.WallContactSequence);
            }
            Step(runner,route,centre);
            Step(chase,pursuit,BotPoint.At(runner));
            var sees = mesh.Visible(BotPoint.At(chase), BotPoint.At(runner));
            trace.Write(sees);
            if (sees && acquired < 0) acquired = tick;
            if (route.Arrived && pursuit.Arrived && !pursuit.NeedsPlan(now, BotPoint.At(runner))) break;
        }
        var miss = BotPoint.At(chase).Distance(BotPoint.At(runner));
        runs.Add(new {world=world.Key, team, slot, tick, arrived=tick<3600, calls, emptyPlans, acquired,
            contacts=chase.WallContactSequence, miss, sha256=Hash(stream.ToArray())});
    }
}
if (runs.Count != 384) throw new InvalidOperationException("Incomplete pursuit suite");
File.WriteAllText(output, JsonSerializer.Serialize(new {assembly,runs}));
