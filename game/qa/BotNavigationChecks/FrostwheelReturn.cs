using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class FrostwheelReturn
{
    private static readonly BotPoint Press = new(7.226,16.555), Medics = new(-6.918,-13.779);
    private static BotPoint Point(JsonElement item) => new(item.GetProperty("x").GetDouble(),item.GetProperty("z").GetDouble());
    private static double Round(double value) => Math.Round(value,4);

    internal static async Task Write(string publication, string output)
    {
        static string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
        var server = Hash(Path.Combine(publication,"PrismYard.Server.dll"));
        if (server != Hash(typeof(Player).Assembly.Location)) throw new InvalidDataException("Load the selected publication's server DLL.");
        var web = Path.Combine(publication,"wwwroot");
        var file = Path.Combine(web,"assets","maps","montreal.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var world = new WorldCatalog(web).Get("montreal");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,map.RootElement,team,crouch));
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), tickRate = 60, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Frostwheel: four native team/stance circuits and two released bot turn circuits passed.");
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, string team, bool crouch)
    {
        var player = new Player("Rescue walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Aid outpost",new(-13.33,-9.532),cover[0]),
            walker.Inspect("Market first aid",new(-6.23,-11.145),cover[0]),
            walker.Inspect("Market wheel",Medics,cover[0]),
            walker.Inspect("Forge outpost",new(10.625,16.547),cover[1]),
            walker.Inspect("Press cycle",Press,cover[1]) };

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
        BothWays("Rescue through the market", Press,new(13,16.5),new(15.6,15),new(15.6,3),new(14,3),new(7,3),
            new(7,-2),new(0,-2),new(-6,-2),new(-6,-11),Medics);
        foreach (var route in map.GetProperty("routes").EnumerateObject())
            BothWays(route.Name,route.Value.EnumerateArray().Select(Point).ToArray());
        BothWays("Bicycle walk",new(-3,-2),new(0,-2),new(7,-2),new(7,0),new(7,3),new(14,3),new(22.15,3),
            new(22.65,7.5),new(22.65,9.35),new(22.55,10.5),new(22.55,13.35),new(23.62,14.6),new(23.62,16.5),
            new(23.62,18.6),new(19.8,18.6));
        BothWays("Maple Transom Studio",new(8,19.85),new(8,20.75),new(8,21.4),new(7.47,22.92),new(9.53,22.92),
            new(10.68,22.55),new(11.5,22.55),new(12.25,22.55));
        foreach (var door in map.GetProperty("doors").EnumerateArray())
        {
            var p=Point(door);
            var normal=door.GetProperty("normal");
            var delta=new BotPoint(normal[0].GetDouble()*.65,normal[1].GetDouble()*.65);
            BothWays(door.GetProperty("id").GetString()!,new(p.X-delta.X,p.Z-delta.Z),p,new(p.X+delta.X,p.Z+delta.Z));
        }
        var rooms = new List<object>();
        foreach (var room in world.Rooms)
        {
            walker.Walk(new(room.X,room.Z),approach:true);
            rooms.Add(new { room.Id, reached = BotPoint.At(player) });
        }
        var crossings = new List<object>();
        foreach (var x in new[]{15.75,17.3})
        foreach (var reverse in new[]{false,true})
        {
            var heights = new[]{(-20.25,0d),(-17,0),(-15.875,.7),(-13.5,1.4),(-11.125,.7),(-10,0),(-6.75,0)};
            if(reverse) Array.Reverse(heights);
            walker.Walk(new(x,heights[0].Item1),approach:true);
            var trace = new List<object>();
            foreach (var (z,deckHeight) in heights)
            {
                walker.Walk(new(x,z));
                if (Math.Abs(player.Y-(x==15.75 ? deckHeight : 0))>.002) throw new InvalidDataException($"Crossing height changed at {x}, {z}.");
                trace.Add(new {z,height=Round(player.Y)});
            }
            crossings.Add(new {x,reverse,trace});
        }
        var sight = new List<object>();
        BotPoint west = new(-2,-2), east = new(15.6,3);
        foreach (var reverse in new[]{false,true})
        {
            var start = reverse ? east : west;
            var end = reverse ? west : east;
            walker.Walk(start,approach:true);
            var pose = BotPoint.At(player);
            var length = pose.Distance(end);
            if(world.TracePulse(player.X,player.TorsoY,player.Z,(end.X-pose.X)/length,(end.Z-pose.Z)/length,0,length)!=null)
                throw new InvalidDataException("Lost the interior sightline between the two market doors.");
            sight.Add(new {start,end,metres=Round(length),torsoY=Round(player.TorsoY)});
        }
        object View(string name,BotPoint start,BotPoint pose,double yaw)
        {
            walker.Walk(start,approach:true);
            var ticks = walker.Ticks;
            walker.Walk(pose,approach:true);
            var at = BotPoint.At(player);
            walker.Walk(new(at.X+Math.Sin(yaw),at.Z+Math.Cos(yaw)));
            var forward=at.Distance(BotPoint.At(player));
            if(Math.Abs(forward-1)>.003 || Math.Abs(Math.IEEERemainder(player.Yaw-yaw,2*Math.PI))>.003 || Math.Abs(player.Y)>.001)
                throw new InvalidDataException($"The signed step moved at {name}.");
            walker.Walk(at);
            walker.Walk(start,approach:true);
            return new {name,start,pose,yaw,forwardMetres=Round(forward),returnError=Round(BotPoint.At(player).Distance(start)),ticks=walker.Ticks-ticks};
        }
        var views = new[]{View("Wheel press",Medics,new(-9,-24.4),Math.Atan2(16,19.7)),
            View("Rescue chest",Medics,new(-13,-16.7),.77091),View("Reverse forge approach",Press,new(13,9.25),-1.06795),
            View("Yard press approach",Press,new(10.85,19.1),-2.73172)};
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,sight,views,walker.Replans,
            totalTicks=walker.Ticks,totalMetres=Round(walker.Metres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Rescue bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Press,new(15.6,3),new(7,3),new(7,-2),new(-6,-2),Medics];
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
