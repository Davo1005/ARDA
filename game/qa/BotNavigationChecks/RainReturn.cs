using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class RainReturn
{
    private static readonly BotPoint Leaf = new(-20.443,-7.677), Missing = new(11.202,16.793), Trays = new(-2.943,15.093);
    private static BotPoint Point(JsonElement item) => new(item.GetProperty("x").GetDouble(),item.GetProperty("z").GetDouble());
    private static double Round(double value) => Math.Round(value,4);

    private static BotPoint[] Archived(JsonElement points) => points.EnumerateArray()
        .Select(p => new BotPoint(p[0].GetDouble(),p[1].GetDouble())).ToArray();

    private static string ArchiveRoot(string publication)
    {
        foreach (var start in new[]{Directory.GetCurrentDirectory(),Path.GetFullPath(publication)})
            for (var dir = new DirectoryInfo(start); dir != null; dir = dir.Parent)
                if (File.Exists(Path.Combine(dir.FullName,"game","work","full-game","checks","CityDistrictRoutes","place-routes.json")))
                    return dir.FullName;
        throw new DirectoryNotFoundException("Run from the ARDA checkout to load the signed route fixtures.");
    }

    internal static async Task Write(string publication, string output)
    {
        static string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
        var server = Hash(Path.Combine(publication,"PrismYard.Server.dll"));
        if (server != Hash(typeof(Player).Assembly.Location)) throw new InvalidDataException("Load the selected publication's server DLL.");
        var web = Path.Combine(publication,"wwwroot");
        var file = Path.Combine(web,"assets","maps","rain-gardens.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        var studyFile=Path.Combine(root,"game","verification","arda-worlds","rain-gardens-seed-exchange","seed-walk-study.json");
        using var study=JsonDocument.Parse(File.ReadAllBytes(studyFile));
        var world = new WorldCatalog(web).Get("rain-gardens");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var protections = new List<object>();
        var doorReturns = new List<object>();
        foreach (var crouch in new[]{false,true})
            protections.Add(ProtectedSeats(world,mesh,crouch));
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,study.RootElement,team,crouch));
            foreach (var crouch in new[]{false,true})
                for (int seat=0;seat<8;seat++)
                    doorReturns.Add(SeatDoors(world,mesh,map.RootElement,team,seat,crouch));
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = new { places=Hash(placeFile),seedWalk=Hash(studyFile) }, tickRate = 60, protections, doorReturns, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Rain Gardens: four native team/stance circuits and two released bot turn circuits passed.");
    }

    private static object ProtectedSeats(WorldDefinition world,BotNavigationMesh mesh,bool crouch)
    {
        var matrices = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            var pulses = new int[8];
            var lines = new int[8];
            var incoming = team == "cyan" ? "amber" : "cyan";
            for (int i=0;i<8;i++)
            for (int j=0;j<8;j++)
            {
                var shooter=new Player("Seat observer",team,slot:i);
                var target=new Player("Opposing seat",incoming,slot:j);
                shooter.Respawn(world); target.Respawn(world);
                var yaw=Math.Atan2(target.X-shooter.X,target.Z-shooter.Z);
                shooter.SetMovementInput(0,0,yaw,crouch,false);
                target.SetMovementInput(0,0,yaw+Math.PI,crouch,false);
                shooter.Move(1d/60,world); target.Move(1d/60,world);
                if (mesh.Visible(BotPoint.At(shooter),BotPoint.At(target),shooter.TorsoY,target.TorsoY)) lines[i]++;
                if (world.PulseReaches(shooter,target)) pulses[i]++;
            }
            if (lines.Sum()!=0 || pulses.Sum()!=0) throw new InvalidDataException($"An opposing {team} seat can see or hit its target.");
            matrices.Add(new {team,opposingSeatsPerStart=8,lines,pulses});
        }
        return new {crouch,matrices};
    }

    private static object SeatDoors(WorldDefinition world,BotNavigationMesh mesh,JsonElement map,string team,int slot,bool crouch)
    {
        var visitor=new Player("Door return",team,slot:slot);
        visitor.Respawn(world);
        var spawn=BotPoint.At(visitor);
        var walker=new PublishedRouteWalker(world,mesh,visitor,crouch);
        var doors=new List<object>();
        foreach (var door in map.GetProperty("doors").EnumerateArray())
        {
            var centre=Point(door);
            var alongX=door.GetProperty("axis").GetString()=="z";
            var direction=team=="cyan" ? 1d : -1d;
            var dx=alongX ? direction*.75 : 0;
            var dz=alongX ? 0 : direction*.75;
            var entry=new BotPoint(centre.X-dx,centre.Z-dz);
            var exit=new BotPoint(centre.X+dx,centre.Z+dz);
            walker.Walk(entry,approach:true);
            walker.Walk(centre); walker.Walk(exit);
            var opposite=BotPoint.At(visitor);
            walker.Walk(centre); walker.Walk(entry);
            walker.Walk(spawn,approach:true);
            doors.Add(new {id=door.GetProperty("id").GetString(),entry,opposite,returnError=Round(BotPoint.At(visitor).Distance(spawn))});
        }
        foreach(var (name,x,z,dx,dz) in new[]{("Exchange west gate",24.15,15d,.8,0d),("Exchange north gate",32d,23.62,0d,.8)})
        {
            var entry=new BotPoint(x-dx,z-dz);
            var exit=new BotPoint(x+dx,z+dz);
            walker.Walk(entry,approach:true); walker.Walk(exit); walker.Walk(entry);
            walker.Walk(spawn,approach:true);
            doors.Add(new {id=name,entry,opposite=exit,returnError=Round(BotPoint.At(visitor).Distance(spawn))});
        }
        var shelterReturns=new List<object>();
        foreach(var (name,stop,index) in new[]{("Rain leaf",Leaf,0),("Missing tray",Missing,1),("Nursery trays",Trays,2)})
        {
            var observation=walker.Inspect(name,stop,world.Frontline!.Cover[index]);
            walker.Walk(stop);
            walker.Walk(spawn,approach:true);
            shelterReturns.Add(new {observation,returnError=Round(BotPoint.At(visitor).Distance(spawn))});
        }
        return new {team,slot=slot+1,crouch,spawn,doors,shelterReturns,walker.Ticks,walker.Replans};
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, JsonElement places, JsonElement study,
        string team, bool crouch)
    {
        var player = new Player("Gardens walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Seed nursery",new(-12.02,-10.375),cover[0]),
            walker.Inspect("Rain leaf",Leaf,cover[0]),
            walker.Inspect("Survey array",new(13.796,16.933),cover[1]),
            walker.Inspect("Missing tray",Missing,cover[1]),
            walker.Inspect("Nursery trays",Trays,cover[2]),
            walker.Inspect("Seed packet cabinet",new(27.75,14.92),world.Blocks.Single(b=>b.X==27.75 && b.Z==17.8)),
            walker.Inspect("Calendula",new(29.12,10.84),world.Blocks.Single(b=>b.X==33 && b.Z==12.6)),
            walker.Inspect("Cornflower",new(29.16,14.68),world.Blocks.Single(b=>b.X==33 && b.Z==16.65)),
            walker.Inspect("Cosmos",new(28.95,19.07),world.Blocks.Single(b=>b.X==33 && b.Z==20.7)) };

        var routes = new List<object>();
        void BothWays(string name, params BotPoint[] points)
        {
            foreach (var reverse in new[]{false,true})
            {
                var path = reverse ? points.Reverse().ToArray() : points;
                walker.Walk(path[0],approach:true);
                var start = walker.Ticks;
                var distance = walker.Metres;
                foreach (var p in path.Skip(1)) walker.Walk(p);
                routes.Add(new { name, reverse, start = path[0], end = path[^1], stops = path.Length,
                    metres = Round(walker.Metres-distance), ticks = walker.Ticks-start });
            }
        }
        BothWays("Rain leaf through both halls to the nursery and scanner",Leaf,new(-20,-3),new(-14,-3),new(-7,-3),
            new(-7,3),new(0,3),new(8,3),new(8,8),new(8,15),Trays,new(8,16.5),Missing);
        BothWays("Greenhouse halls",map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        var guide=study.GetProperty("guide");
        var gates=study.GetProperty("gateRoutes");
        var walk=new List<BotPoint>{Point(guide.GetProperty("start"))};
        foreach(var stop in guide.GetProperty("stops").EnumerateArray())
        {
            walk.AddRange(stop.GetProperty("via").EnumerateArray().Select(Point));
            walk.Add(Point(stop));
        }
        walk.AddRange(Archived(gates.GetProperty("north").GetProperty("northboundAfterFinalStopXZ")));
        foreach(var gate in gates.EnumerateObject())
        {
            var approach=Archived(gate.Value.GetProperty("fromTeamSpawn").GetProperty(team));
            var inside=gate.Name=="west"?walk.ToArray():walk.AsEnumerable().Reverse().ToArray();
            BothWays("Archived seed walk via "+gate.Name+" gate",[..approach,..inside]);
        }
        // The released boards extend 55 cm past the original two eastern turn marks.
        BothWays("Released timber crossings",new(29.16,14.68),new(30.95,14.64),new(35.5,14.64),
            new(36.65,14.7),new(36.65,18.66),new(35.43,18.68),new(30.6,18.68),new(29.75,19.04),new(28.95,19.07));
        foreach (var route in map.GetProperty("exteriorRoutes").EnumerateArray())
            BothWays("Exterior return",route.EnumerateArray().Select(Point).ToArray());
        foreach (var fixture in places.EnumerateObject().Where(p => p.Value.TryGetProperty("city",out var city) && city.GetString()=="rain-gardens"))
        {
            var place = fixture.Value;
            var archiveWalk = Archived(place.GetProperty("walk"));
            BothWays(fixture.Name, [..Archived(place.GetProperty(team)), ..archiveWalk]);
            if (place.TryGetProperty("reverseApproaches",out var reverse))
                BothWays(fixture.Name+" other entrance",[..Archived(reverse.GetProperty(team)),..archiveWalk.Reverse()]);
        }
        foreach (var door in map.GetProperty("doors").EnumerateArray())
        {
            var p = Point(door);
            var alongX = door.GetProperty("axis").GetString() == "z";
            var dx = alongX ? .65 : 0;
            var dz = alongX ? 0 : .65;
            BothWays(door.GetProperty("id").GetString()!,new(p.X-dx,p.Z-dz),p,new(p.X+dx,p.Z+dz));
        }
        var rooms = new List<object>();
        foreach (var room in world.Rooms)
        {
            walker.Walk(new(room.X,room.Z),approach:true);
            rooms.Add(new { room.Id, reached = BotPoint.At(player) });
        }
        var crossings = new List<object>();
        void Crossing(string name, (BotPoint point,double height)[] profile)
        {
            foreach (var reverse in new[]{false,true})
            {
                var samples = reverse ? profile.Reverse().ToArray() : profile;
                walker.Walk(samples[0].point,approach:true);
                var trace = new List<object>();
                foreach (var (point,height) in samples)
                {
                    walker.Walk(point);
                    if (Math.Abs(player.Y-height)>.002) throw new InvalidDataException($"Height on {name} at {point} was {player.Y:F3}.");
                    trace.Add(new {point,height=Round(player.Y)});
                }
                crossings.Add(new {name,reverse,trace});
            }
        }
        foreach(var x in new[]{-18d,-20.25,-15.75})
        {
            var deck=x==-18;
            var profile=new[]{(28.25,0d),(31.5,0),(33,.5),(34.5,1),(36.5,1),(38.5,1),(40,.5),(41.5,0),(44.75,0)};
            Crossing(deck?"Raised crossing":$"Ground return x={x}",profile.Select(p=>(new BotPoint(x,p.Item1),deck?p.Item2:0)).ToArray());
        }
        var sight = new List<object>();
        void Sight(string name, BotPoint a, BotPoint b, ArenaBlock? expectedBlock)
        {
            foreach (var reverse in new[] { false, true })
            {
                var start = reverse ? b : a;
                var end = reverse ? a : b;
                walker.Walk(start, approach:true);
                var pose = BotPoint.At(player);
                var length = pose.Distance(end);
                var dx = (end.X-pose.X)/length;
                var dz = (end.Z-pose.Z)/length;
                var hit = world.TracePulse(player.X,player.TorsoY,player.Z,dx,dz,0,length);
                if (expectedBlock == null ? hit.HasValue :
                    hit == null || Arena.PulseBlockEntry(player.X,player.Z,dx,dz,length,expectedBlock) is not {} face ||
                    Math.Abs(hit.Value.Distance-face) > .002)
                    throw new InvalidDataException($"Sight changed on {name}, reversed: {reverse}.");
                sight.Add(new { name, start, end, metres = Round(length), torsoY = Round(player.TorsoY),
                    hitMetres = hit.HasValue ? Round(hit.Value.Distance) : (double?)null });
            }
        }
        Sight("Across the raised crossing",new(-20.25,36.5),new(-15.75,36.5),crouch?new ArenaBlock(-18,36.5,2.5,4,1):null);
        Sight("Through the measuring hall entrance",new(-20,-3),new(-7,-3),null);
        Sight("Through the seed hall",new(-7,3),new(8,3),null);
        Sight("Through the greenhouse north exit",new(8,3),new(8,15),null);
        for(int i=0;i<cover.Length;i++)
        {
            var block=cover[i];
            var side=block.W>=block.D;
            foreach(var offset in new[]{0,-1,1})
            {
                var x=block.X+(side?offset*(block.W/2+.65):0);
                var z=block.Z+(side?0:offset*(block.D/2+.65));
                var dx=side?0:block.W/2+1;
                var dz=side?block.D/2+1:0;
                Sight($"Shelter {i+1}, edge {offset}",new(x-dx,z-dz),new(x+dx,z+dz),offset==0?block:null);
            }
        }

        var gauge=new BotPoint(-3.3,-7.46);
        walker.Walk(new(-7.8,-34),approach:true);
        var gaugeFrom=BotPoint.At(player);
        var distanceToGauge=gaugeFrom.Distance(gauge);
        var gaugeSight=new List<object>();
        foreach(var eye in new[]{player.Y+1.33-player.StanceLowering,5.85})
        {
            var dx=(gauge.X-gaugeFrom.X)/distanceToGauge;
            var dz=(gauge.Z-gaugeFrom.Z)/distanceToGauge;
            var rise=(7.42-eye)/distanceToGauge;
            // The collector is above the greenhouse wall. Evaluate the camera ray
            // against wall tops; the legacy pulse test treats old footprints as solid at any height.
            var margin=world.Blocks.Select(b=>(block:b,entry:Arena.PulseBlockEntry(player.X,player.Z,dx,dz,distanceToGauge,b)))
                .Where(p=>p.entry.HasValue).Min(p=>eye+rise*p.entry!.Value-p.block.H);
            if(margin<=0)throw new InvalidDataException("A wall hides the collector gauge.");
            gaugeSight.Add(new {gaugeFrom,eye,target=gauge,height=7.42,minWallClearance=Round(margin)});
        }

        walker.Walk(new(-1.32,8.86),approach:true);
        var trayFrom=BotPoint.At(player);
        var tray=cover[2];
        // Sample the south face of the collider beside the covered bottom cell.
        var facePoint=new BotPoint(-5.5152,tray.Z-tray.D/2-.001);
        var trayDistance=trayFrom.Distance(facePoint);
        var trayDx=(facePoint.X-trayFrom.X)/trayDistance;
        var trayDz=(facePoint.Z-trayFrom.Z)/trayDistance;
        var traySight=new List<object>();
        foreach(var eye in new[]{player.Y+1.33-player.StanceLowering,.95})
        {
            var rise=(.54-eye)/trayDistance;
            if(world.TracePulse(player.X,eye,player.Z,trayDx,trayDz,rise,trayDistance)!=null)
                throw new InvalidDataException("The south face of the hidden tray is screened.");
            traySight.Add(new {trayFrom,eye,facePoint,height=.54,metres=Round(trayDistance)});
        }

        object View(string name,BotPoint start,BotPoint pose,double yaw,double floor=0)
        {
            walker.Walk(start,approach:true);
            var ticks = walker.Ticks;
            walker.Walk(pose,approach:true);
            var at = BotPoint.At(player);
            var startHeight = player.Y;
            walker.Walk(new(at.X+Math.Sin(yaw),at.Z+Math.Cos(yaw)));
            var forward = at.Distance(BotPoint.At(player));
            var stepHeight = player.Y;
            if (Math.Abs(forward-1)>.003 || Math.Abs(Math.IEEERemainder(player.Yaw-yaw,2*Math.PI))>.003 ||
                Math.Abs(startHeight-floor)>.002 || Math.Abs(stepHeight-floor)>.002)
                throw new InvalidDataException($"View {name} step {forward:F4} at height {stepHeight:F4}; expected floor {floor:F3}.");
            walker.Walk(at);
            walker.Walk(start,approach:true);
            return new {name,start,pose,yaw,startHeight,stepHeight=Round(stepHeight),forwardMetres=Round(forward),
                returnError=Round(BotPoint.At(player).Distance(start)),ticks=walker.Ticks-ticks};
        }
        var views = new[]{
            View("Seed exchange",Leaf,new(5,-36),Math.Atan2(-4,28)),
            View("Rainfall stilling well",Leaf,new(-17.9,-1.15),.98535),
            View("Hidden tray",Leaf,new(-1.32,8.86),-1.17),
            View("Rain gauge",Missing,new(-7.8,-34),.29),
            View("Raised nursery lookout",Trays,new(-18,36.5),0,1) };
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,sight,gaugeSight,traySight,views,walker.Replans,
            totalTicks=walker.Ticks,totalMetres=Round(walker.Metres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Gardens bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Leaf,new(-14,-3),new(-7,-3),new(-7,3),new(0,3),new(8,3),new(8,8),Trays,Missing,
            new(24.15,15),new(27.75,14.92),new(29.12,10.84),new(29.16,14.68),new(28.95,19.07),new(32,23.62),
            new(-20.25,28.25),new(-20.25,44.75),new(-18,36.5),new(-15.75,44.75),new(-15.75,28.25)];
        BotPoint? previousGoal=null;
        foreach(var goal in path.Concat(path.Reverse().Skip(1)))
        {
            var route=new BotRoute();
            var origin=BotPoint.At(body);
            int plans=0;
            var peakHeight=body.Y;
            var flatReturn=previousGoal is {} last && last.X==goal.X && (goal.X is -20.25 or -15.75) && Math.Abs(last.Z-goal.Z)==16.5;
            for(int tick=0;;tick++)
            {
                if(tick>=7200)throw new InvalidDataException($"Bot stalled at {BotPoint.At(body)} before {goal}.");
                var now=TimeSpan.FromSeconds(tick/60d);
                if(tick%24==0 && route.NeedsPlan(now,goal)) {route.Plan(mesh,BotPoint.At(body),goal,new HashSet<int>(),now);plans++;}
                route.Steer(body,mesh,now,null);
                body.Move(1d/60,world);
                peakHeight=Math.Max(peakHeight,body.Y);
                if(!world.CanOccupy(body.X,body.Z) || !body.Grounded)throw new InvalidDataException("Bot left the ground.");
                if(!route.Arrived)continue;
                var error = BotPoint.At(body).Distance(goal);
                if(error>.81)throw new InvalidDataException($"Bot missed {goal} by {error}.");
                if(flatReturn && peakHeight>.002)throw new InvalidDataException("A bot climbed the deck while walking the ground return.");
                turns.Add(new {origin,goal,plans,ticks=tick+1,error=Round(error),flatReturn,peakHeight=Round(peakHeight)});
                previousGoal=goal;
                break;
            }
        }
        return new {team,turns};
    }
}
