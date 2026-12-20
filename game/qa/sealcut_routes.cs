using System.Text.Json;
using PrismYard.Server;

// Stance controls at actual feet on the kitchen and repair-yard routes.
var pub=Path.GetFullPath(args[0]);
var world=new WorldCatalog(Path.Combine(pub,"wwwroot")).Get("tokyo");
var nav=await BotNavigationMesh.Load(world);
var server=RoomDamageReplay.ServerHash(pub);
var rows=new List<object>();
var seats=Enumerable.Range(1,8).SelectMany(i=>new[]{$"c{i}",$"a{i}"}).ToArray();
object Pose(string id,Player p)=>new {
    id,p.Team,p.Slot,p.X,p.Y,p.Z,p.Yaw,p.TorsoY,p.Crouching,p.Grounded,p.IsMoving,
    p.Model,p.WallContactSequence,p.SpawnSequence,activeSlot=p.Loadout.ActiveSlot,p.ActiveSkinId
};
void Check(string name,BotPoint left,BotPoint right,bool clear=true) {
    var room=new StationaryDamageRoom(world,_=>"fitter");
    foreach(var (seat,goal) in new[]{("c1",left),("a1",right)}){
        var body=room[seat];
        if(!world.CanOccupy(goal.X,goal.Z))throw new InvalidDataException($"Bad point {name} {goal}");
        var walk=new PublishedRouteWalker(world,nav,body,false);
        if(goal.Z==-10.425) {
            walk.Walk(new(goal.X,-11.36),approach:true);
            walk.Walk(goal);
        } else walk.Walk(goal,approach:true);
        if(!body.Grounded||BotPoint.At(body).Distance(goal)>.002)throw new InvalidDataException("Walk "+name);
    }
    foreach(var (src,dst) in new[]{("c1","a1"),("a1","c1")})
    foreach(bool low in new[]{false,true})
    foreach(bool targetLow in new[]{false,true}) {
        var p=room[src];var q=room[dst];
        var yaw=Math.Atan2(q.X-p.X,q.Z-p.Z);
        p.SetMovementInput(0,0,yaw,low,false);
        q.SetMovementInput(0,0,yaw+Math.PI,targetLow,false);
        if(p.Crouching!=low||q.Crouching!=targetLow)throw new InvalidDataException("Stance");
        var roster=seats.ToDictionary(x=>x,x=>Pose(x,room[x]));
        var sight=nav.Visible(BotPoint.At(p),BotPoint.At(q),p.TorsoY,q.TorsoY);
        var reaches=world.PulseReaches(p,q);
        var (ux,uz)=Math.SinCos(yaw);
        if(!Arena.TryTargetDistance(p,q,ux,uz,out double entry,out double along))
            throw new InvalidDataException("Aim");
        var hit=world.TracePulse(p.X,p.TorsoY,p.Z,ux,uz,(q.TorsoY-p.TorsoY)/along,entry);
        var recipient=room.FireAt(p,yaw,low);
        if(sight!=clear||reaches!=clear||hit.HasValue==clear||recipient!=(clear?dst:null))
            throw new InvalidDataException($"Changed shot {name} {src} {recipient} {hit}");
        rows.Add(new {name,src,dst,low,targetLow,yaw,roster,sight,reaches,entry,first=hit?.Distance,recipient});
    }
}
Check("shop",new(48.75,-1.52),new(48.75,-5.05));
Check("booth",new(47.95,-5.6),new(50.65,-5.6));
Check("lantern",new(48.75,-3.66),new(53.075,-3.66));
Check("aisle",new(53.075,-3.66),new(53.075,-11.36));
Check("lane-wall",new(48.75,-5.05),new(53.075,-5.05),false);
Check("gate",new(53.075,-11.36),new(48.75,-11.36));
Check("yard",new(44.71,-11.36),new(48.75,-11.36));
Check("crossing",new(53.075,-11.36),new(44.71,-11.36));
Check("east-post",new(53.075,-13.05),new(48.75,-13.05),false);
Check("west-post",new(44.71,-13.05),new(48.75,-13.05),false);
Check("kitchen-wall",new(48.75,-11.36),new(48.75,-5.05),false);
foreach(int i in Enumerable.Range(-4,9)) {
    Check($"letter-gate-{i}",new(53.075,-11.36),new(50.16+.22*i,-10.425));
    Check($"letter-wall-{i}",new(48.75,-11.36),new(48.72+.1*i,-10.425));
}
File.WriteAllText(args[1],JsonSerializer.Serialize(new {server,world.MapRevision,rows},new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"{rows.Count} directed room shots");
