using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class TideglassReturn
{
    private static readonly BotPoint Crew = new(-1.221,-16.082), Machine = new(18.445,-4.274), Wheel = new(20.047,-10.208);
    private static readonly BotPoint Jugs = new(-1.5,-19.25), Gates = new(3,-37);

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
        var file = Path.Combine(web,"assets","maps","tideglass-works.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        var gaugeFile=Path.Combine(root,"game","verification","arda-worlds","tideglass-float-channel","gauge-walk-study.json");
        using var gauge=JsonDocument.Parse(File.ReadAllBytes(gaugeFile));
        var world = new WorldCatalog(web).Get("tideglass-works");
        var mesh = await BotNavigationMesh.Load(world);
        var views = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
            foreach (var crouch in new[]{false,true}) views.Add(Scenic(world,mesh,team,crouch));
        Console.WriteLine("Sealed flasks and Half-raised gate: eight native one-metre walks and returns passed.");
        var trips = new List<object>();
        var contacts = new List<object>();
        var protections = new List<object>();
        var doorReturns = new List<object>();
        foreach (var crouch in new[]{false,true})
            protections.Add(ProtectedSeats(world,mesh,crouch));
        foreach(var crouch in new[]{false,true})
            foreach(var outer in new[]{false,true})
                contacts.Add(FirstContact(world,mesh,map.RootElement,crouch,outer));
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,gauge.RootElement,team,crouch));
            foreach (var crouch in new[]{false,true})
                for (int seat=0;seat<8;seat++)
                    doorReturns.Add(SeatDoors(world,mesh,map.RootElement,team,seat,crouch));
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = new {places=Hash(placeFile),gaugeStudy=Hash(gaugeFile)}, tickRate = 60, views, protections, contacts, doorReturns, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Tideglass Works: four native team/stance circuits and two released bot turn circuits passed.");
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
        var authored=map.GetProperty("spawns").GetProperty(team)[slot];
        if(spawn.Distance(Point(authored))>.001 || !visitor.Grounded || !world.CanOccupy(spawn.X,spawn.Z) ||
            Math.Abs(visitor.Yaw-authored.GetProperty("yaw").GetDouble())>.001)
            throw new InvalidDataException($"Spawn {team} {slot+1} moved.");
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
        var shelterReturns=new List<object>();
        foreach(var (name,stop,index) in new[]{("Half gate",Crew,0),("Gate fault",Machine,1),("Sluice wheel",Wheel,2)})
        {
            var observation=walker.Inspect(name,stop,world.Frontline!.Cover[index]);
            walker.Walk(stop);
            walker.Walk(spawn,approach:true);
            shelterReturns.Add(new {observation,returnError=Round(BotPoint.At(visitor).Distance(spawn))});
        }
        return new {team,slot=slot+1,crouch,spawn,doors,shelterReturns,walker.Ticks,walker.Replans};
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, JsonElement places, JsonElement gauge,
        string team, bool crouch)
    {
        var player = new Player("Sluice walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Water pump",new(-5.637,-9.529),cover[0]),
            walker.Inspect("Half gate",Crew,cover[0]),
            walker.Inspect("Gate fault",Machine,cover[1]),
            walker.Inspect("Sluice wheel",Wheel,cover[2]),
            walker.Inspect("Forge",new(27.933,-1.704),cover[1]),
            walker.Inspect("Sea-green float",new(-28.89,-26.1),world.Blocks.Single(b=>b.X==-29.15)),
            walker.Inspect("Amber float",new(-22.79,-25.63),world.Blocks.Single(b=>b.X==-23.05)) };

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
        BothWays("Float hall and chart loft",map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        BothWays("East quay bypass",map.GetProperty("exteriorRoutes")[0].EnumerateArray().Select(Point).ToArray());
        var guide=gauge.GetProperty("guide");
        var start=new List<BotPoint>{Point(guide.GetProperty("start"))};
        foreach(var stop in guide.GetProperty("stops").EnumerateArray())
        {
            start.AddRange(stop.GetProperty("via").EnumerateArray().Select(Point));
            // The shipped 320 px view stands 47 cm farther south than the study.
            start.Add(stop.GetProperty("name").GetString()!.StartsWith("Sea-green") ? new(-28.89,-26.1) : Point(stop));
        }
        var approaches=gauge.GetProperty("approachesFromTeamSpawnXZ");
        var exits=gauge.GetProperty("continuationsXZ");
        BothWays("Signed gauge walk from south quay to chart loft",[..Archived(approaches.GetProperty("south").GetProperty(team)),
            ..start,..Archived(exits.GetProperty("hall"))]);
        BothWays("Signed gauge walk from hall to southern landing",[..Archived(approaches.GetProperty("hall").GetProperty(team)),
            ..start.AsEnumerable().Reverse(),..Archived(exits.GetProperty("south"))]);
        foreach (var fixture in places.EnumerateObject().Where(p => p.Value.TryGetProperty("city",out var city) && city.GetString()=="tideglass-works"))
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
        foreach(var x in new[]{17.75,15.25,20.25})
        {
            var deck=x==17.75;
            var profile=new[]{(-44d,0d),(-40.75,0),(-39.5,.7),(-38.25,1.4),(-36.5,1.4),(-34.75,1.4),(-33.5,.7),(-32.25,0),(-29,0)};
            Crossing(deck?"Raised crossing":$"Ground return x={x}",profile.Select(p=>(new BotPoint(x,p.Item1),deck?p.Item2:0)).ToArray());
        }
        Crossing("Timber gauge crossing",gauge.GetProperty("channelProfile").GetProperty("southToNorthZAndFloor")
            .EnumerateArray().Select(p=>(new BotPoint(-26.1,p[0].GetDouble()),p[1].GetDouble())).ToArray());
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
                sight.Add(new { name, reverse, start, end, metres = Round(length), torsoY = Round(player.TorsoY),
                    hitMetres = hit.HasValue ? Round(hit.Value.Distance) : (double?)null });
            }
        }
        Sight("Across raised sluice deck",new(15.25,-36.5),new(20.25,-36.5),new ArenaBlock(17.75,-36.5,3,3.5,1.4));
        Sight("Through float hall door",new(-6,-16),new(-6,-6),null);
        Sight("Through partition door",new(-6,3),new(6,3),null);
        Sight("Through chart loft door",new(6,4),new(20,4),null);
        Sight("Above timber walkway",new(-26.1,-24),new(-26.1,-16.85),null);
        for(int i=0;i<cover.Length;i++)
        {
            var block=cover[i];
            var side=block.W>=block.D;
            foreach(var offset in new[]{0,-1,1})
            {
                var x=block.X+(side?offset*(block.W/2+.65):0);
                var z=block.Z+(side?0:offset*(block.D/2+.65));
                var dx=side?0:block.W/2+.57;
                var dz=side?block.D/2+.57:0;
                var a=new BotPoint(x-dx,z-dz);
                var b=new BotPoint(x+dx,z+dz);
                Sight($"Shelter {i+1}, edge {offset}",a,b,offset==0?block:null);
                if (offset!=0) { walker.Walk(a); walker.Walk(b); }

            }
        }

        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,sight,walker.Replans,
            totalTicks=walker.Ticks,totalMetres=Round(walker.Metres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object Scenic(WorldDefinition world, BotNavigationMesh mesh, string team, bool crouch)
    {
        var player = new Player("Sluice observer",team);
        player.Respawn(world);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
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
            View("Sealed flasks",Crew,Jugs,0),
            View("Half-raised gate",Machine,Gates,Math.PI+.146) };
        var sight=new List<object>();
        void Ray(string feature,BotPoint stand,double x,double y,double z,double eye,ArenaBlock? housing=null)
        {
            walker.Walk(stand,approach:true);
            var at=BotPoint.At(player);
            var metres=at.Distance(new(x,z));
            var dx=(x-at.X)/metres;
            var dz=(z-at.Z)/metres;
            var max=metres;
            if(housing!=null)
                max=(Arena.PulseBlockEntry(at.X,at.Z,dx,dz,metres,housing) ??
                    throw new InvalidDataException($"Ray missed {feature} housing."))-.001;
            var hit=world.TracePulse(at.X,eye,at.Z,dx,dz,(y-eye)/metres,max);
            if(hit.HasValue)throw new InvalidDataException($"Ray to {feature} hit at {hit.Value.Distance:F3} m.");
            // The visible waterline lies beyond the boundary. Check the whole
            // playable foreground, including the dry floor and raised surfaces.
            double? floorClearance=null;
            for(double t=0;t<=max;t+=.05)
            {
                var px=at.X+dx*t;var pz=at.Z+dz*t;
                if(Math.Abs(px)>world.HalfSize || Math.Abs(pz)>world.HalfSize)break;
                var above=eye+(y-eye)*t/metres-world.GroundHeight(px,pz);
                floorClearance=Math.Min(floorClearance??double.PositiveInfinity,above);
            }
            if(floorClearance<=0)throw new InvalidDataException($"Ground hides {feature}.");
            sight.Add(new {feature,at,x,y,z,eye,metres=Round(metres),testedMetres=Round(max),minimumPlayableFloorClearance=floorClearance,clear=true});
        }
        var normalEye=1.33-(crouch?.38:0);
        var pump=world.Frontline!.Cover[0];
        foreach(var u in new[]{.056,.228,.394})
            foreach(var eye in new[]{normalEye,.95})
                Ray("Pump flask seal",Jugs,pump.X+pump.W*u,.729*pump.H,pump.Z-.404*pump.D,eye,pump);
        var machine=world.Frontline.Cover[1];
        Ray("Jammed lift collar",Machine,machine.X-.363*machine.W,.725*machine.H,machine.Z-.161*machine.D,normalEye,machine);
        var scale=world.Frontline.Cover[2];
        Ray("Wheel safe-level notch",Wheel,scale.X-.445*scale.W,.47*scale.H,scale.Z+.095*scale.D,normalEye,scale);
        foreach(var eye in new[]{normalEye,4.55})
        {
            // The south sluice is instanced at (-2,0,-71), scale .83.
            Ray("Upper edge of opening",Gates,-2+4*.83,2.11*.83,-71-1.8*.83,eye);
            Ray("Flask at the waterline",Gates,-2+4*.83,1*.83,-71-1.29*.83,eye);
            Ray("Stamped drop beneath leaf",Gates,-2+4*.83,1.088*.83,-71-1.293*.83,eye);
            Ray("Waterline strip",Gates,-2+3.91*.83,.037*.83,-71-1.356*.83,eye);
            Ray("Gate lock",Gates,-2+4*.83,4.41*.83,-71-1.481*.83,eye);
            Ray("Signal flag tip",Gates,-2+.04*.83,14.5*.83,-71+.13*.83,eye);
            Ray("Water surface below flask",Gates,-2+4*.83,0,-71-1.29*.83,eye);
        }
        foreach(var (x,z,mark) in new[]{(-29.15,-26.1,.60),(-23.05,-25.63,1.10)})
        {
            var chamber=world.Blocks.Single(b=>b.X==x && b.Z==-20.5);
            Ray("Gauge staff",new(x+.26,z),x+.77+.142,mark,-20.5-.997-.074,normalEye,chamber);
        }
        return new {team,crouch,views,sight};
    }
    // Advance two opposing seat-one players along the same authored route. Record
    // the first moving torso sight and aimed pulse after the protected start.
    private static object FirstContact(WorldDefinition world,BotNavigationMesh mesh,JsonElement map,bool crouch,bool outer)
    {
        var path=(outer?map.GetProperty("exteriorRoutes")[0]:map.GetProperty("route")).EnumerateArray().Select(Point).ToArray();
        var cyan=new Player("Cyan walker","cyan");
        var amber=new Player("Amber walker","amber");
        cyan.Respawn(world); amber.Respawn(world);
        var cyanStep=1;
        var amberStep=path.Length-2;
        int? firstSight=null,cyanHit=null,amberHit=null;
        void Move(Player body,ref int index,int direction)
        {
            var at=BotPoint.At(body);
            while(index>=0 && index<path.Length && at.Distance(path[index])<.002) index+=direction;
            if(index<0 || index>=path.Length) return;
            var to=path[index];
            body.SetMovementInput(Math.Min(1,at.Distance(to)),0,Math.Atan2(to.X-at.X,to.Z-at.Z),crouch,false);
            body.Move(1d/60,world);
            if(!body.Grounded || body.Crouching!=crouch)throw new InvalidDataException("Contact trial lost footing or stance.");
        }
        for(int tick=0;tick<12000;tick++)
        {
            var a=BotPoint.At(cyan);var b=BotPoint.At(amber);
            var yaw=Math.Atan2(b.X-a.X,b.Z-a.Z);
            cyan.SetMovementInput(0,0,yaw,crouch,false); amber.SetMovementInput(0,0,yaw+Math.PI,crouch,false);
            if(mesh.Visible(a,b,cyan.TorsoY,amber.TorsoY))firstSight??=tick;
            if(world.PulseReaches(cyan,amber))cyanHit??=tick;
            if(world.PulseReaches(amber,cyan))amberHit??=tick;
            if(firstSight==0 || cyanHit==0 || amberHit==0)throw new InvalidDataException("Opening starts exposed.");
            if(firstSight.HasValue && cyanHit.HasValue && amberHit.HasValue)
                return new {crouch,route=outer?"east quay":"hall",firstSight,cyanHit,amberHit,cyan=a,amber=b};
            Move(cyan,ref cyanStep,1); Move(amber,ref amberStep,-1);
        }
        throw new InvalidDataException("No moving contact on the opposing walk.");
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Sluice bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Crew,Jugs,new(-6,-10),new(-6,-6),new(-6,3),new(0,3),new(6,3),new(14,4),Machine,Wheel,Gates,
            new(15.25,-44),new(15.25,-29),new(17.75,-36.5),new(20.25,-29),new(20.25,-44),
            new(-28.89,-26.1),new(-22.79,-25.63),new(-26.1,-20.5),new(-26.1,-16.85),new(-6,-8.4)];
        BotPoint? previousGoal=null;
        foreach(var goal in path.Concat(path.Reverse().Skip(1)))
        {
            var route=new BotRoute();
            var origin=BotPoint.At(body);
            int plans=0;
            var peakHeight=body.Y;
            var flatReturn=previousGoal is {} last && last.X==goal.X && (goal.X is 15.25 or 20.25) && Math.Abs(last.Z-goal.Z)==15;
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
