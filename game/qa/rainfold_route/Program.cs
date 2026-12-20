using PrismYard.Server;
using System.Security.Cryptography;
using System.Text.Json;

if (args.Length != 2) throw new ArgumentException("Pass a publication and the output JSON file.");
var package = Path.GetFullPath(args[0]);
static string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
var server = Hash(Path.Combine(package,"PrismYard.Server.dll"));
if (server != Hash(typeof(Player).Assembly.Location)) throw new InvalidDataException("Use the matching server.");
var world = new WorldCatalog(Path.Combine(package,"wwwroot")).Get("rain-gardens");
var mesh = await BotNavigationMesh.Load(world);
var cover = world.Frontline!.Cover;

// First walk past the greenhouse door. Return along the same aisle east of
// the covered bed. The direct shortcuts cut through the neighbouring beds.
(string Name, BotPoint At, int? Face)[] route = [
    ("Missing tray", new(11.202,16.793),1),
    ("Greenhouse door",new(8,9.4),null),
    ("Hidden tray",new(-1.32,8.86),2),
    ("East aisle",new(-2.25,13.6),null),
    ("Reverse",new(-5.5,13.95),2)
];
int[] order = [0,1,2,3,4,3,2,1,0];
if (mesh.CanWalk(route[0].At,route[2].At) || mesh.CanWalk(route[2].At,route[4].At))
    throw new InvalidDataException("Expected the direct shortcuts to cross a bed.");
var walks = new List<object>();
var bots = new List<object>();
foreach (var team in new[]{"cyan","amber"})
for (int slot=0;slot<8;slot++)
{
    foreach (var low in new[]{false,true})
    {
        var player = Spawn(team,slot);
        var home = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,low);
        walker.Walk(route[0].At,approach:true);
        int start = walker.Ticks;
        double distance = walker.Metres;
        var contacts = new List<double>();
        var ticks = new List<int>();
        foreach (var index in order)
        {
            var (name,at,face) = route[index];
            if (!mesh.CanWalk(BotPoint.At(player),at))
                throw new InvalidDataException("Blocked before " + name);
            walker.Walk(at);
            ticks.Add(walker.Ticks - start);
            if (face is {} id)
            {
                var b = cover[id];
                var range = BotPoint.At(player).Distance(new(b.X,b.Z));
                var dx = (b.X-player.X)/range;
                var dz = (b.Z-player.Z)/range;
                var limit = Arena.PulseBlockEntry(player.X,player.Z,dx,dz,range,b);
                var first = world.TracePulse(player.X,player.TorsoY,player.Z,dx,dz,0,range);
                if (limit == null || first == null || Math.Abs(limit.Value-first.Value.Distance)>.001)
                    throw new InvalidDataException("Panel obscured at " + name);
                contacts.Add(Round(first.Value.Distance));
            }
        }
        var metres = walker.Metres-distance;
        walker.Walk(home,approach:true);
        walks.Add(new {team,seat=slot+1,low,ticks,metres=Round(metres),contacts,
            totalTicks=walker.Ticks,replans=walker.Replans.Count,error=Round(BotPoint.At(player).Distance(home))});
    }

    // Let each bot choose its own approaches, skipping the player's waypoints.
    var bot = Spawn(team,slot);
    var spawn = BotPoint.At(bot);
    BotPoint[] stops = [route[0].At,route[2].At,route[4].At,route[2].At,route[0].At,spawn];
    var legs = new List<object>();
    foreach (var stop in stops)
    {
        var nav = new BotRoute();
        int plans = 0;
        for (int tick=0;;tick++)
        {
            if (tick>=7200) throw new InvalidDataException($"Bot stalled at {BotPoint.At(bot)} before {stop}");
            var now = TimeSpan.FromSeconds(tick/60d);
            if (tick%24==0 && nav.NeedsPlan(now,stop))
            {
                nav.Plan(mesh,BotPoint.At(bot),stop,new HashSet<int>(),now);
                plans++;
            }
            nav.Steer(bot,mesh,now,null);
            bot.Move(1d/60,world);
            if (!bot.Grounded || !world.CanOccupy(bot.X,bot.Z)) throw new InvalidDataException("Bot off course.");
            if (!nav.Arrived) continue;
            var error = BotPoint.At(bot).Distance(stop);
            if (error>.81) throw new InvalidDataException("Bot missed the stop.");
            legs.Add(new {ticks=tick+1,plans,error=Round(error)});
            break;
        }
    }
    bots.Add(new {team,seat=slot+1,legs});
}

// The 45 mm change in Dripline protects C4 aiming at A6. Report the
// lateral overlap at the east end of the fifth cover at the outer aims.
var c4 = Spawn("cyan",3);
var a6 = Spawn("amber",5);
var planter = cover[4];
var targetRange = BotPoint.At(c4).Distance(BotPoint.At(a6));
var centre = Math.Atan2(a6.X-c4.X,a6.Z-c4.Z);
var corner = new List<object>();
foreach (var offset in new[]{0,378,432,450})
{
    var yaw = centre + (offset == 450 ? Math.Asin(.450/targetRange) : Math.Atan2(offset*.001,targetRange));
    var dx = Math.Sin(yaw);
    var dz = Math.Cos(yaw);
    var near = Arena.PulseBlockEntry(c4.X,c4.Z,dx,dz,targetRange,planter);
    var hit = world.TracePulse(c4.X,c4.TorsoY,c4.Z,dx,dz,0,targetRange);
    var z = c4.Z + (planter.X+planter.W/2-c4.X)*dz/dx;
    var insideMm = 1000*(z-(planter.Z-planter.D/2));
    if (near==null || hit==null || Math.Abs(near.Value-hit.Value.Distance)>.001 || insideMm<=0)
        throw new InvalidDataException("Losing C4 cover at " + offset);
    corner.Add(new {offsetMm=offset,sweep=offset==450?"chord":"legacy",range=Round(near.Value),insideMm=Math.Round(insideMm,6)});
}

var report = new {
    world=world.Key,world.MapRevision,serverSha256=server,tickRate=60,
    path=route.Select(r=>new {r.Name,r.At,coverIndex=r.Face}),order,
    method="Player paths run both ways via the marked stops. Ticks start at the missing tray. Contacts are first native cover distances in metres at the five panel visits. Bots independently plan to stops 0,2,4,2,0 then spawn.",
    cornerMethod="Positive values measure mm inside the fifth planter at its east face. This centre and edge geometry check supplements the full room damage replay.",
    walks,bots,corner
};
Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(args[1]))!);
File.WriteAllText(args[1],JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web))+"\n");
Console.WriteLine($"Rain Gardens: {walks.Count} tray circuits, {bots.Count} bot circuits and {corner.Count} corner checks.");
Player Spawn(string team,int slot)
{
    var player = new Player("Tray runner",team,slot:slot);
    player.Respawn(world);
    return player;
}
static double Round(double n) => Math.Round(n,4);
