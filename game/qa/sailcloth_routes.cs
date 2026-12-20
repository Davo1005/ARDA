using System.Text.Json;
using PrismYard.Server;

var pub=Path.GetFullPath(args[0]);
var server=RoomDamageReplay.ServerHash(pub);
var world=new WorldCatalog(Path.Combine(pub,"wwwroot")).Get("cape-town");
var mesh=await BotNavigationMesh.Load(world);
var walk=new List<object>();
var bots=new List<object>();
var output=args[1];
var opts=new JsonSerializerOptions(JsonSerializerDefaults.Web);
void Check(bool success,string msg){ if(!success)throw new InvalidDataException(msg); }
(BotPoint p,double h,string id)[] Route(string side) {
    (BotPoint p,double h,string id)[] quay=[
        (new(-19,-25),0,"quay"),(new(-19,-24),0,"foot"),(new(-19,-21),.8,"half"),
        (new(-19,-18),1.6,"door"),(new(-19,-16.4),1.6,"inside")];
    (BotPoint p,double h,string id)[] market=[
        (new(-12,-8.9),0,"market"),(new(-14.2,-8.9),0,"foot"),(new(-16.6,-8.9),.8,"half"),
        (new(-19,-8.9),1.6,"top"),(new(-20.15,-8.9),1.6,"landing"),
        (new(-20.15,-10),1.6,"door"),(new(-20.15,-12.1),1.6,"inside")];
    return [..(side=="quay"?quay:market),(new(-17.9,-14),1.6,"cutting floor"),
            (new(-17,-12.33),1.6,"repair"),(new(-17,-11.94),1.6,"bench")];
}
var rays=new List<object>();
var skipped=new List<string>();
void Trace(string name,BotPoint left,BotPoint right,bool roomTest=false){
    if(!world.CanOccupy(left.X,left.Z)||!world.CanOccupy(right.X,right.Z)){
        skipped.Add(name);
        return;
    }
    StationaryDamageRoom? room=null;
    if(roomTest){
        room=new StationaryDamageRoom(world,_=>"fitter");
        for(int i=2;i<=8;i++)foreach(var side in new[]{"c","a"})room.OmitBeforeFirstShot(side+i);
        new PublishedRouteWalker(world,mesh,room["c1"],false).Walk(left,true);
        new PublishedRouteWalker(world,mesh,room["a1"],false).Walk(right,true);
    }
    foreach(bool reverse in new[]{false,true})
    foreach(bool low in new[]{false,true})
    foreach(bool otherLow in new[]{false,true}){
        var p=reverse?right:left;
        var q=reverse?left:right;
        string shooter=reverse?"a1":"c1",target=reverse?"c1":"a1";
        if(room!=null){
            p=BotPoint.At(room[shooter]);
            q=BotPoint.At(room[target]);
        }
        double y=world.GroundHeight(p.X,p.Z)+1.21-(low?.38:0);
        double h=world.GroundHeight(q.X,q.Z)+1.21-(otherLow?.38:0);
        double range=p.Distance(q),yaw=Math.Atan2(q.X-p.X,q.Z-p.Z);
        var (ux,uz)=Math.SinCos(yaw);
        var slope=(h-y)/range;
        var length=range-Arena.PlayerRadius;
        if(room!=null){
            room[shooter].SetMovementInput(0,0,yaw,low,false);
            room[target].SetMovementInput(0,0,yaw+Math.PI,otherLow,false);
            Check(Arena.TryTargetDistance(room[shooter],room[target],ux,uz,out length,out var along),"lost cylinder");
            Check(Math.Abs(y-room[shooter].TorsoY)<1e-6&&Math.Abs(h-room[target].TorsoY)<1e-6,"torso mismatch");
            slope=(h-y)/along;
        }
        var hit=world.TracePulse(p.X,y,p.Z,ux,uz,slope,length);
        var visible=mesh.Visible(p,q,y,h);
        string? recipient=room?.FireAt(room[shooter],yaw,low);
        if(room!=null)Check((recipient==target)==(hit==null),"shot disagreement "+name);
        int[] faces=hit is {} b?world.Blocks.Select((solid,i)=>(solid,i))
             .Where(v=>Arena.PulseBlockEntry(p.X,p.Z,ux,uz,length,v.solid) is {} f && Math.Abs(f-b.Distance)<1e-6)
             .Select(v=>v.i).ToArray():[];
        rays.Add(new{name,reverse,low,otherLow,roomTest,recipient,visible,faces,range,length,hit=hit?.Distance,impactY=hit?.Y,
            start=new[]{p.X,y,p.Z},end=new[]{p.X+length*ux,y+length*slope,p.Z+length*uz}});
    }
}
Trace("machine",new(-17.43,-12.33),new(-17.43,-8.9),true);
Trace("bench",new(-17,-12.33),new(-17,-8.9),true);
Trace("inside",new(-20.15,-12.1),new(-15.7,-12.1),true);
Trace("quay-door",new(-19,-25),new(-19,-14),true);
Trace("market-door",new(-20.15,-8.9),new(-20.15,-14),true);
Trace("quay-rail",new(-22.2,-23.4),new(-19,-23.4),true);
Trace("market-rail",new(-13.2,-7.1),new(-16.8,-8.9),true);
Trace("lane-window",new(-15.45,-13.55),new(-11.8,-13.55),true);
Trace("water-window",new(-20.65,-13.55),new(-22.18,-13.55),true);
for(int i=1;i<60;i++){
    var z=-24+i*.1;
    Trace("west-"+i,new(-22.2,z),new(-19,z));
    Trace("east-"+i,new(-16,z),new(-19,z));
}
for(int i=1;i<48;i++){
    var x=-14.2-i*.1;
    Trace("north-"+i,new(-13.2,-7.1),new(x,-8.9));
}
File.WriteAllText(args[1].Replace("-local.json","-rays.json"),JsonSerializer.Serialize(new{rays,skipped},opts));
Console.WriteLine($"Rays: {rays.Count}, skipped pairs: {skipped.Count}");

