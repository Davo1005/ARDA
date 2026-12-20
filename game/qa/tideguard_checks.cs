using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

// The two lofts are different rooms. Keep the goal, normal steering and movement
// policy fixed, varying only the interval, including a 60 Hz Wheeltrack control.
if (args is not [var package, var output]) throw new ArgumentException("publication and output");
string Hash(byte[] bytes) => Convert.ToHexStringLower(SHA256.HashData(bytes));
var assembly = Hash(File.ReadAllBytes(typeof(Player).Assembly.Location));
if (Hash(File.ReadAllBytes(Path.Combine(package,"PrismYard.Server.dll"))) != assembly)
    throw new InvalidOperationException("Use the publication's server DLL.");
var world = new WorldCatalog(Path.Combine(package,"wwwroot")).Get("cape-town");
var mesh = await BotNavigationMesh.Load(world);
var empty = new HashSet<int>();
var runs = new List<object>();
double Rounded(double n) => Math.Round(n,6);
double[] Point(Player p) => [Rounded(p.X), Rounded(p.Y), Rounded(p.Z)];
using var trace = new MemoryStream();
using var samples = new BinaryWriter(trace);
foreach (var hz in new[]{20,30,40,50,60})
foreach (var team in new[]{"cyan","amber"})
for (var slot=0;slot<8;slot++)
foreach (var id in new[]{"sailmakers-loft","harbour-sail-repair-loft"})
{
    var room = world.Rooms.Single(r=>r.Id==id);
    var goal = new BotPoint(room.X,room.Z);
    var other = world.Spawn(team=="cyan" ? "amber" : "cyan",slot);
    var opponent = new BotPoint(other.X,other.Z);
    var route = new BotRoute();
    var actor = new Player("Visitor",team,slot:slot);
    actor.Respawn(world);
    int plans=0, tick=0;
    var contacts = new List<object>();
    trace.SetLength(0);
    for (;tick<120*hz;tick++)
    {
        var now = TimeSpan.FromSeconds(tick/(double)hz);
        if (route.NeedsPlan(now,goal))
        {
            route.Plan(mesh,BotPoint.At(actor),goal,empty,now);
            if (++plans>5 || route.Cells.Count==0)
                throw new InvalidOperationException($"No plan for {id}/{team}/{slot}/{hz}");
            samples.Write(tick);
            samples.Write(route.Cells.Count);
            foreach (var cell in route.Cells) samples.Write(cell);
        }
        route.Steer(actor,mesh,now,null);
        var pos = Point(actor);
        var prior = actor.WallContactSequence;
        actor.Move(1d/hz,world);
        if (!actor.Grounded || !world.CanOccupy(actor.X,actor.Z))
            throw new InvalidOperationException($"Bad movement at {id}/{team}/{slot}/{hz}/{tick}");
        if (actor.WallContactSequence != prior)
        {
            var walls = world.Blocks.Select((block,i)=>(block,i)).Where(x =>
                actor.Y < x.block.H &&
                Math.Abs(actor.X-x.block.X) <= x.block.W/2+Arena.PlayerRadius+1e-9 &&
                Math.Abs(actor.Z-x.block.Z) <= x.block.D/2+Arena.PlayerRadius+1e-9)
                .Select(x=>x.i).ToArray();
            BotPoint? aim = route.Arrived ? null : mesh.Point(route.Cells[route.Cursor]);
            contacts.Add(new {tick, before=pos, after=Point(actor), walls, cursor=route.Cursor, aim});
        }
        // Write the same fields, in the same order, as wheeltrack_checks.cs.
        samples.Write(route.Cursor);
        samples.Write(actor.X);
        samples.Write(actor.Y);
        samples.Write(actor.Z);
        samples.Write(actor.Yaw);
        samples.Write(actor.WallContactSequence);
        if (tick%(hz/10)==0 || route.Arrived)
        {
            samples.Write(mesh.Visible(BotPoint.At(actor),opponent));
            samples.Write(mesh.Visible(opponent,BotPoint.At(actor)));
        }
        if (route.Arrived) break;
    }
    var miss=BotPoint.At(actor).Distance(goal);
    var traceSha256 = Hash(trace.ToArray());
    if (!route.Arrived || miss>.8 || Math.Abs(actor.Y-world.GroundHeight(goal.X,goal.Z))>.35)
        throw new InvalidOperationException($"Missed arrival at {id}/{team}/{slot}/{hz}");
    runs.Add(new {hz,team,slot,target=id,tick,plans,miss=Rounded(miss),contacts,traceSha256});
}
File.WriteAllText(output,JsonSerializer.Serialize(new {assembly,revision=world.MapRevision,runs}));
Console.WriteLine($"{runs.Count} isolated visits at five movement rates.");
