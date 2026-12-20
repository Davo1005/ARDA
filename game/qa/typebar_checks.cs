using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

// Replay the known contact paths. Each observer aims independently at each
// opposing spawn. Do not change movement or advance the server for the query.
if (args is not [var game,var ledger,var output]) throw new ArgumentException("publication, directions and output");
string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
var assembly = Hash(typeof(Player).Assembly.Location);
using var tape = JsonDocument.Parse(File.ReadAllBytes(ledger));
if (assembly != Hash(Path.Combine(game,"PrismYard.Server.dll")) ||
    assembly != tape.RootElement.GetProperty("assembly").GetString())
    throw new InvalidOperationException("Mismatched motion tape or binary");
var world = new WorldCatalog(Path.Combine(game,"wwwroot")).Get("melbourne");
var mesh = await BotNavigationMesh.Load(world);
var observations = new List<object>();
foreach (var leg in tape.RootElement.GetProperty("turns").EnumerateArray())
{
    if (leg.GetProperty("Key").GetString() != world.Key) continue;
    var team = leg.GetProperty("team").GetString()!;
    var target = leg.GetProperty("target").GetString()!;
    var slot = leg.GetProperty("slot").GetInt32();
    var actor = new Player("Visitor",team,slot:slot);
    actor.Respawn(world);
    var rivals = Enumerable.Range(0,8).Select(i=>new Player("Observer",team=="cyan"?"amber":"cyan",slot:i)).ToArray();
    foreach (var rival in rivals) rival.Respawn(world);
    if (team!="amber" || slot!=4 || target!="frontline-deck")
        throw new InvalidDataException("Unexpected contact visit");
    var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY>0 && s.StartY==s.EndY);
    var goal = new BotPoint(deck.X,deck.Z);
    var route = new BotRoute();
    route.Plan(mesh,BotPoint.At(actor),goal,new HashSet<int>(),TimeSpan.Zero);
    var rays = new List<int>();
    var hits = new List<int>();
    var tick = 0;
    foreach (var saved in leg.GetProperty("frames").EnumerateArray())
    {
        route.Steer(actor,mesh,TimeSpan.FromSeconds(tick/60d),null);
        actor.Move(1d/60,world);
        var yaw = actor.Yaw;
        if (actor.X!=saved[0].GetDouble() || actor.Y!=saved[1].GetDouble() || actor.Z!=saved[2].GetDouble()
            || yaw!=saved[3].GetDouble() || route.Cursor!=saved[4].GetInt32())
            throw new InvalidDataException($"Trace changed on {team}/{slot}/{target} at {tick}");
        int ray = 0, hit = 0;
        void Probe(Player source, Player other, int bit)
        {
            source.SetInput(0,0,Math.Atan2(other.X-source.X,other.Z-source.Z));
            if (mesh.Visible(BotPoint.At(source),BotPoint.At(other),source.TorsoY,other.TorsoY)) ray |= 1 << bit;
            if (world.PulseReaches(source,other)) hit |= 1 << bit;
        }
        foreach (var rival in rivals)
        {
            Probe(actor,rival,rival.Slot);
            Probe(rival,actor,rival.Slot+8);
        }
        actor.SetInput(0,0,yaw);
        rays.Add(ray);
        hits.Add(hit);
        tick++;
    }
    if (!route.Arrived) throw new InvalidOperationException("Actor did not reach final cell");
    observations.Add(new { team,slot,target,rays,hits });
}
if (observations.Count != 1) throw new InvalidDataException("Missing a contact approach");
// The corresponding chase uses a moving target. Compare the complete stream
// of both actors' plans and each pursuer sight decision independently.
object Follow()
{
    var hunter = new Player("Pursuit","cyan",slot:4);
    var runner = new Player("Runner","amber",slot:4);
    runner.Respawn(world);
    hunter.Respawn(world);
    var route = new BotRoute();
    var pursuit = new BotRoute();
    var plans = new List<object>();
    var rays = new List<bool>();
    var runnerFrames = new List<double[]>();
    var hunterFrames = new List<double[]>();
    var runnerCursors = new List<int>();
    var deck = world.Frontline!.WalkSurfaces.Single(s=>s.StartY==s.EndY);
    for (int t=0;t<3600;t++)
    {
        var now = TimeSpan.FromSeconds(t/60d);
        void Advance(Player actor,BotRoute path,BotPoint destination)
        {
            if (path.NeedsPlan(now,destination))
            {
                path.Plan(mesh,BotPoint.At(actor),destination,new HashSet<int>(),now);
                plans.Add(new { tick=t, hunter=actor==hunter, cells=path.Cells.ToArray() });
            }
            path.Steer(actor,mesh,now,null);
            actor.Move(1d/60,world);
        }
        Advance(runner,route,new BotPoint(deck.X,deck.Z));
        Advance(hunter,pursuit,BotPoint.At(runner));
        runnerFrames.Add([runner.X,runner.Y,runner.Z,runner.Yaw,runner.WallContactSequence]);
        hunterFrames.Add([hunter.X,hunter.Y,hunter.Z,hunter.Yaw,hunter.WallContactSequence,pursuit.Cursor]);
        runnerCursors.Add(route.Cursor);
        rays.Add(mesh.Visible(BotPoint.At(hunter),BotPoint.At(runner)));
        if (route.Arrived && pursuit.Arrived && !pursuit.NeedsPlan(now,BotPoint.At(runner)))
            return new { tick=t, plans, rays, runnerFrames, hunterFrames, runnerCursors, gap=BotPoint.At(hunter).Distance(BotPoint.At(runner)),
                         runnerContacts=runner.WallContactSequence,hunterContacts=hunter.WallContactSequence };
    }
    throw new InvalidDataException("Moving target missed");
}
File.WriteAllText(output,JsonSerializer.Serialize(new { assembly,revision=world.MapRevision,observations,pursuit=Follow() }));
Console.WriteLine("Captured two-way sight and centre pulse tests at 60 Hz for the Amber approach.");
