using PrismYard.Server;
using System.Text.Json;
var options=new JsonSerializerOptions(JsonSerializerDefaults.Web);
var pub=args[0];
var server=RoomDamageReplay.ServerHash(pub);
var world=new WorldCatalog(Path.Combine(pub,"wwwroot")).Get("lisbon");
var nav=await BotNavigationMesh.Load(world);
using var data=JsonDocument.Parse(File.ReadAllBytes(args[1]));
var story=data.RootElement.GetProperty("story");
var visits=new List<object>();
foreach(var team in new[]{"cyan","amber"})
foreach(var crouch in new[]{false,true})
foreach(var detour in new[]{false,true}){
    var body=new Player("Porter",team);
    body.Respawn(world);
    var start=BotPoint.At(body);
    var walker=new PublishedRouteWalker(world,nav,body,crouch);
    var stops=new List<object>();
    var prior="Spawn";
    void Stop(JsonElement mark){
        string name=mark.GetProperty("name").GetString()!;
        var pos=new BotPoint(mark.GetProperty("x").GetDouble(),mark.GetProperty("z").GetDouble());
        double yaw=mark.GetProperty("yaw").GetDouble();
        int t=walker.Ticks,walls=body.WallContactSequence;
        bool direct=(name,prior) is ("Gold steps","Upper square") or ("Upper square","Gold steps");
        walker.Walk(pos,!direct);
        double error=pos.Distance(BotPoint.At(body)), expected=name=="Upper square"?3.6:0;
        if(error>.002 || !body.Grounded || !world.CanOccupy(body.X,body.Z) ||
           Math.Abs(body.Y-expected)>.002 || body.Crouching!=crouch)
            throw new InvalidDataException($"Invalid pose at {name} {pos} y{body.Y}");
        int bumps=body.WallContactSequence-walls;
        if(direct&&bumps!=0) throw new InvalidDataException("stair contact");
        double? cover=world.TracePulse(body.X,body.TorsoY,body.Z,Math.Sin(yaw),Math.Cos(yaw),0,20)?.Distance;
        stops.Add(new{name,pos,body.X,body.Y,body.Z,yaw,direct,error,bumps,ticks=walker.Ticks-t,cover});
        prior=name;
    }
    var pack=story.GetProperty("parcel").GetProperty("views");
    var panels=story.GetProperty("panels");
    var tram=story.GetProperty("trail").GetProperty("views");
    Stop(pack[0]); // Aid chest
    if(detour){Stop(pack[1]);Stop(pack[2]);}
    Stop(pack[3]); // Lift steps
    Stop(pack[4]);Stop(panels[4]);Stop(pack[4]);
    Stop(pack[5]); // Station below the suspended parcel
    Stop(tram[0]);
    if(detour)Stop(tram[1]); // Red eye on the east
    Stop(tram[2]); // South face of the lamp
    Stop(tram[6]); // Tram panel
    walker.Walk(start,true);
    double home=BotPoint.At(body).Distance(start);
    if(home>.002)throw new InvalidDataException("Return drift");
    visits.Add(new{team,crouch,detour,stops,walker.Ticks,walker.Replans,home,body.WallContactSequence});
}
File.WriteAllText(args[2],JsonSerializer.Serialize(new{server,world.MapRevision,visits},options));
