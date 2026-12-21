using System.Text.Json;
using PrismYard.Server;

if(args[0]=="--cinder-room-damage") {
    if(!CinderRoomDamage.Write(args[1],args[2],args[3])) throw new InvalidDataException("opening shots");
    return;
}

var pub = Path.GetFullPath(args[0]);
var server = RoomDamageReplay.ServerHash(pub);
var world = new WorldCatalog(Path.Combine(pub, "wwwroot")).Get("cinder-library");
var mesh = await BotNavigationMesh.Load(world);
var block = world.Blocks[15];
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
        Check(sight==reaches && reaches==(mm>0),"sight and shot");
        rays.Add(new {side,mm,shooter,target,low,targetLow,observer=Pose(shooter,eye),rival=Pose(target,rival),
                      sight,reaches,recipient,hit=hit?.Distance,impactY=hit?.Y,entry,
                      cyanWalk=left.Ticks,amberWalk=right.Ticks});
    }
}
foreach (var (name,x) in new[]{("print",4.818),("west-leaf",3.382),("seam",4.1)})
    Edge(name,0,new(x,24.10),new(x,29.10));
foreach(int mm in new[]{-180,-40,-4,4,40,180}) {
    foreach(int d in new[]{-1,1}) {
        var x=block.X+d*(block.W/2+mm*.001);
        var z=block.Z+d*(block.D/2+mm*.001);
        Edge(d<0?"west":"east",mm,new(x,24.10),new(x,29.10));
        Edge(d<0?"south":"north",mm,new(1.60,z),new(6.60,z));
    }
}
Console.WriteLine($"{rays.Count} room shots");
var visits=new List<object>();
foreach (string id in seats) {
    var actor=Room()[id];
    foreach (var goal in new BotPoint[]{new(4,28),new(4,25),new(4,28)}) {
        var route=new BotRoute();
        var trace=new List<object>();
        var firstWall=actor.WallContactSequence;
        for (int i=0;i<1800;i++) {
            var now=TimeSpan.FromSeconds(i/60d);
            if(route.NeedsPlan(now,goal))
                route.Plan(mesh,BotPoint.At(actor),goal,new HashSet<int>(),now);
            route.Steer(actor,mesh,now,null);
            actor.Move(1d/60,world);
            Check(actor.Grounded && world.CanOccupy(actor.X,actor.Z),"route footprint");
            trace.Add(new {actor.X,actor.Y,actor.Z,actor.Yaw,cursor=route.Cursor});
            if(route.Arrived)break;
        }
        var end=BotPoint.At(actor);
        Check(route.Arrived,$"{id} route to {goal} ends {end}");
        visits.Add(new {id,goal,end,ticks=trace.Count,contacts=actor.WallContactSequence-firstWall,
            trace=Convert.ToHexStringLower(System.Security.Cryptography.SHA256.HashData(JsonSerializer.SerializeToUtf8Bytes(trace)))});
    }
}
Console.WriteLine($"{visits.Count} navigation legs");
var runs=new List<object>();
foreach (string id in new[]{"c1","a2"})
foreach (bool low in new[]{false,true})
foreach (int side in new[]{1,-1}) {
    string observer=id=="c1"?"a2":"c1";
    int sign=id=="c1"?1:-1;
    var room=Room();
    var actor=room[id];
    var eye=room[observer];
    var walker=new PublishedRouteWalker(world,mesh,actor,low);
    new PublishedRouteWalker(world,mesh,eye,false).Walk(new(4.818,side>0?30.3:23.70),true);
    var z=block.Z+side*(block.D/2+.47);
    walker.Walk(new(4.10-sign*2.45,z),true);
    var start=actor.WallContactSequence;
    var frames=new List<object>();
    for (int tick=0;tick<200;tick++){
        actor.SetMovementInput(1,0,sign*Math.PI/2,low,false);
        actor.Move(1d/60,world);
        Check(actor.Grounded && actor.Crouching==low && world.CanOccupy(actor.X,actor.Z),"moving footprint");
        Check(actor.WallContactSequence==start,"rack contact");
        var sight=mesh.Visible(BotPoint.At(eye),BotPoint.At(actor),eye.TorsoY,actor.TorsoY);
        eye.SetMovementInput(0,0,Math.Atan2(actor.X-eye.X,actor.Z-eye.Z),false,false);
        Check(sight && world.PulseReaches(eye,actor) &&
            mesh.Visible(BotPoint.At(actor),BotPoint.At(eye),actor.TorsoY,eye.TorsoY),"blocked walk");
        frames.Add(new {tick,actor=Pose(id,actor),sight});
        if(sign*(actor.X-4.10)>2.45)break;
    }
    Check(frames.Count<200,"rack walk incomplete");
    runs.Add(new {id,low,side,eye=Pose(observer,eye),frames});
}
Console.WriteLine($"{runs.Count} close traversals");
var report=new {server,world.MapRevision,block,roster,rays,visits,runs};
File.WriteAllText(args[1],JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web)));
