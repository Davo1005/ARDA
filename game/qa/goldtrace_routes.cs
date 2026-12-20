using System.Text.Json;
using PrismYard.Server;

var pub = Path.GetFullPath(args[0]);
var server = RoomDamageReplay.ServerHash(pub);
var world = new WorldCatalog(Path.Combine(pub, "wwwroot")).Get("observatory");
var mesh = await BotNavigationMesh.Load(world);
var block = world.Blocks[7];
var seats = Enumerable.Range(1, 8).SelectMany(i => new[] { $"c{i}", $"a{i}" }).ToArray();
StationaryDamageRoom Room() => new(world, _ => "fitter");
object Pose(string id, Player p) => new {
    id, p.Team, p.Slot, p.X, p.Y, p.Z, p.Yaw, p.TorsoY, p.Crouching, p.Grounded, p.IsMoving,
    p.Model, p.WallContactSequence, p.SpawnSequence, activeSlot=p.Loadout.ActiveSlot, p.ActiveSkinId
};
void Check(bool ok, string why) {
    if (!ok) throw new InvalidDataException(why);
}

var initial = Room();
var roster = seats.ToDictionary(id => id, id => Pose(id,initial[id]));
var rays = new List<object>();
void Edge(string side, int mm, BotPoint start, BotPoint end) {
    var room = Room();
    var c = room["c1"];
    var a = room["a2"];
    var left = new PublishedRouteWalker(world, mesh, c, false);
    var right = new PublishedRouteWalker(world, mesh, a, false);
    left.Walk(start, true);
    right.Walk(end, true);
    Check(BotPoint.At(c).Distance(start)<=.002 && BotPoint.At(a).Distance(end)<=.002,"foot placement");
    foreach (bool reverse in new[] {false,true})
    foreach (bool low in new[] {false,true})
    foreach (bool targetLow in new[] {false,true}) {
        string shooter = reverse ? "a2" : "c1", target = reverse ? "c1" : "a2";
        Player eye = room[shooter], rival = room[target];
        double yaw = Math.Atan2(rival.X-eye.X, rival.Z-eye.Z);
        eye.SetMovementInput(0,0,yaw,low,false);
        rival.SetMovementInput(0,0,yaw+Math.PI,targetLow,false);
        var (ux,uz) = Math.SinCos(yaw);
        Check(Arena.TryTargetDistance(eye,rival,ux,uz,out double length,out double along),"target distance");
        var slope=(rival.TorsoY-eye.TorsoY)/along;
        var hit = world.TracePulse(eye.X,eye.TorsoY,eye.Z,ux,uz,slope,length);
        var sight = mesh.Visible(BotPoint.At(eye),BotPoint.At(rival),eye.TorsoY,rival.TorsoY);
        var reaches = world.PulseReaches(eye,rival);
        var recipient = room.FireAt(eye,yaw,low);
        var entry = Arena.PulseBlockEntry(eye.X,eye.Z,ux,uz,length,block);
        Check(eye.Crouching==low && rival.Crouching==targetLow,"stance");
        Check(reaches==!hit.HasValue && (recipient==target)==reaches && (recipient==null || recipient==target),
              $"Room and pulse disagree {side} {mm} {shooter} {recipient}");
        if (hit.HasValue) Check(entry is {} d && Math.Abs(d-hit.Value.Distance)<1e-6,"different blocker");
        rays.Add(new {side,mm,shooter,target,low,targetLow,observer=Pose(shooter,eye),rival=Pose(target,rival),
                      sight,reaches,recipient,hit=hit?.Distance,impactY=hit?.Y,entry,
                      cyanWalk=left.Ticks,amberWalk=right.Ticks});
    }
}

// Flank lanes are narrower on the west. Reverse each shot with the same feet.
Edge("centre",0,new(-3.24,-2.05),new(1.15,-2.05));
foreach (int mm in new[]{-300,-200,-110,-50,-10,-4,4,10,50,110,200,300}) {
    double near=block.Z-block.D/2-mm*.001;
    Edge("south",mm,new(-3.24,near),new(1.15,near));
    double far=block.Z+block.D/2+mm*.001;
    Edge("north",mm,new(-3.24,far),new(1.15,far));
    foreach(int sign in new[]{-1,1}) {
        double x=block.X+sign*(block.W/2+mm*.001);
        Edge(sign<0?"west":"east",mm,new(x,-6.9),new(x,1.45));
    }
}
File.WriteAllText(args[1],JsonSerializer.Serialize(new {server,world.MapRevision,block,roster,rays},
    new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"{rays.Count} occupied shots");
