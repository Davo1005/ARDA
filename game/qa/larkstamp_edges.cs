using System.Runtime.CompilerServices;
using System.Text.Json;
using PrismYard.Server;

// Keep Gatefoil's measured observer path. At the same time, let the target
// step toward daylight on its own left, across the same world-space axis.
var roomData = JsonDocument.Parse(File.ReadAllText(args[1])).RootElement;
var server = RoomDamageReplay.ServerHash(args[0]);
var world = new WorldCatalog(Path.Combine(args[0],"wwwroot")).Get("yerevan");
var rows = new Dictionary<string,object>();
foreach (var point in roomData.GetProperty("rows").EnumerateObject()) {
    var frame = point.Value;
    int step = frame.GetProperty("step").GetInt32();
    if(step<0 || step>6) continue;
    var source = roomData.GetProperty("rows").GetProperty(point.Name[..^1]+"0");
    double Get(string name) => source.GetProperty(name).GetDouble();
    var stance = source.GetProperty("stance").GetString()!;
    var id = source.GetProperty("id").GetString()!;
    var subject = source.GetProperty("subject").GetString()!;
    var room = new StationaryDamageRoom(world, _ => "wayfinder");
    var player=room[id]; var rival=room[subject];
    Set(player,Get("x"),Get("z")); Set(rival,Get("tx"),Get("tz"));
    double original=Get("centre"),offset=Get("offset");
    player.SetMovementInput(0,1,original,stance[0]=='C',false);
    rival.SetMovementInput(0,-1,Get("heading"),stance[1]=='C',false);
    for(int i=0;i<step;i++){
        player.Move(1.0/60,world);
        rival.Move(1.0/60,world);
    }
    if (player.X!=frame.GetProperty("x").GetDouble() || player.Z!=frame.GetProperty("z").GetDouble()
        || !world.CanOccupy(rival.X,rival.Z) || rival.WallContactSequence!=0)
        throw new InvalidOperationException("Unexpected step "+point.Name);
    double centre=Math.Atan2(rival.X-player.X,rival.Z-player.Z);
    double gap=double.Hypot(rival.X-player.X,rival.Z-player.Z);
    var centreVictim=room.FireAt(player,centre,stance[0]=='C');
    var victim=room.FireAt(player,centre+Math.Asin(offset/gap),stance[0]=='C');
    rows[point.Name]=new {
        id,subject,x=player.X,y=player.Y,z=player.Z,yaw=player.Yaw,centre,offset,
        tx=rival.X,ty=rival.Y,tz=rival.Z,heading=rival.Yaw,stance,step,
        shiftMm=1000*double.Hypot(player.X-Get("x"),player.Z-Get("z")),
        rivalMm=1000*double.Hypot(rival.X-Get("tx"),rival.Z-Get("tz")),
        victim,centreVictim
    };
}
File.WriteAllText(args[2],JsonSerializer.Serialize(new{server,world.MapRevision,radius=Arena.PlayerRadius,rows},
    new JsonSerializerOptions(JsonSerializerDefaults.Web)));

void Set(Player p,double x,double z){
    X(p)=x; Z(p)=z;
    Motion(p).ResetOnSpawn(world,x,z);
}
[UnsafeAccessor(UnsafeAccessorKind.Field, Name="<X>k__BackingField")]
static extern ref double X(Player p);
[UnsafeAccessor(UnsafeAccessorKind.Field, Name="<Z>k__BackingField")]
static extern ref double Z(Player p);
[UnsafeAccessor(UnsafeAccessorKind.Field, Name="movement")]
static extern ref MovementPhysics Motion(Player p);
