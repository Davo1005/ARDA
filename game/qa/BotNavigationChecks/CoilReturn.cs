using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class CoilReturn
{
    private static readonly BotPoint Letter = new(-3.51,-17.829), Parcel = new(5.226,10.33), Lockers = new(6.557,-20.093);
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
        var file = Path.Combine(web,"assets","maps","tokyo.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        var homeFile = Path.Combine(fixtures,"residential-routes.json");
        var yardFile = Path.Combine(root,"game","verification","arda-worlds","tokyo-umbrella-yard","route-study.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        using var home = JsonDocument.Parse(File.ReadAllBytes(homeFile));
        using var yard = JsonDocument.Parse(File.ReadAllBytes(yardFile));
        var world = new WorldCatalog(web).Get("tokyo");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,home.RootElement.GetProperty("tokyo"),yard.RootElement,team,crouch));
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = new { places=Hash(placeFile), home=Hash(homeFile), yard=Hash(yardFile) }, tickRate = 60, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Coil Market: four native team/stance circuits and two released bot turn circuits passed.");
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, JsonElement places,
        JsonElement home, JsonElement yard, string team, bool crouch)
    {
        var player = new Player("Courier walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Courier truck",new(-3.062,-20.318),cover[0]),
            walker.Inspect("Sealed letter",Letter,cover[0]),
            walker.Inspect("Sorting gantry",new(7.796,19.933),cover[1]),
            walker.Inspect("Parcel hold",Parcel,cover[1]),
            walker.Inspect("Courier lockers",Lockers,cover[2]) };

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
        BothWays("Parcel hold to sealed letter via gate 07 and lockers",Parcel,new(5.85,9.4),new(5.85,4),
            new(0,3),new(0,-16),new(0,-18.8),Lockers,new(0,-19),Letter);
        BothWays("Rail underpass", map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        foreach (var route in map.GetProperty("exteriorRoutes").EnumerateArray())
            BothWays("Ground return",route.EnumerateArray().Select(Point).ToArray());
        var district = map.GetProperty("district");
        BothWays("Station market",district.GetProperty("walk").EnumerateArray().Select(Point).ToArray());
        foreach (var route in district.GetProperty("routes").EnumerateArray())
            BothWays(route.GetProperty("id").GetString()!,route.GetProperty("points").EnumerateArray().Select(Point).ToArray());
        foreach (var street in district.GetProperty("streets").EnumerateArray())
            BothWays(street.GetProperty("name").GetString()!,street.GetProperty("path").EnumerateArray().Select(Point).ToArray());
        foreach (var fixture in places.EnumerateObject().Where(p => p.Name == "tokyo" || p.Name.StartsWith("tokyo-")))
        {
            var place = fixture.Value;
            var walk = Archived(place.GetProperty("walk"));
            BothWays(fixture.Name, [..Archived(place.GetProperty(team)), ..walk]);
            if (place.TryGetProperty("reverseApproaches",out var reverse))
                BothWays(fixture.Name+" other entrance",[..Archived(reverse.GetProperty(team)),..walk.Reverse()]);
        }
        BothWays("Printmaker's kitchen and tatami room", [..Archived(home.GetProperty("approach")),
            ..Archived(home.GetProperty("throughHouse"))]);
        foreach (var continuation in yard.GetProperty("continuations").EnumerateObject())
            BothWays(continuation.Name,Archived(continuation.Value));
        BothWays("Current Market walk",new(39,-12.05),new(39,-9),new(39,-4.4),new(37.85,-4.4),new(39,-1.15),
            new(39,.70),new(39,2.6),new(48.75,2.6),new(48.75,-1.52),new(48.75,-5.05));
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
        foreach (var x in new[]{-3.5,-5.6})
        foreach (var reverse in new[]{false,true})
        {
            var heights = new[]{(-6.75,0d),(-3.5,0),(-2.375,.55),(0,1.1),(2.375,.55),(3.5,0),(6.75,0)};
            if(reverse) Array.Reverse(heights);
            walker.Walk(new(x,heights[0].Item1),approach:true);
            var trace = new List<object>();
            foreach (var (z,deckHeight) in heights)
            {
                walker.Walk(new(x,z));
                if (Math.Abs(player.Y-(x==-3.5 ? deckHeight : 0))>.002) throw new InvalidDataException($"Crossing height changed at {x}, {z}.");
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
        Sight("Across the raised deck",new(-5.9,0),new(-1.6,0),
            crouch ? new ArenaBlock(-3.5,0,2,2.5,1.1) : null);
        Sight("Gate 07 under the railway",new(0,-16),new(0,9),null);
        Sight("Across the courier lockers",new(4,-20),new(4,-12),cover[2]);
        Sight("Across parcel hold",new(6,11.4),new(6,19.7),cover[1]);
        Sight("Through the two print-shop doors",new(42.4,10),new(53.1,10),null);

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
            View("Dispatch gate",Letter,new(0,-16),0),
            View("Locker row",Letter,new(5,-24),-.255),
            View("Sorting tray",Parcel,new(6,21.1),Math.PI),
            View("Loading deck",Parcel,new(56,2),Math.PI,1.6) };
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,sight,views,walker.Replans,
            totalTicks=walker.Ticks,totalMetres=Round(walker.Metres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Courier bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Parcel,new(5.85,4),new(0,3),new(0,-16),new(0,-18.8),Lockers,Letter];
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
