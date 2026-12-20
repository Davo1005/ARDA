using System.Runtime.CompilerServices;
using System.Text.Json;
using PrismYard.Server;

// Each lateral sample starts from rest in a fresh 16-seat room. Keep the
// original off-centre aim measured perpendicular to the current target line.
var server = RoomDamageReplay.ServerHash(args[0]);
var world = new WorldCatalog(Path.Combine(args[0], "wwwroot")).Get("yerevan");
var rows = new Dictionary<string, object>();
foreach (var (site, subject, x, z, tx, tz, offset) in new[] {
    ("north", "c1", -34.99, 61.25, -36.55, 57.15, .44),
    ("shelf", "a1", -42.60, 53.60, -36.55, 55.99, .40)
})
foreach (var stance in new[]{"SS","SC","CS","CC"})
foreach (int step in new[]{-5,-1}.Concat(Enumerable.Range(0,13))) {
    var room = new StationaryDamageRoom(world, _ => "wayfinder");
    var id = subject=="c1" ? "a1" : "c1";
    var player = room[id]; var rival = room[subject];
    Place(player, x, z); Place(rival, tx, tz);
    bool low = stance[0]=='C';
    double original = Math.Atan2(tx-x,tz-z);
    rival.SetMovementInput(0,0,original+Math.PI,stance[1]=='C',false);
    player.SetMovementInput(0,Math.Sign(step),original,low,false);
    for(int i=0; i<Math.Abs(step); i++) player.Move(1.0/60,world);
    double gap = double.Hypot(tx-player.X,tz-player.Z);
    double centre = Math.Atan2(tx-player.X,tz-player.Z);
    double yaw = centre+Math.Asin(offset/gap);
    var centreVictim = room.FireAt(player,centre,low);
    var victim = room.FireAt(player,yaw,low);
    if(!world.CanOccupy(player.X,player.Z) || player.Loadout.ActiveSlot!=19 ||
       (victim != null && victim!=subject) || (centreVictim != null && centreVictim!=subject))
        throw new InvalidOperationException("Unexpected pose or recipient");
    rows[$"{site}/{stance}/{step}"] = new {
        id,subject,x=player.X,y=player.Y,z=player.Z, yaw=player.Yaw, centre, offset,
        tx=rival.X,ty=rival.Y,tz=rival.Z, heading=rival.Yaw, stance, step,
        shiftMm=1000*Math.Sign(step)*double.Hypot(x-player.X,z-player.Z),
        victim,centreVictim,contacts=player.WallContactSequence
    };
}
File.WriteAllText(args[1],JsonSerializer.Serialize(new{server,world.MapRevision,radius=Arena.PlayerRadius,rows},
    new JsonSerializerOptions(JsonSerializerDefaults.Web)));

void Place(Player p,double x,double z){
    if(!world.CanOccupy(x,z)) throw new InvalidOperationException("Invalid seat");
    X(p)=x; Z(p)=z;
    Motion(p).ResetOnSpawn(world,x,z);
}

[UnsafeAccessor(UnsafeAccessorKind.Field, Name="<X>k__BackingField")]
static extern ref double X(Player p);
[UnsafeAccessor(UnsafeAccessorKind.Field, Name="<Z>k__BackingField")]
static extern ref double Z(Player p);
[UnsafeAccessor(UnsafeAccessorKind.Field, Name="movement")]
static extern ref MovementPhysics Motion(Player p);
