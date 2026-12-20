using System.Text.Json;
using PrismYard.Server;

// Rebuild the two racers from native steering inputs in a fresh 16-seat room for each tick.
var pub = Path.GetFullPath(args[0]);
var server = RoomDamageReplay.ServerHash(pub);
var world = new WorldCatalog(Path.Combine(pub,"wwwroot")).Get("opal-viaduct");
var mesh = await BotNavigationMesh.Load(world);
var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY == s.EndY && s.StartY > 0);
var seats = Enumerable.Range(1,8).SelectMany(i=>new[]{$"c{i}",$"a{i}"}).ToArray();
StationaryDamageRoom Room() => new(world,_=>"fitter");
object Pose(string id,Player p)=>new {
    id,p.Team,p.Slot,p.X,p.Y,p.Z,p.Yaw,p.TorsoY,p.Crouching,p.Grounded,p.IsMoving,
    p.Model,p.WallContactSequence,p.SpawnSequence,activeSlot=p.Loadout.ActiveSlot,p.ActiveSkinId
};
var initial=Room();
var roster=seats.ToDictionary(id=>id,id=>Pose(id,initial[id]));
var rows=new List<object>();
void Walk(Player p,bool markA,int ticks){
    var route=new BotRoute();
    var goal=new BotPoint(deck.X,deck.Z+deck.Depth*(markA?-.25:.25));
    for(int tick=0;tick<ticks;tick++){
        var now=TimeSpan.FromSeconds(tick/60d);
        if(route.NeedsPlan(now,goal))
            route.Plan(mesh,BotPoint.At(p),goal,new HashSet<int>(),now);
        route.Steer(p,mesh,now,null);
        p.Move(1d/60,world);
        if(!p.Grounded || !world.CanOccupy(p.X,p.Z))throw new InvalidDataException("Route footprint");
    }
}

foreach(var (cyan,amber) in new[]{("c8","a8"),("c8","a1"),("c8","a3"),("c6","a7"),("c7","a6"),
                                  ("c4","a6"),("c3","a6"),("c6","a1"),("c4","a8")})
foreach(bool cyanA in new[]{true,false}) {
    int[] ticks=(cyan,amber) switch {
        ("c8","a8") => [8,9,..Enumerable.Range(37,14),88,89,100,101,431,432],
        ("c8","a1") => [3,4,8,45,46,92,93,103,104,318,319],
        ("c8","a3") => [104,105,106,111,112,113,433,434],
        ("c6","a7") => [388,389,390],
        ("c7","a6") => [25,26],
        ("c4","a6") => cyanA?[289,290]:[301,302],
        ("c3","a6") => [234,235,236],
        ("c6","a1") => [548,549,550],
        ("c4","a8") => [403,404,405],
        _ => throw new InvalidDataException()
    };
    foreach(int tick in ticks){
        var room=Room();
        Walk(room[cyan],cyanA,tick);
        Walk(room[amber],!cyanA,tick);
        var movers=new[]{cyan,amber}.ToDictionary(id=>id,id=>Pose(id,room[id]));
        var shots=new List<object>();
        foreach(var (src,dst) in new[]{(cyan,amber),(amber,cyan)})
        foreach(bool eyeLow in new[]{false,true})
        foreach(bool targetLow in new[]{false,true}) {
            var p=room[src];
            var q=room[dst];
            var yaw=Math.Atan2(q.X-p.X,q.Z-p.Z);
            p.SetMovementInput(0,0,yaw,eyeLow,false);
            q.SetMovementInput(0,0,q.Yaw,targetLow,false);
            if(p.Crouching!=eyeLow || q.Crouching!=targetLow)throw new InvalidDataException("Stance");
            var sight=mesh.Visible(BotPoint.At(p),BotPoint.At(q),p.TorsoY,q.TorsoY);
            var reaches=world.PulseReaches(p,q);
            var actual=room.FireAt(p,yaw,eyeLow);
            shots.Add(new {src,dst,yaw,eyeLow,targetLow,sight,reaches,actual});
        }
        rows.Add(new {cyan,amber,mark=cyanA?"A":"B",tick,movers,shots});
    }
}
File.WriteAllText(args[1],JsonSerializer.Serialize(new {server,world.MapRevision,roster,rows},
    new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"{rows.Count} occupied pairs, {rows.Count*8} accepted shots");
