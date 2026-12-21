using PrismYard.Server;
using System.Text.Json;

// These are independent occupied-room samples. The moving player has a
// standing approach or crouches for the entire approach.
if (args.Length != 2) throw new ArgumentException("Use PUBLICATION OUTPUT_JSON.");
var publication = Path.GetFullPath(args[0]);
var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("harbor");
var models = new[] { "wayfinder", "fitter", "signal" };
var seats = Enumerable.Range(1,8).SelectMany(i => new[] { "c"+i, "a"+i }).ToArray();
var initial = new StationaryDamageRoom(world, _ => "wayfinder");
var roster = seats.ToDictionary(s => s, s => Pose(initial[s],s));
var routes = new List<object>();
var offsets = new Dictionary<string,int[]> {
    ["c2"]=[-4499,-429,-428,0,4499],
    ["a3"]=[-4499,0,1343,1344,3101,3102,4499],
    ["c7"]=[-4499,0,1028,1029,4499],
    ["a8"]=[-4499,0,1028,1029,4499]
};
foreach (var (cyan, amber) in new[] { ("c2","a3"), ("c7","a8") })
foreach (var (source, target) in new[] { (cyan,amber), (amber,cyan) })
foreach (var sModel in models)
foreach (var tModel in models)
foreach (var sourceLow in new[] {false,true})
foreach (var targetLow in new[] {false,true})
foreach (var lowWalk in new[] {false,true})
{
    if (lowWalk && !(source==cyan ? sourceLow : targetLow)) continue;
    var frames = new List<object>();
    var shots = new List<string?[]>();
    for (var tick=0; tick<=24; tick++)
    {
        var room = new StationaryDamageRoom(world, key =>
            key==source ? sModel : key==target ? tModel : "wayfinder");
        var walker = room[cyan];
        for (int t=0; t<tick; t++)
        {
            walker.SetMovementInput(1,0,walker.Yaw,lowWalk,false);
            walker.Move(1d/60,world);
            if (!walker.Grounded || !world.CanOccupy(walker.X,walker.Z))
                throw new InvalidDataException($"Lost footing at {cyan} tick {t+1}.");
        }
        var from=room[source];
        var to=room[target];
        double yaw=Math.Atan2(to.X-from.X,to.Z-from.Z);
        double range=double.Hypot(to.X-from.X,to.Z-from.Z);
        from.SetMovementInput(0,0,yaw,sourceLow,false);
        to.SetMovementInput(0,0,to.Yaw,targetLow,false);
        if (sModel=="wayfinder" && tModel=="wayfinder")
        {
            var (dx,dz)=Math.SinCos(yaw);
            if (!Arena.TryTargetDistance(from,to,dx,dz,out var near,out var center))
                throw new InvalidDataException("Centre aim did not intersect the target cylinder.");
            var hit=world.TracePulse(from.X,from.TorsoY,from.Z,dx,dz,(to.TorsoY-from.TorsoY)/center,near);
            double[]? contact=hit is { } p ? [from.X+p.Distance*dx,p.Y,from.Z+p.Distance*dz] : null;
            frames.Add(new { tick, camera=Pose(from,source), actor=Pose(to,target), range, contact });
        }
        shots.Add(offsets[source].Select(i =>
            room.FireAt(from,yaw+Math.Asin(i/10000d/range),sourceLow)).ToArray());
    }
    routes.Add(new {source,target,sModel,tModel,sourceLow,targetLow,lowWalk,frames,shots});
}
var data = new { revision=world.MapRevision, server=RoomDamageReplay.ServerHash(publication),
                 roster, models, offsets, routes };
File.WriteAllText(args[1], JsonSerializer.Serialize(data,new JsonSerializerOptions(JsonSerializerDefaults.Web))+"\n");
Console.WriteLine($"{world.MapRevision[..12]} {routes.Count} routes");
static object Pose(Player p,string id) => new {id,p.Team, modelId=p.Model, p.X,p.Y,p.Z,p.Yaw,
    p.Crouching,p.Grounded,p.IsMoving, activeSlot=p.Loadout.ActiveSlot,p.SpawnSequence,
    p.WallContactSequence,pulseSequence=0,walkPhase=0,walkAmount=0};
