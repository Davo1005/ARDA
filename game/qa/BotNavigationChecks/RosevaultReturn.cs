using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class RosevaultReturn
{
    private static readonly BotPoint Crew = new(-3.386,-15.263), Machine = new(-23.446,12.155), Relay = new(.862,.312);
    private static readonly BotPoint Radio = new(.86,-15), Sorter = new(-25.45,13);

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
        var file = Path.Combine(web,"assets","maps","yerevan.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        var homesFile=Path.Combine(fixtures,"residential-routes.json");
        using var homeRoutes=JsonDocument.Parse(File.ReadAllBytes(homesFile));
        var world = new WorldCatalog(web).Get("yerevan");
        var mesh = await BotNavigationMesh.Load(world);
        var views = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
            foreach (var crouch in new[]{false,true}) views.Add(Scenic(world,mesh,team,crouch));
        Console.WriteLine("Radio link and Sorter pause: eight native one-metre walks and returns passed.");
        var trips = new List<object>();
        var contacts = new List<object>();
        var protections = new List<object>();
        var doorReturns = new List<object>();
        foreach (var crouch in new[]{false,true})
            protections.Add(ProtectedSeats(world,mesh,crouch));
        foreach(var crouch in new[]{false,true})
            foreach(var outer in new[]{false,true})
                contacts.Add(FirstContact(world,mesh,crouch,outer));
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            bots.Add(BotTurns(world,mesh,team));
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,homeRoutes.RootElement.GetProperty("yerevan"),team,crouch));
            foreach (var crouch in new[]{false,true})
                for (int seat=0;seat<8;seat++)
                    doorReturns.Add(SeatDoors(world,mesh,map.RootElement,team,seat,crouch));

        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = new {places=Hash(placeFile), homes=Hash(homesFile)}, tickRate = 60, views, protections, contacts, doorReturns, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Rosevault: four native team/stance circuits and two released bot turn circuits passed.");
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
            if(!door.GetProperty("open").GetBoolean())
            {
                if(world.CanOccupy(centre.X,centre.Z))throw new InvalidDataException("A sealed carriage door opened.");
                continue;
            }
            var alongX=door.GetProperty("normal")[0].GetDouble()!=0;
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
        foreach(var (name,stop,index) in new[]{("Station clock",Crew,0),("Clock echo",Machine,1),("Platform relay",Relay,6)})
        {
            var observation=walker.Inspect(name,stop,world.Frontline!.Cover[index]);
            walker.Walk(stop);
            walker.Walk(spawn,approach:true);
            shelterReturns.Add(new {observation,returnError=Round(BotPoint.At(visitor).Distance(spawn))});
        }
        return new {team,slot=slot+1,crouch,spawn,doors,shelterReturns,walker.Ticks,walker.Replans};
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, JsonElement places, JsonElement home,
        string team, bool crouch)
    {
        var player = new Player("Station walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Luggage sorter",new(-13.153,10.507),cover[1]),
            walker.Inspect("Station clock",Crew,cover[0]),walker.Inspect("Clock echo",Machine,cover[1]),
            walker.Inspect("Platform relay",Relay,cover[6]),walker.Inspect("Field radio",new(-1.067,-13.204),cover[0]),
            walker.Inspect("Waiting-room platform bench",new(-6.7,34.2),world.Blocks.Single(b=>b.X==-6.7 && b.Z==32.05)),
            walker.Inspect("Clockmaker dial bench",new(-15.85,32.15),world.Blocks.Single(b=>b.X==-15.2 && b.Z==34.27)),
            walker.Inspect("Fired karas",new(-43.3,57.68),world.Blocks.Single(b=>b.X==-45.75 && b.Z==57.68)) };

        var routes = new List<object>();
        void BothWays(string name, params BotPoint[] points)
        {
            foreach (var reverse in new[]{false,true})
            {
                var path = reverse ? points.Reverse().ToArray() : points;
                walker.Walk(path[0],approach:true);
                var start = walker.Ticks;
                var distance = walker.Metres;
                foreach (var p in path.Skip(1)) { try { walker.Walk(p); } catch (InvalidDataException ex) { throw new InvalidDataException($"{name} reverse={reverse} toward {p}",ex); } }
                routes.Add(new { name, reverse, start = path[0], end = path[^1], stops = path.Length,
                    metres = Round(walker.Metres-distance), ticks = walker.Ticks-start });
            }
        }
        BothWays("Original platform walk past the carriage",map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        foreach (var district in map.GetProperty("districtRoutes").EnumerateObject())
            BothWays(district.Name,district.Value.EnumerateArray().Select(row=>new BotPoint(row[1].GetDouble(),row[3].GetDouble())).ToArray());
        BothWays("Residential house, balcony and Potters lane wicket",[..Archived(home.GetProperty("approach")),
            ..Archived(home.GetProperty("throughHouse")),..Archived(home.GetProperty("secondExit").GetProperty("afterUpper"))]);
        BothWays("Signed Station walk",new(-2,12),new(-2,27),new(-16.7,27),new(-16.7,29.45),new(-16.7,30.65),
            new(-15.85,32.55),new(-20,32.55),new(-21.75,32.55),new(-21.75,34.15),new(-37.45,33.95),
            new(-37.45,35.85),new(-37.45,39),new(-35.35,54.7),new(-35.35,57.15),new(-37.1,57.15));
        foreach (var fixture in places.EnumerateObject().Where(p => p.Name=="yerevan" || p.Value.TryGetProperty("city",out var city) && city.GetString()=="yerevan"))
        {
            var place = fixture.Value;
            var archiveWalk = Archived(place.GetProperty("walk"));
            BothWays(fixture.Name, [..Archived(place.GetProperty(team)), ..archiveWalk]);
            if (place.TryGetProperty("reverseApproaches",out var reverse))
                BothWays(fixture.Name+" other entrance",[..Archived(reverse.GetProperty(team)),..archiveWalk.Reverse()]);
        }
        foreach (var door in map.GetProperty("doors").EnumerateArray())
        {
            if(!door.GetProperty("open").GetBoolean())continue;
            var p = Point(door);
            var alongX = door.GetProperty("normal")[0].GetDouble()!=0;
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
        foreach(var x in new[]{-5.5,-7.625,-3.875})
        {
            var deck=x==-5.5;
            var profile=new[]{(-11.625,0d),(-8.375,0),(-7,.575),(-5.625,1.15),(-3.5,1.15),
                (-1.375,1.15),(0,.575),(1.375,0),(2.875,0)};
            Crossing(deck?"Platform crossing":$"Platform bypass x={x}",profile.Select(p=>(new BotPoint(x,p.Item1),deck?p.Item2:0)).ToArray());
        }
        foreach(var district in map.GetProperty("districtRoutes").EnumerateObject().Where(d=>d.Name!="market-bypass"))
            Crossing(district.Name+" elevations",district.Value.EnumerateArray().Select(row=>
                (new BotPoint(row[1].GetDouble(),row[3].GetDouble()),row[2].GetDouble())).ToArray());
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
        Sight("Across platform crossing",new(-7.625,-3.5),new(-3.875,-3.5),crouch?new ArenaBlock(-5.5,-3.5,2.25,4.25,1.15):null);
        Sight("Platform west bypass",new(-7.625,-11.625),new(-7.625,2.875),null);
        Sight("Platform east bypass",new(-3.875,-11.625),new(-3.875,2.875),null);
        Sight("Platform entrance to waiting room",new(-3.2,29.7),new(-3.2,33),null);
        Sight("Market entrance to waiting room",new(-10.55,34.2),new(-7.3,34.2),null);
        Sight("Clockmaker market door",new(-16.7,28.6),new(-16.7,31.5),null);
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
                // The adjacent relay leaves a narrow but walkable shoulder beside Platform 02.
                if(i==2 && offset==1)x=-3.64;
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
        var player = new Player("Station observer",team);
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
            View("Radio link",Crew,Radio,-Math.PI/2),
            View("Sorter pause",Machine,Sorter,Math.PI/2) };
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
            // Survey the floor and both ramp profiles up to the equipment.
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
        var radio=world.Frontline!.Cover[0];
        var sorter=world.Frontline.Cover[1];
        var relay=world.Frontline.Cover[6];
        // Each equipment instance is rotated +pi/2: local u runs toward -z.
        void Face(string name,BotPoint stand,ArenaBlock block,int side,double u,double v,double depth,double eye) =>
            Ray(name,stand,block.X+side*depth*block.W,v*block.H,block.Z-u*block.D,eye,block);
        foreach(var eye in new[]{normalEye,.95})
        {
            foreach(var (side,pose) in new[]{(1,Radio),(-1,new BotPoint(-7.93,-15))})
            {
                foreach(var u in new[]{.045,.12,.27}) Face("Radio terminal pin",pose,radio,side,u,.632,.469,eye);
                Face("Radio clock token",pose,radio,side,-.27,.746,.481,eye);
                Face("Radio strap fastening",pose,radio,side,-.27,.88,.452,eye);
            }
            foreach(var (side,pose) in new[]{(-1,Sorter),(1,new BotPoint(-14.29,13))})
            {
                Face("Sorter held clock token",pose,sorter,side,.162,.607,.461,eye);
                Face("Sorter waveform first bar",pose,sorter,side,-.095,.82,.415,eye);
                Face("Sorter waveform last bar",pose,sorter,side,.073,.737,.415,eye);
                Face("Interrupted sorter pulse",pose,sorter,side,-.0115,.776,.419,eye);
            }
        }
        Face("Platform relay east face",Relay,relay,1,0,.65,.4,normalEye);
        Face("Platform relay west face",new(-5.4,2.6),relay,-1,0,.65,.4,normalEye);
        return new {team,crouch,views,sight};
    }
    // Advance two opposing seat-one players along the same authored route. Record
    // the first moving torso sight and aimed pulse after the protected start.
    private static object FirstContact(WorldDefinition world,BotNavigationMesh mesh,bool crouch,bool outer)
    {
        var x=outer?4.2:-2;
        BotPoint[] path=[new(-2,-19),new(x,-19),new(x,12),new(-4,12)];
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
                return new {crouch,route=outer?"carriage lane":"platform lane",firstSight,cyanHit,amberHit,cyan=a,amber=b};
            Move(cyan,ref cyanStep,1); Move(amber,ref amberStep,-1);
        }
        throw new InvalidDataException("No moving contact on the opposing walk.");
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Station bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Crew,Radio,Relay,new(-7.625,-11.625),new(-7.625,-4),new(-7.625,2.875),new(-5.5,-3.5),
            new(-3.875,-11.625),new(-3.875,-4),new(-3.875,2.875),new(-2,27),new(-3.2,31),new(-4.15,34.75),new(-9.25,34.2),
            new(-16.7,29.45),new(-15.85,32.55),new(-21.75,32.55),Machine,Sorter,new(-25.25,34),
            new(-27.25,51.1),new(-18.35,49.4),new(-33.4,57.15),new(-37.1,57.15),new(-39.65,53.6),new(-43.48,56.34),new(-36.55,60)];
        BotPoint? previousGoal=null;
        foreach(var goal in path.Concat(path.Reverse().Skip(1)))
        {
            var route=new BotRoute();
            var origin=BotPoint.At(body);
            int plans=0;
            var peakHeight=body.Y;
            var flatReturn=previousGoal is {} last && last.X==goal.X && (goal.X is -7.625 or -3.875);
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
                if(flatReturn && peakHeight>.002)throw new InvalidDataException($"A bot reached {peakHeight} on the ground return {origin} to {goal}.");
                turns.Add(new {origin,goal,plans,ticks=tick+1,error=Round(error),flatReturn,peakHeight=Round(peakHeight)});
                previousGoal=goal;
                break;
            }
        }
        return new {team,turns};
    }
}
