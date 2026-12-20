using PrismYard.Server;
using System.Text.Json;
var options=new JsonSerializerOptions(JsonSerializerDefaults.Web);
var pub=args[0];var dest=args[1];
var serverSha256=RoomDamageReplay.ServerHash(pub);
var world=new WorldCatalog(Path.Combine(pub,"wwwroot")).Get("gyumri");
var nav=await BotNavigationMesh.Load(world);
var marks=JsonSerializer.Deserialize<double[][]>(File.ReadAllBytes(Path.Combine(dest,"pins.json")),options)!;
var deck=new BotPoint(16.78,-23);
var legs=new List<object>();
foreach(var team in new[]{"cyan","amber"})foreach(var crouch in new[]{false,true}){
    var body=new Player("Courier",team);body.Respawn(world);
    var spawn=BotPoint.At(body);
    var walker=new PublishedRouteWalker(world,nav,body,crouch);
    walker.Walk(deck,true);
    var started=walker.Ticks;var walls=body.WallContactSequence;
    var stops=new List<object>();
    foreach(var view in new[]{"Cold kilns","Feather kiln"}){
        var yaw=view=="Cold kilns"?1.577:Math.Atan2(42.7-deck.X,-31.56-deck.Z);
        foreach(var (ahead,side) in new(double,double)[]{(0,0),(0,-.4),(0,.4),(0,0),(1,0),(0,0)}){
            var goal=new BotPoint(deck.X+ahead*Math.Sin(yaw)+side*Math.Cos(yaw),
                                  deck.Z+ahead*Math.Cos(yaw)-side*Math.Sin(yaw));
            walker.Walk(goal);
            body.SetMovementInput(0,0,yaw,crouch,false);
            var error=goal.Distance(BotPoint.At(body));
            if(error>.002 || Math.Abs(body.Y-1.4)>1e-8 || !body.Grounded || !world.CanOccupy(body.X,body.Z))
                throw new InvalidDataException("deck visit");
            double eye=body.Y+1.33-body.StanceLowering;
            var pins=new List<object>();
            foreach(var mark in marks){
                double dx=mark[0]-body.X,dz=mark[2]-body.Z;
                double length=Math.Sqrt(dx*dx+dz*dz);
                var contact=world.TracePulse(body.X,eye,body.Z,dx/length,dz/length,(mark[1]-eye)/length,length);
                if(contact.HasValue)throw new InvalidDataException("server cover");
                double depth=dx*Math.Sin(yaw)+dz*Math.Cos(yaw);
                var sx=562.5*(dx*Math.Cos(yaw)-dz*Math.Sin(yaw))/depth;
                var sy=562.5*(eye-mark[1])/depth;
                if(depth<=0 || Math.Abs(sx)>=200 || Math.Abs(sy)>=112.5)throw new InvalidDataException("outside 2x");
                pins.Add(new{sx,sy,depth,length,clear=!contact.HasValue});
            }
            stops.Add(new{view,ahead,side,body.X,body.Y,body.Z,body.Yaw,eye,goal,error,
                          steps=walker.Ticks-started,pins});
        }
    }
    int visits=walker.Ticks-started;
    int bumps=body.WallContactSequence-walls;
    walker.Walk(spawn,true);
    double home=BotPoint.At(body).Distance(spawn);
    if(home>.002||bumps!=0)throw new InvalidDataException("deck return");
    legs.Add(new{team,crouch,spawn,stops,started,visits,returnTicks=walker.Ticks-started-visits,bumps,home,walker.Replans});
}
File.WriteAllText(Path.Combine(dest,"deck.json"),JsonSerializer.Serialize(new{serverSha256,world.MapRevision,legs},options));