foreach(var team in new[]{"cyan","amber"})
foreach(var crouch in new[]{false,true})
foreach(var from in new[]{"quay","market"}){
    var actor=new Player("Sail worker",team);
    actor.Respawn(world);
    var spawn=BotPoint.At(actor);
    var walker=new PublishedRouteWalker(world,mesh,actor,crouch);
    var path=Route(from);
    walker.Walk(path[0].p,approach:true);
    var stops=new List<object>();
    var frames=new List<double[]>();
    int walls=actor.WallContactSequence;
    double minGap=999;
    void Capture(){
        var floor=world.GroundHeight(actor.X,actor.Z);
        Check(actor.Grounded&&Math.Abs(actor.Y-floor)<.001&&world.CanOccupy(actor.X,actor.Z)
                && actor.Crouching==crouch,"lost footing");
        foreach(var solid in world.Blocks){
            var dx=Math.Max(0,Math.Abs(solid.X-actor.X)-solid.W/2);
            var dz=Math.Max(0,Math.Abs(solid.Z-actor.Z)-solid.D/2);
            minGap=Math.Min(minGap,double.Hypot(dx,dz)-Arena.PlayerRadius);
        }
        frames.Add([frames.Count,actor.X,actor.Y,actor.Z,actor.Yaw]);
    }
    Capture();
    foreach(var returning in new[]{false,true}){
        foreach(var (point,y,id)in returning?path.Reverse().Skip(1):path){
            int start=actor.WallContactSequence;
            for(int i=0;BotPoint.At(actor).Distance(point)>.002;i++){
                Check(i<1200,$"stuck at {BotPoint.At(actor)} before {id}");
                var range=BotPoint.At(actor).Distance(point);
                actor.SetMovementInput(Math.Min(1,range*4),0,Math.Atan2(point.X-actor.X,point.Z-actor.Z),crouch,false);
                actor.Move(1d/60,world);
                Capture();
            }
            Check(Math.Abs(actor.Y-y)<.002,"height "+id);
            stops.Add(new{id,returning,tick=frames.Count-1,point,expectedY=y,actor.X,actor.Y,actor.Z,contacts=actor.WallContactSequence-start});
        }
    }
    var bump=actor.WallContactSequence-walls;
    Check(bump==(crouch?0:1),"unexpected contact count at bench");
    walker.Walk(spawn,approach:true);
    var error=BotPoint.At(actor).Distance(spawn);
    walk.Add(new{team,crouch,from,spawn,approachAndHomeTicks=walker.Ticks,error,bump,minGap,stops,samples=frames});
}
void Save()=>File.WriteAllText(output,JsonSerializer.Serialize(new{server,world.MapRevision,walk,bots},opts));
Save();
Console.WriteLine("Sail Loft: eight real walks and returns");
foreach(var team in new[]{"cyan","amber"})
for(int seat=0;seat<8;seat++)
foreach(var from in new[]{"quay","market"}){
    var actor=new Player("Sail patrol",team,slot:seat);
    actor.Respawn(world);
    var spawn=BotPoint.At(actor);
    var plan=Route(from).Select(r=>r.p).SkipLast(1).ToArray();
    var legs=new List<object>();
    foreach(var goal in plan.Concat(plan.Reverse().Skip(1)).Append(spawn)){
        var route=new BotRoute();
        int attempts=0;
        var start=BotPoint.At(actor);
        var walls=actor.WallContactSequence;
        for(int tick=0;;tick++){
            Check(tick<7200,$"stalled {team} {seat}, {from} {BotPoint.At(actor)} to {goal}");
            var now=TimeSpan.FromSeconds(tick/60d);
            if(tick%24==0&&route.NeedsPlan(now,goal)){
                route.Plan(mesh,BotPoint.At(actor),goal,new HashSet<int>(),now);
                attempts++;
            }
            route.Steer(actor,mesh,now,null);
            actor.Move(1d/60,world);
            Check(actor.Grounded&&world.CanOccupy(actor.X,actor.Z),"bot footing");
            if(!route.Arrived)continue;
            var end=BotPoint.At(actor);
            var error=end.Distance(goal);
            Check(error<.81,"bot missed request");
            legs.Add(new{goal,start,end,actor.Y,ticks=tick+1,attempts,error,walls=actor.WallContactSequence-walls});
            break;
        }
    }
    bots.Add(new{team,seat=seat+1,from,legs});
}
Save();
Console.WriteLine("32 released steering circuits");
await SpindleReturn.Write(pub,args[2]);
