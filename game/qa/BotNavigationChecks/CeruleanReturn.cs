using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class CeruleanReturn
{
    private static readonly BotPoint Medics = new(-7.237,-25.591), Brake = new(23.797,14.585);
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
        var file = Path.Combine(web,"assets","maps","lisbon.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        var homeFile = Path.Combine(fixtures,"residential-routes.json");
        var yardFile = Path.Combine(root,"game","verification","arda-worlds","lisbon-calcada-pavers-yard","route-study.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        using var home = JsonDocument.Parse(File.ReadAllBytes(homeFile));
        using var yard = JsonDocument.Parse(File.ReadAllBytes(yardFile));
        var world = new WorldCatalog(web).Get("lisbon");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,home.RootElement.GetProperty("lisbon"),yard.RootElement,team,crouch));
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = new { places=Hash(placeFile), home=Hash(homeFile), yard=Hash(yardFile) }, tickRate = 60, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Cerulean Lift: four native team/stance circuits and two released bot turn circuits passed.");
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, JsonElement places,
        JsonElement home, JsonElement yard, string team, bool crouch)
    {
        var player = new Player("Clinic walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Cable controls",new(23.104,19.524),cover[1]),
            walker.Inspect("Lift brake",Brake,cover[1]),
            walker.Inspect("Field clinic",new(-9.296,-27.933),cover[0]),
            walker.Inspect("Aid chest",new(-5.481,-26.231),cover[0]),
            walker.Inspect("Lift steps",Medics,cover[0]) };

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
        BothWays("Lift brake to medics through the market",Brake,new(22.8,10),new(18.6,-13.25),new(13,-12),
            new(6,-12),new(-3,-12),new(-3,-20),new(-3,-25.6),Medics);
        BothWays("Market to upper terrace", map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        foreach (var route in map.GetProperty("exteriorRoutes").EnumerateArray())
            BothWays("Exterior return", route.EnumerateArray().Select(Point).ToArray());
        foreach (var fixture in places.EnumerateObject().Where(p => p.Name == "lisbon" || p.Name.StartsWith("lisbon-")))
        {
            var place = fixture.Value;
            var walk = Archived(place.GetProperty("walk"));
            BothWays(fixture.Name, [..Archived(place.GetProperty(team)), ..walk]);
            if (place.TryGetProperty("reverseApproaches",out var reverse))
                BothWays(fixture.Name+" other entrance",[..Archived(reverse.GetProperty(team)),..walk.Reverse()]);
        }
        BothWays("Casa kitchen, sewing room and calÃ§ada exit", [..Archived(home.GetProperty("approach")),
            ..Archived(home.GetProperty("throughHouse")),..Archived(home.GetProperty("secondExit").GetProperty("afterUpper"))]);
        foreach (var continuation in yard.GetProperty("continuations").EnumerateObject())
            BothWays(continuation.Name, Archived(continuation.Value));
        // Exact current guide line around the projecting building in the delivery lane.
        BothWays("Bakery guide",new(-3,-20),new(-3,-12),new(6,-12),new(13,-12),new(18,-8.1),new(22.8,-8.1),
            new(24.95,-8.1),new(25.55,-7.92),new(26.85,-8.55),new(27.6,-10.7),new(29.4,-10.7),new(31.16,-10.7),
            new(31.16,-6),new(31.16,-3.8),new(31.16,-2.6),new(31.16,6.15),new(22.2,6.15));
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
        foreach (var x in new[]{21.125,18.75})
        foreach (var reverse in new[]{false,true})
        {
            var heights = new[]{(-20.4375,0d),(-17.1875,0),(-16.0625,.575),(-13.25,1.15),(-10.4375,.575),(-9.3125,0),(-6.0625,0)};
            if(reverse) Array.Reverse(heights);
            walker.Walk(new(x,heights[0].Item1),approach:true);
            var trace = new List<object>();
            foreach (var (z,deckHeight) in heights)
            {
                walker.Walk(new(x,z));
                if (Math.Abs(player.Y-(x==21.125 ? deckHeight : 0))>.002) throw new InvalidDataException($"Crossing height changed at {x}, {z}.");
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
        Sight("Deck side to side",new(18.75,-13.25),new(23.2,-13.25),
            crouch ? new ArenaBlock(21.125,-13.25,2.25,3.375,1.15) : null);
        Sight("Through both market doors",new(-3.5,-22),new(8,-12),null);
        var panel = world.Blocks.Single(b => Math.Abs(b.X-2.725)<.0001 && b.Z == -20);
        Sight("Through adjacent market wall",new(1.2,-23.5),new(1.2,-16),panel);

        object View(string name,BotPoint start,BotPoint pose,double yaw)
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
                Math.Abs(startHeight)>.002 || Math.Abs(stepHeight)>.002)
                throw new InvalidDataException($"View {name} step {forward:F4} at height {stepHeight:F4}; expected level ground.");
            walker.Walk(at);
            walker.Walk(start,approach:true);
            return new {name,start,pose,yaw,startHeight,stepHeight=Round(stepHeight),forwardMetres=Round(forward),
                returnError=Round(BotPoint.At(player).Distance(start)),ticks=walker.Ticks-ticks};
        }
        var views = new[]{
            View("Market clinic",Medics,new(24,-34),Math.Atan2(-18,20.25)),
            View("Clinic pulleys",Medics,new(21.75,-30),-.76093),
            View("Brake drum",Brake,new(22.6,20.3),-2.38743) };
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,sight,views,walker.Replans,
            totalTicks=walker.Ticks,totalMetres=Round(walker.Metres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Clinic bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Brake,new(22.8,10),new(18.6,-13.25),new(6,-12),new(-3,-12),new(-3,-20),Medics];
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
