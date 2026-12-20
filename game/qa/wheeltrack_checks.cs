using System.Diagnostics;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

// Replay the published 24-world visitor fixture, keeping raw doubles for every tick.
// The live room check uses a wall clock. Only this isolated run is deterministic.
if(args is not [var game, var output]) throw new ArgumentException("publication and output");
var dll = Path.Combine(game, "PrismYard.Server.dll");
string Hash(byte[] bytes) => Convert.ToHexString(SHA256.HashData(bytes)).ToLowerInvariant();
var assembly = Hash(File.ReadAllBytes(dll));
if (Hash(File.ReadAllBytes(typeof(BotRoute).Assembly.Location)) != assembly)
    throw new InvalidOperationException("Wrong bot engine loaded.");
var catalog = new WorldCatalog(Path.Combine(game, "wwwroot"));
var empty = new HashSet<int>();
var times = new List<object>();
var visits = new List<object>();
using var trace = new MemoryStream();
using var samples = new BinaryWriter(trace);
using var process = Process.GetCurrentProcess();
foreach (var world in catalog.Worlds)
{
    var mesh = await BotNavigationMesh.Load(world);
    var goals = world.Rooms.Select(r => (r.Id, new BotPoint(r.X, r.Z))).ToList();
    var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY == s.EndY);
    goals.Add(("frontline-deck",new BotPoint(deck.X,deck.Z)));
    if (ZoneCatalog.ForWorld(world.Key) is { } zone)
        goals.Add(("zone",new BotPoint(zone.X,zone.Z)));
    if (RelayCatalog.ForWorld(world.Key) is { } relay)
        foreach (var (name,point) in new[] {("beacon",relay.Beacon),("cyan-target",relay.Targets.Cyan),("amber-target",relay.Targets.Amber)})
            goals.Add((name,new BotPoint(point.X,point.Z)));

    var cpu = process.TotalProcessorTime;
    var timer = Stopwatch.StartNew();
    foreach(var team in new[]{"cyan","amber"})
    for(int slot=0;slot<8;slot++)
    {
        var opponent = world.Spawn(team=="cyan" ? "amber":"cyan",slot);
        var other = new BotPoint(opponent.X,opponent.Z);
        foreach (var (name,goal) in goals.Append(("opposing-spawn",other)))
        {
            var actor = new Player("Visitor",team,slot:slot);
            actor.Respawn(world);
            var route = new BotRoute();
            int plans=0,ticks=0,sight=0,seen=0,back=0;
            trace.SetLength(0);
            for (; ticks<7200; ticks++)
            {
                var now = TimeSpan.FromSeconds(ticks/60d);
                if(route.NeedsPlan(now,goal))
                {
                    route.Plan(mesh,BotPoint.At(actor),goal,empty,now);
                    if(++plans>5 || route.Cells.Count==0)
                        throw new InvalidOperationException($"Plan failed at {world.Key}/{team}/{slot}/{name}");
                    samples.Write(ticks);
                    samples.Write(route.Cells.Count);
                    foreach(var cell in route.Cells) samples.Write(cell);
                }
                route.Steer(actor,mesh,now,null);
                actor.Move(1d/60,world);
                if(!actor.Grounded || !world.CanOccupy(actor.X,actor.Z))
                    throw new InvalidOperationException($"Bad motion at {world.Key}/{team}/{slot}/{name}");
                samples.Write(route.Cursor);
                samples.Write(actor.X);
                samples.Write(actor.Y);
                samples.Write(actor.Z);
                samples.Write(actor.Yaw);
                samples.Write(actor.WallContactSequence);
                if(ticks%6==0 || route.Arrived)
                {
                    var pos = BotPoint.At(actor);
                    var outward = mesh.Visible(pos,other);
                    var inward = mesh.Visible(other,pos);
                    if(outward) seen++;
                    if(inward) back++;
                    sight++;
                    samples.Write(outward);
                    samples.Write(inward);
                }
                if(route.Arrived)break;
            }
            var miss = BotPoint.At(actor).Distance(goal);
            if(!route.Arrived || miss>.8 || Math.Abs(actor.Y-world.GroundHeight(goal.X,goal.Z))>.35)
                throw new InvalidOperationException($"Arrival failed at {world.Key}/{team}/{slot}/{name}");
            string sha256 = Convert.ToHexString(SHA256.HashData(trace.GetBuffer().AsSpan(0,(int)trace.Length))).ToLowerInvariant();
            visits.Add(new {world=world.Key, team,slot,target=name,ticks,plans,missMetres=Math.Round(miss,3),
                contacts=actor.WallContactSequence, sight,seen,back,sha256});
        }
    }
    times.Add(new {world=world.Key,wallMs=timer.Elapsed.TotalMilliseconds, cpuMs=(process.TotalProcessorTime-cpu).TotalMilliseconds});
}
if(visits.Count!=2368) throw new InvalidOperationException("Incomplete visit set");
File.WriteAllText(output, JsonSerializer.Serialize(new {assembly,visits,times}));
Console.WriteLine($"Captured {visits.Count} deterministic trajectories across {times.Count} maps.");
