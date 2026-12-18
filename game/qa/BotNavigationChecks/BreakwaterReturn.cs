using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class BreakwaterReturn
{
    private static readonly BotPoint Tug = new(-3.529,-7.99), Reserve = new(-4.274,6.463), Ring = new(-6.988,-5.662);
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
        var file = Path.Combine(web,"assets","maps","harbor.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        var yardFile = Path.Combine(root,"game","verification","arda-worlds","harbor-pilot-landing","route-study.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        using var yard = JsonDocument.Parse(File.ReadAllBytes(yardFile));
        var world = new WorldCatalog(web).Get("harbor");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,yard.RootElement,team,crouch));
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = new { places=Hash(placeFile), yard=Hash(yardFile) }, tickRate = 60, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Breakwater: four native team/stance circuits and two released bot turn circuits passed.");
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, JsonElement places,
        JsonElement yard, string team, bool crouch)
    {
        var player = new Player("Harbor walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Tug pump",new(-.403,-.577),cover[0]),
            walker.Inspect("Water tug",Tug,cover[0]),
            walker.Inspect("Charge bank",new(-1.704,6.933),cover[1]),
            walker.Inspect("Tug reserve",Reserve,cover[1]),
            walker.Inspect("Life ring locker",Ring,cover[3]) };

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
        BothWays("Life ring locker to water tug and charge bank",Ring,Tug,new(-.8,-7.99),new(-.8,-3.3),new(-.8,4.2),new(-2,5.5),Reserve);
        BothWays("Centre pier lane",new(0,-8),new(0,8));
        BothWays("Pier and shed lane",new(10,-8),new(10,8));
        BothWays("East guardrail",new(14.33,-13.3),new(14.33,13.3));
        BothWays("North dock edge",new(-13.7,14.25),new(14.25,14.25));
        BothWays("South dock edge to pilot gangway",new(-13.7,-14.25),new(-2,-14.25),new(-2,-8),new(2.42,-7.85));
        foreach (var fixture in places.EnumerateObject().Where(p => p.Name == "harbor" || p.Name.StartsWith("harbor-")))
        {
            var place = fixture.Value;
            var walk = Archived(place.GetProperty("walk"));
            BothWays(fixture.Name, [..Archived(place.GetProperty(team)), ..walk]);
            if (place.TryGetProperty("reverseApproaches",out var reverse))
                BothWays(fixture.Name+" other entrance",[..Archived(reverse.GetProperty(team)),..walk.Reverse()]);
        }
        foreach (var continuation in yard.GetProperty("continuations").EnumerateObject())
            BothWays(continuation.Name,Archived(continuation.Value));
        BothWays("Signed Quay walk",new(10,-5.4),new(10,-2.58),new(11.55,-1.60),new(10.05,-2.56),new(10,-4.76),
            new(10,-7.85),new(2.42,-7.85),new(2.42,-10.65),new(2.42,-13.12),new(3.05,-13.58));
        BothWays("Shed south door",new(10,-4.25),new(10,-3.6),new(10,-2.95));
        BothWays("Shed north door",new(10,4.25),new(10,3.6),new(10,2.95));
        var rooms = new List<object>();
        foreach (var room in world.Rooms)
        {
            walker.Walk(new(room.X,room.Z),approach:true);
            rooms.Add(new { room.Id, reached = BotPoint.At(player) });
        }
        var crossings = new List<object>();
        foreach (var x in new[]{1.5,0d})
        foreach (var reverse in new[]{false,true})
        {
            var heights = new[]{(-6.5,0d),(-3.25,0),(-2.25,.4),(0,.8),(2.25,.4),(3.25,0),(6.5,0)};
            if(reverse) Array.Reverse(heights);
            walker.Walk(new(x,heights[0].Item1),approach:true);
            var trace = new List<object>();
            foreach (var (z,deckHeight) in heights)
            {
                walker.Walk(new(x,z));
                if (Math.Abs(player.Y-(x==1.5 ? deckHeight : 0))>.002) throw new InvalidDataException($"Crossing height changed at {x}, {z}.");
                trace.Add(new {z,height=Round(player.Y)});
            }
            crossings.Add(new {x,reverse,trace});
        }
        var landing = new List<object>();
        var pilot = places.GetProperty("harbor-pilot-landing");
        var readings = pilot.GetProperty("heights").EnumerateArray().ToArray();
        foreach (var reverse in new[] { false,true })
        {
            var points = reverse ? readings.Reverse().ToArray() : readings;
            walker.Walk(Point(points[0]),approach:true);
            var samples = new List<object>();
            foreach (var reading in points)
            {
                walker.Walk(Point(reading));
                var expected = reading.GetProperty("y").GetDouble();
                if (Math.Abs(player.Y-expected)>.002) throw new InvalidDataException("Pilot gangway or east return changed height.");
                samples.Add(new { pose=BotPoint.At(player),height=Round(player.Y),expected });
            }
            landing.Add(new { reverse,samples });
        }
        var boundaries = new List<object>();
        int pushTicks=0;
        double pushMetres=0;
        void Boundary(string name,BotPoint start,double dx,double dz,double limit,double height)
        {
            walker.Walk(start,approach:true);
            var at=BotPoint.At(player);
            player.SetMovementInput(1,0,Math.Atan2(dx,dz),crouch,false);
            for (int t=0;t<60;t++)
            {
                var previous=BotPoint.At(player);
                player.Move(1d/60,world);
                pushMetres+=previous.Distance(BotPoint.At(player));
                pushTicks++;
                if (dx*player.X+dz*player.Z>limit+.00001 || !world.CanOccupy(player.X,player.Z) ||
                    !player.Grounded || player.Crouching!=crouch || Math.Abs(player.Y-height)>.001)
                    throw new InvalidDataException($"Crossed {name}.");
            }
            var reached=BotPoint.At(player);
            if (Math.Abs(dx*reached.X+dz*reached.Z-limit)>.002) throw new InvalidDataException($"Did not reach {name}.");
            walker.Walk(at);
            boundaries.Add(new {name,start,reached,height,limit,pushTicks=60,returnError=Round(BotPoint.At(player).Distance(at))});
        }
        const double dockEdge=15; // The visible dock and east rail meet the water here.
        if (world.HalfSize!=dockEdge) throw new InvalidDataException("Water boundary no longer matches the pier.");
        var edge=dockEdge-Arena.PlayerRadius;
        Boundary("East water rail",new(14,8),1,0,edge,0);
        Boundary("South quay lip",new(-3,-13.7),0,-1,edge,0);
        Boundary("North quay lip",new(8,13.7),0,1,edge,0);
        Boundary("Pilot seaward guard",new(3.05,-13.58),0,-1,14.62-.035-Arena.PlayerRadius,.54);
        Boundary("Pilot west guard",new(2.42,-13.1),-1,0,-1.18-.035-Arena.PlayerRadius,.54);
        var sight = new List<object>();
        void Sight(string name, BotPoint a, BotPoint b, ArenaBlock? expectedBlock,double slope=0)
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
                var hit = world.TracePulse(player.X,player.TorsoY,player.Z,dx,dz,slope,length);
                if (expectedBlock == null ? hit.HasValue :
                    hit == null || Arena.PulseBlockEntry(player.X,player.Z,dx,dz,length,expectedBlock) is not {} face ||
                    Math.Abs(hit.Value.Distance-face) > .002)
                    throw new InvalidDataException($"Sight changed on {name}, reversed: {reverse}.");
                sight.Add(new { name, start, end, metres = Round(length), torsoY = Round(player.TorsoY),slope,
                    hitMetres = hit.HasValue ? Round(hit.Value.Distance) : (double?)null });
            }
        }
        // The crouched horizontal torso ray also clears this 0.8 m crossing.
        // A shallow downward ray reaches its side only in the lower stance.
        var deck = new ArenaBlock(1.5,0,1.8,2.5,.8);
        Sight("Level across the deck",new(-.8,0),new(3.8,0),null);
        Sight("Downward across the deck",new(-.8,0),new(3.8,0),crouch ? deck : null,-.05);
        Sight("Through both shed doors",new(10,-5.4),new(10,5.3),null);
        Sight("Along the centre pier",new(0,-8),new(0,8),null);
        Sight("Across charge bank",new(-3.5,.9),new(-3.5,5.8),cover[1]);
        Sight("Open east pier",new(14.33,-8),new(14.33,8),null);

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
            View("Water tug from the quay",Tug,new(-3,-11),Math.Atan2(-7,-6)),
            View("Transfer hose",Tug,new(-9.1,-5),-2.95),
            View("Battery feed",Reserve,new(5,-10.1),-.80) };
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,landing,boundaries,sight,views,walker.Replans,
            totalTicks=walker.Ticks+pushTicks,totalMetres=Round(walker.Metres+pushMetres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Harbor bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Ring,Tug,new(-.8,-7.99),new(-.8,4.2),Reserve,new(10,3.6),new(11.5,0),new(10,-3.6),new(2.42,-7.85),new(3.05,-13.58),new(9.21,-13.55)];
        foreach(var goal in path.Concat(path.Reverse().Skip(1)))
        {
            var route=new BotRoute();
            var origin=BotPoint.At(body);
            int plans=0;
            for(int tick=0;;tick++)
            {
                if(tick>=7200)throw new InvalidDataException($"Bot stalled at {BotPoint.At(body)} before {goal}.");
                var now=TimeSpan.FromSeconds(tick/60d);
                if(tick%24==0 && route.NeedsPlan(now,goal)) {route.Plan(mesh,BotPoint.At(body),goal,new HashSet<int>(),now);plans++;}
                route.Steer(body,mesh,now,null);
                body.Move(1d/60,world);
                if(!world.CanOccupy(body.X,body.Z) || !body.Grounded)throw new InvalidDataException("Bot left the ground.");
                if(!route.Arrived)continue;
                var error = BotPoint.At(body).Distance(goal);
                if(error>.81)throw new InvalidDataException($"Bot missed {goal} by {error}.");
                turns.Add(new {origin,goal,plans,ticks=tick+1,error=Round(error)});
                break;
            }
        }
        return new {team,turns};
    }
}
