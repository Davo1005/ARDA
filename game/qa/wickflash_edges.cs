// Issue a single shot in an occupied room at each archived camera position.
// Read the two actual public snapshots, including endpoint, slot and magazine.
using PrismYard.Server;
using System.Runtime.CompilerServices;
using System.Text.Json;
using System.Text.Json.Nodes;

var package=args[0];
var server=RoomDamageReplay.ServerHash(package);
var worlds=new WorldCatalog(Path.Combine(package,"wwwroot"));
var inputs=JsonNode.Parse(File.ReadAllText(args[1]))!.AsObject();
var output=new Dictionary<string,object>();
foreach(var (key,node) in inputs){
    var q=node!;
    var world=worlds.Get(q["world"]!.ToString());
    var fixture=new StationaryDamageRoom(world,_=>q["model"]!.ToString());
    var room=Source(fixture);
    var aliases=new Dictionary<string,string>();
    for(int n=1;n<=8;n++)foreach(string team in new[]{"c","a"}){
        string label=team+n;
        aliases.Add(fixture[label].Id,label);
    }
    foreach(var s in q["seats"]!.AsArray()){
        var p=fixture[s!["id"]!.ToString()];
        X(p)=s["x"]!.GetValue<double>(); Z(p)=s["z"]!.GetValue<double>();
        Movement(p).ResetOnSpawn(world,p.X,p.Z);
        p.SetMovementInput(0,0,s["yaw"]!.GetValue<double>(),false,false);
        if(Math.Abs(p.Y-s["y"]!.GetValue<double>())>1e-7 || !world.CanOccupy(p.X,p.Z))
            throw new InvalidDataException(key+" position "+p.Id);
    }
    var path=new List<object>();
    if(q["cross"] is {} sign){
        var runner=fixture["c2"];
        runner.SetInput(sign.GetValue<int>(),0,-Math.PI/2);
        for(int t=0;t<=6;t++){
            if(t!=0)runner.Move(1d/60,world);
            if(runner.WallContactSequence!=0)throw new InvalidDataException("C2 collision");
            path.Add(new{tick=t,players=new {c2=new{id="c2",x=runner.X,y=runner.Y,z=runner.Z,yaw=runner.Yaw,
                grounded=true,isMoving=t>0,spawnSequence=runner.SpawnSequence}}});
        }
        if(Math.Abs(runner.X-22)<.1)throw new InvalidDataException("C2 still");
    }
    var actor=fixture[q["seat"]!.ToString()];
    int slot=q["slot"]!.GetValue<int>();
    actor.Loadout.Equip(slot);
    JsonArray Public(){
        var data=JsonSerializer.SerializeToNode(Players(room,TimeSpan.Zero),new JsonSerializerOptions(JsonSerializerDefaults.Web))!.AsArray();
        foreach(var raw in data){
            var p=raw!;
            p["id"]=aliases[p["id"]!.ToString()];
            if(p["lastLongUse"] is JsonObject u){
                u["sourceId"]=aliases[u["sourceId"]!.ToString()];
                if(u["targetId"] is {} tid)u["targetId"]=aliases[tid.ToString()];
            }
        }
        return data;
    }
    var prior=Public();
    room.Apply(actor,new ClientCommand("pulse",null,null,null));
    var now=Public();
    var shooter=now.Single(p=>p!["id"]!.ToString()==q["seat"]!.ToString())!;
    var use=shooter["lastLongUse"]??throw new InvalidDataException(key+" shot rejected");
    if(use["targetId"]?.ToString()!=q["victim"]?.ToString() ||
       use["slot"]!.GetValue<int>()!=slot || actor.Loadout.PulseSequence!=1)
        throw new InvalidDataException(key+" unexpected shot "+use.ToJsonString());
    output[key]=new {world.MapRevision,prior,now,path};
}
File.WriteAllText(args[2],JsonSerializer.Serialize(new {server,output},new JsonSerializerOptions(JsonSerializerDefaults.Web)));

[UnsafeAccessor(UnsafeAccessorKind.Field,Name="room")]
static extern ref GameRoom Source(StationaryDamageRoom fixture);
[UnsafeAccessor(UnsafeAccessorKind.Method,Name="SnapshotPlayers")]
static extern object[] Players(GameRoom room, TimeSpan elapsed);
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="<X>k__BackingField")]
static extern ref double X(Player player);
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="<Z>k__BackingField")]
static extern ref double Z(Player player);
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="movement")]
static extern ref MovementPhysics Movement(Player player);
