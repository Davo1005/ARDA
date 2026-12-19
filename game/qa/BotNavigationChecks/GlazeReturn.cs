using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class GlazeReturn
{
    private static readonly BotPoint Growers = new(-11.323,-25.351), Reject = new(-.701,9.798), Vents = new(-2.407,-21.057);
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
        var file = Path.Combine(web,"assets","maps","seoul.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        var homeFile = Path.Combine(fixtures,"residential-routes.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        using var home = JsonDocument.Parse(File.ReadAllBytes(homeFile));
        var world = new WorldCatalog(web).Get("seoul");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var bots = new List<object>();
        var studioTurns = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true})
            {
                trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,home.RootElement.GetProperty("seoul"),team,crouch));
                // Repeat the identical prefix so the diagnostic sees the exact pose and
                // velocity entering this leg without perturbing the archived circuit.
                studioTurns.Add(Trip(world,mesh,map.RootElement,places.RootElement,home.RootElement.GetProperty("seoul"),team,crouch,traceJamb:true));
            }
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = new { places=Hash(placeFile), home=Hash(homeFile) }, tickRate = 60, trips, bots, studioTurns };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Glaze Circuit: four native team/stance circuits and two released bot turn circuits passed.");
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, JsonElement places,
        JsonElement home, string team, bool crouch, bool traceJamb=false)
    {
        var player = new Player("Kiln return",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Reclaimed trays",new(-15.905,-25.696),cover[0]),
            walker.Inspect("Sprouting bowl",Growers,cover[0]),
            walker.Inspect("Furnace",new(-.933,10.796),cover[1]),
            walker.Inspect("Reject lane",Reject,cover[1]),
            walker.Inspect("Kiln vents",Vents,cover[2]) };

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
        BothWays("Reject lane to Sprouting bowl via Kiln vents",Reject,new(-1.9,8.5),new(-1.9,7),new(-1.9,4),
            new(-3.5,1),new(-3.5,-4),new(-3.5,-14),Vents,new(-3.5,-24.5),Growers);
        BothWays("Paper hall and double-eaved gate", map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        foreach (var route in map.GetProperty("exteriorRoutes").EnumerateArray())
            BothWays("Upper parapet return",route.EnumerateArray().Select(Point).ToArray());
        foreach (var fixture in places.EnumerateObject().Where(p => p.Name == "seoul" || p.Name.StartsWith("seoul-")))
        {
            var place = fixture.Value;
            var walk = Archived(place.GetProperty("walk"));
            BothWays(fixture.Name, [..Archived(place.GetProperty(team)), ..walk]);
            if (place.TryGetProperty("reverseApproaches",out var reverse))
                BothWays(fixture.Name+" other entrance",[..Archived(reverse.GetProperty(team)),..walk.Reverse()]);
        }
        BothWays("Hanok dining room and ondol bedroom", [..Archived(home.GetProperty("approach")),
            ..Archived(home.GetProperty("throughHouse"))]);
        // The current desktop and touch guide turns at z=8.8. The earlier
        // archive above takes the parallel approach at z=8.5.
        BothWays("Current Kiln walk",new(-3.5,-9),new(-3.5,-4),new(-3.5,1),new(-1.9,4),new(-1.9,7),new(-1.9,8.8),
            new(-10.4,8.8),new(-10.4,5.85),new(-14,5.85),new(-16.35,5.85),new(-15.9,8.8),new(-15.7,11.05),new(-15.7,13));
        foreach (var door in map.GetProperty("doors").EnumerateArray())
        {
            var p = Point(door);
            var alongX = door.GetProperty("axis").GetString() == "z";
            var dx = alongX ? .65 : 0;
            var dz = alongX ? 0 : .65;
            BothWays(door.GetProperty("id").GetString()!,new(p.X-dx,p.Z-dz),p,new(p.X+dx,p.Z+dz));
        }
        if (traceJamb) return StudioTurn(world,mesh,player,walker,team,crouch);
        var rooms = new List<object>();
        foreach (var room in world.Rooms)
        {
            walker.Walk(new(room.X,room.Z),approach:true);
            rooms.Add(new { room.Id, reached = BotPoint.At(player) });
        }
        var crossings = new List<object>();
        foreach (var x in new[]{-24d,-25.8})
        foreach (var reverse in new[]{false,true})
        {
            var heights = new[]{(-4.25,0d),(-1,0),(.125,.5),(2.5,1),(4.875,.5),(6,0),(9.25,0)};
            if(reverse) Array.Reverse(heights);
            walker.Walk(new(x,heights[0].Item1),approach:true);
            var trace = new List<object>();
            foreach (var (z,deckHeight) in heights)
            {
                walker.Walk(new(x,z));
                if (Math.Abs(player.Y-(x==-24 ? deckHeight : 0))>.002) throw new InvalidDataException($"Crossing height changed at {x}, {z}.");
                trace.Add(new {z,height=Round(player.Y)});
            }
            crossings.Add(new {x,reverse,trace});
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
        Sight("Across the deck",new(-25.85,2.5),new(-22.35,2.5),
            crouch ? new ArenaBlock(-24,2.5,2,2.5,1) : null);
        Sight("Firing plant lane",new(3.1,12.7),new(3.1,-13.3),null);
        Sight("Across the furnace",new(4,13.6),new(4,4.8),cover[1]);
        Sight("Through both paper hall doors",new(-3.45,-5.5),new(-3.45,8.5),null);
        Sight("Paper hall centre screen",new(-3.5,-5.5),new(-1.9,8.5),cover[6]);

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
            View("Firing plant",Reject,new(3.1,12.7),Math.PI),
            View("Seed tray",Growers,new(-10.82,-19.85),Math.PI),
            View("Sorting belt",Reject,new(7.15,7.75),-1.36122),
            View("Upper parapet",Reject,new(11.5,1),Math.Atan2(4-11.5,9-1),3) };
        // Walk the optional kiln tour from the same cover stop in each direction.
        // Step a metre along the lens axis at each stop, then retrace that step.
        var kiln = new (string name, BotPoint pose, double yaw)[] {
            ("Red jaws",new(-1.12,8.43),Math.PI/2),
            ("Split rim",new(-.087,-10.11),0),
            ("Gold brush",new(2.087,-10.11),0),
            ("Seed bird",new(1.587,-7.84),Math.PI),
            ("Gold repair",new(-.587,-7.84),Math.PI),
            ("First leaves",new(-10.82,-25.81),0)
        };
        var kilnViews = new List<object>();
        foreach (var reverse in new[]{false,true})
        {
            walker.Walk(Vents,approach:true);
            foreach (var stop in reverse ? kiln.Reverse() : kiln)
            {
                walker.Walk(stop.pose,approach:true);
                kilnViews.Add(new {reverse,step=View(stop.name,stop.pose,stop.pose,stop.yaw)});
            }
            walker.Walk(Vents,approach:true);
        }
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,sight,views,kilnViews,walker.Replans,
            totalTicks=walker.Ticks,totalMetres=Round(walker.Metres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object StudioTurn(WorldDefinition world,BotNavigationMesh mesh,Player body,PublishedRouteWalker walker,string team,bool crouch)
    {
        var jamb = world.Blocks.Single(b => b.X == -14.3 && b.Z == 11.05);
        var west = jamb.X-jamb.W/2-Arena.PlayerRadius;
        var north = jamb.Z+jamb.D/2+Arena.PlayerRadius;
        var start = BotPoint.At(body);
        var goal = new BotPoint(-3.5,1);
        var nodes = new List<object>();
        var retry = Array.Empty<BotPoint>();
        object? clearanceControl = null;
        foreach (var cell in mesh.Plan(start,goal,new HashSet<int>()))
        {
            var from = BotPoint.At(body);
            var raw = mesh.Point(cell);
            var target = CoalclayTurn.ClearanceTarget(world,mesh,from,raw);
            var blocked = false;
            try { walker.Walk(target); }
            catch (InvalidDataException e) when (e.Message.StartsWith("Blocked at ")) { blocked=true; }
            var end = BotPoint.At(body);
            if (raw.Distance(new(west,north)) < 1.2 || blocked)
                nodes.Add(new {from,raw,target,end,blocked,remainingMetres=end.Distance(target),
                    eastOfWestBoundary=end.X-west,northOfNorthBoundary=end.Z-north});
            if (!blocked) continue;
            retry = mesh.Plan(end,goal,new HashSet<int>(),cell).Take(6).Select(mesh.Point).ToArray();
            if (retry.Length == 0) throw new InvalidDataException("No route around the north jamb.");
            // Check the old fallback condition against a two-part turn on this
            // diagnostic visitor only. The ordinary archived circuit still replans.
            var northTarget = new BotPoint(raw.X,north+.006);
            var clearFirst = new BotPoint(end.X,north+.006);
            var continuous = mesh.CanWalk(from,northTarget);
            var firstTicks = walker.Ticks;
            walker.Walk(clearFirst);
            var corner = BotPoint.At(body);
            walker.Walk(northTarget);
            var margin = body.Z-north;
            walker.Walk(goal,approach:true);
            clearanceControl = new { northTarget, targetOccupiable=world.CanOccupy(northTarget.X,northTarget.Z),
                singleSegmentVerified=continuous, corner, margin, ticks=walker.Ticks-firstTicks,
                hallError=Round(BotPoint.At(body).Distance(goal)) };
            break;
        }
        return new {team,crouch,start,goal,block="glaze-studio-north-east",west,north,
            radius=Arena.PlayerRadius,scriptedToleranceMetres=.002,nodes,retry,clearanceControl};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Kiln bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Reject,new(-1.9,8.5),new(-1.9,4),new(-3.5,-4),new(-3.5,-14),Vents,Growers];
        foreach (var goal in path.Concat(path.Reverse().Skip(1))) Drive("Bowl return", goal);
        // A slow scripted transition can touch the north jamb before replanning.
        // Exercise the same doorway and the subsequent hall goal with the shipped steering.
        Drive("Enter the studio", new(-16.35,5.85));
        Drive("Inside the north doorway", new(-15.7,10.4));
        Drive("Leave through the north doorway", new(-15.7,12.2), requireNorthDoor:true);
        Drive("Return through the north doorway", new(-15.7,10.4), requireNorthDoor:true);
        Drive("Free route back to paper hall", new(-3.5,1));
        return new {team,turns};

        void Drive(string name,BotPoint goal,bool requireNorthDoor=false)
        {
            var route=new BotRoute();
            var origin=BotPoint.At(body);
            int plans=0;
            var crossedNorthDoor=false;
            var nearJamb = new List<object>();
            int lastNode=-1;
            int jambContactTicks=0;
            object? jambPass=null;
            for(int tick=0;;tick++)
            {
                if(tick>=7200)throw new InvalidDataException($"Bot stalled at {BotPoint.At(body)} before {goal}.");
                var now=TimeSpan.FromSeconds(tick/60d);
                if(tick%24==0 && route.NeedsPlan(now,goal)) {route.Plan(mesh,BotPoint.At(body),goal,new HashSet<int>(),now);plans++;}
                route.Steer(body,mesh,now,null);
                if (route.Cursor < route.Cells.Count && route.Cells[route.Cursor] != lastNode &&
                    BotPoint.At(body).Distance(new(-15.05,11.6)) < 1.4)
                {
                    lastNode = route.Cells[route.Cursor];
                    nearJamb.Add(new {tick, position=BotPoint.At(body),target=mesh.Point(lastNode)});
                }
                var before=BotPoint.At(body);
                body.Move(1d/60,world);
                if (Math.Abs(body.X+15.05)<1e-7 && Math.Abs(body.Z-11.6)<.05) jambContactTicks++;
                if (before.X<=-15.05 && body.X>-15.05 && Math.Abs(body.Z-11.6)<.2)
                    jambPass=new {tick,before,after=BotPoint.At(body),northMargin=body.Z-11.6};
                if ((before.Z-11.05)*(body.Z-11.05)<=0 && Math.Abs(body.X+15.7)<=.66) crossedNorthDoor=true;
                if(!world.CanOccupy(body.X,body.Z) || !body.Grounded)throw new InvalidDataException("Bot left the ground.");
                if(!route.Arrived)continue;
                var error = BotPoint.At(body).Distance(goal);
                if(error>.81)throw new InvalidDataException($"Bot missed {goal} by {error}.");
                if (requireNorthDoor && !crossedNorthDoor) throw new InvalidDataException($"Bot missed the studio doorway on {name}.");
                turns.Add(new {name,origin,goal,plans,ticks=tick+1,error=Round(error),crossedNorthDoor,nearJamb,jambContactTicks,jambPass});
                break;
            }
        }
    }
}
