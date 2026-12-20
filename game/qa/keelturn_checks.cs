using System.Text.Json;
using PrismYard.Server;

// The layout comparison in MovingSight.cs uses one assembly. Here each publication
// runs in its own process, using the same moving racers and pulse test.
internal static partial class OpeningRaces
{
    static async Task Main(string[] args)
    {
        if (args is not [var game, var output, var baseline]) throw new ArgumentException("publication, output and baseline motion");
        var assembly = Hash(Path.Combine(game, "PrismYard.Server.dll"));
        if (assembly != Hash(typeof(Player).Assembly.Location)) throw new InvalidDataException("Assembly mismatch.");
        var worlds = new WorldCatalog(Path.Combine(game, "wwwroot")).Worlds;
        var recordings = new List<object>();
        using var firstRun = JsonDocument.Parse(File.ReadAllBytes(baseline));
        var turns = new List<object>();
        foreach (var world in worlds)
        {
            var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
            var mesh = await BotNavigationMesh.Load(world);
            // Record every visit that touched a wall in Tideguard. The regular
            // Wheeltrack pass independently guards all other visits by full hash.
            foreach (var visit in firstRun.RootElement.GetProperty("visits").EnumerateArray())
                if (visit.GetProperty("world").GetString() == world.Key && visit.GetProperty("contacts").GetInt32() != 0)
                    turns.Add(Inspect(world, mesh, deck, visit));
            foreach (var cyanAtA in new[] {true, false})
            {
                var racers = Enumerable.Range(0, 16).Select(slot =>
                    new Racer(world, deck, slot < 8 ? "cyan" : "amber", slot % 8, (slot < 8) == cyanAtA)).ToArray();
                using var path = new MemoryStream();
                using var xyz = new BinaryWriter(path);
                var rays = new byte[6 * Rate * 8 * 8];
                for (var tick = 0; tick < 6 * Rate; tick++)
                {
                    foreach (var racer in racers)
                    {
                        if (tick > 0) racer.Move(world, mesh, deck, tick);
                        xyz.Write(racer.Body.X);
                        xyz.Write(racer.Body.Y);
                        xyz.Write(racer.Body.Z);
                    }
                    for (var i = 0; i < 8; i++)
                    for (var j = 0; j < 8; j++)
                    {
                        var a = racers[i].Body;
                        var b = racers[j + 8].Body;
                        rays[tick * 64 + i * 8 + j] = (byte)((Sight(world, mesh, a, b) ? 1 : 0) |
                                                            (Sight(world, mesh, b, a) ? 2 : 0));
                    }
                }
                recordings.Add(new { world.Key, world.MapRevision, cyanAtA, xyz = path.ToArray(), rays });
            }
        }
        File.WriteAllText(output, JsonSerializer.Serialize(new { assembly, recordings, turns }));
    }

    static object Inspect(WorldDefinition world, BotNavigationMesh mesh, WalkSurface deck, JsonElement visit)
    {
        var team = visit.GetProperty("team").GetString()!;
        var slot = visit.GetProperty("slot").GetInt32();
        var target = visit.GetProperty("target").GetString()!;
        var opponent = world.Spawn(team == "cyan" ? "amber" : "cyan", slot);
        var other = new BotPoint(opponent.X, opponent.Z);
        var actor = new Player("Visitor", team, slot: slot);
        actor.Respawn(world);
        BotPoint goal;
        if (target == "opposing-spawn") goal = other;
        else if (target == "frontline-deck") goal = new BotPoint(deck.X, deck.Z);
        else
        {
            var room = world.Rooms.Single(r => r.Id == target);
            goal = new BotPoint(room.X, room.Z);
        }

        var route = new BotRoute();
        route.Plan(mesh, BotPoint.At(actor), goal, EmptyLane, TimeSpan.Zero);
        var frames = new List<double[]>();
        var events = new List<object>();
        var exposed = new List<int>();
        for (var tick = 0; tick < Rate * 120; tick++)
        {
            var now = TimeSpan.FromSeconds(tick / (double)Rate);
            if (route.NeedsPlan(now, goal)) throw new InvalidOperationException("Unexpected second plan");
            route.Steer(actor, mesh, now, null);
            var prior = actor.WallContactSequence;
            actor.Move(1d / Rate, world);
            frames.Add([actor.X, actor.Y, actor.Z, actor.Yaw, route.Cursor]);
            if (actor.WallContactSequence != prior)
            {
                var blocks = world.Blocks.Select((b,i)=>(b,i)).Where(p => actor.Y < p.b.H &&
                    Math.Abs(actor.X - p.b.X) <= p.b.W/2 + Arena.PlayerRadius + 1e-9 &&
                    Math.Abs(actor.Z - p.b.Z) <= p.b.D/2 + Arena.PlayerRadius + 1e-9).Select(p=>p.i).ToArray();
                events.Add(new { tick, actor.X, actor.Y, actor.Z, blocks });
            }
            if (tick % 6 == 0 || route.Arrived)
            {
                var p = BotPoint.At(actor);
                exposed.Add((mesh.Visible(p, other) ? 1 : 0) | (mesh.Visible(other, p) ? 2 : 0));
            }
            if (route.Arrived) break;
        }
        if (!route.Arrived) throw new InvalidOperationException("Did not arrive");
        return new { world.Key, team, slot, target, cells = route.Cells, frames, events, exposed };
    }
}
