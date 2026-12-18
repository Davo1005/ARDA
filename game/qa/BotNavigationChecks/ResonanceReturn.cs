using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class ResonanceReturn
{
    private static readonly BotPoint Radio = new(-4.737,-8.706), Receiver = new(6,2.381);
    private static BotPoint Point(JsonElement item) => new(item.GetProperty("x").GetDouble(),item.GetProperty("z").GetDouble());
    private static double Round(double value) => Math.Round(value,4);

    internal static async Task Write(string publication, string output)
    {
        static string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
        var server = Hash(Path.Combine(publication,"PrismYard.Server.dll"));
        if (server != Hash(typeof(Player).Assembly.Location)) throw new InvalidDataException("Load the selected publication's server DLL.");
        var web = Path.Combine(publication,"wwwroot");
        var file = Path.Combine(web,"assets","maps","rio-de-janeiro.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var world = new WorldCatalog(web).Get("rio-de-janeiro");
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
        Console.WriteLine("Resonance: four native team/stance circuits and two released bot turn circuits passed.");
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, string team, bool crouch)
    {
        var player = new Player("Radio walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Field radio",new(-3.204,-1.067),cover[0]),
            walker.Inspect("Five beats",Radio,cover[0]),
            walker.Inspect("Receiver",new(1.828,11.672),cover[1]),
            walker.Inspect("Carrier loop",Receiver,cover[1]),
            walker.Inspect("Speaker bank, north face",new(2.13,24.608),cover[6]),
            walker.Inspect("Speaker bank, south face",new(-.125,16.75),cover[6]) };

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
        BothWays("Field radio to receiver", Radio, new(1,-8.7), new(1,-3.5), new(6,-3.5), Receiver);
        BothWays("Radio terrace", map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        var district = map.GetProperty("district");
        foreach (var route in district.GetProperty("routes").EnumerateArray())
            BothWays(route.GetProperty("id").GetString()!, route.GetProperty("points").EnumerateArray().Select(Point).ToArray());

        // Signed rehearsal, instrument workshop and Netmaker's House walks.
        BothWays("Rehearsal walk",
            new(1,-8.7), new(-22.4,-8.7), new(-22.4,-5.39), new(-22.4,-2.4), new(-23.5,-0.15),
            new(-25.34,-0.15), new(-27.65,-0.15), new(-27.65,9.6));
        BothWays("Music stand to maker’s bench",
            new(-22.4,-2.4), new(-23.54,-1.85), new(-23.54,-0.6), new(-24.3,-0.15), new(-25.34,-0.15),
            new(-27.65,-0.15), new(-27.65,5.2), new(-26.4,5.2), new(-25.3,5.2), new(-24.58,5.2),
            new(-23.48,5.38), new(-23.48,4.43), new(-22.55,5.65), new(-21.62,4.43), new(-21.62,5.38),
            new(-22.55,6.38), new(-21.14,6.64), new(-21.14,7.53), new(-21.14,9.6));
        BothWays("Workshop continuation",
            new(-26.4,9.6), new(-26.4,14.7), new(-23.05,14.7), new(-19.9,14.7), new(-19.9,15.7),
            new(-10.95,15.7), new(-8.75,15.7));
        BothWays("Beco continuation",
            new(-27.65,5.2), new(-27.65,-0.15), new(-25.34,-0.15), new(-24.3,-0.15), new(-23.54,-0.6),
            new(-22.4,-2.4), new(-22.4,-5.39), new(-22.4,-8.7));
        BothWays("Netmaker’s House",
            new(1,15.7), new(-8.75,15.7), new(-8.75,21.8), new(-13.4,21.8), new(-13.6,19.8),
            new(-17.5,19.8), new(-17.5,23.7), new(-15.9,23.7), new(-12,23.7));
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
        foreach (var x in new[]{4d,6d})
        foreach (var reverse in new[]{false,true})
        {
            var heights = new[]{(-5.75,0d),(-2.5,0),(-1.375,.55),(1,1.1),(3.375,.55),(4.5,0),(6.125,0)};
            if(reverse) Array.Reverse(heights);
            walker.Walk(new(x,heights[0].Item1),approach:true);
            var trace = new List<object>();
            foreach (var (z,deckHeight) in heights)
            {
                walker.Walk(new(x,z));
                if (Math.Abs(player.Y-(x==4 ? deckHeight : 0))>.002) throw new InvalidDataException($"Crossing height changed at {x}, {z}.");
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
        // Standing torso height clears the 1.1 m deck. A crouched ray meets
        // the leading platform face. The bank screens either stance.
        Sight("Across deck", new(1.75,1), new(6.25,1), crouch ? new ArenaBlock(4,1,2,2.5,1.1) : null);
        Sight("Across speaker bank", new(-.125,16.75), new(-.125,25.25), cover[6]);
        Sight("Beside speaker bank", new(2.5,16.75), new(2.5,25.25), null);
        var edge = map.GetProperty("blocks").EnumerateArray().Single(b => b.GetProperty("id").GetString() == "quay-edge");
        var landwardLimit = edge.GetProperty("x").GetDouble() - edge.GetProperty("w").GetDouble()/2 - Arena.PlayerRadius;
        var wallTicks = 0;
        var wallMetres = 0d;
        object View(string name,BotPoint start,BotPoint pose,double yaw,bool waterfront = false)
        {
            walker.Walk(start,approach:true);
            var ticks = walker.Ticks;
            walker.Walk(pose,approach:true);
            var at = BotPoint.At(player);
            var height = player.Y;
            walker.Walk(new(at.X+Math.Sin(yaw),at.Z+Math.Cos(yaw)));
            var stepped = BotPoint.At(player);
            var forward=at.Distance(stepped);
            if(Math.Abs(forward-1)>.003 || Math.Abs(Math.IEEERemainder(player.Yaw-yaw,2*Math.PI))>.003 ||
                Math.Abs(height)>.001 || Math.Abs(player.Y)>.001)
                throw new InvalidDataException($"The signed step moved at {name}.");
            walker.Walk(at);
            var stepReturnError = at.Distance(BotPoint.At(player));
            object? seawall = null;
            const int pushTicks = 60;
            if (waterfront)
            {
                var clearance = landwardLimit-stepped.X;
                if (clearance <= 0) throw new InvalidDataException($"{name} crossed the seawall.");
                // Push directly towards the water for a full second. Verify every tick
                // stays on land, then walk back from the wall using normal input.
                player.SetMovementInput(1,0,Math.PI/2,crouch,false);
                for (var t=0; t<pushTicks; t++)
                {
                    var before = BotPoint.At(player);
                    player.Move(1d/60,world);
                    wallMetres += before.Distance(BotPoint.At(player));
                    if (player.X>landwardLimit+.000001 || !world.CanOccupy(player.X,player.Z) ||
                        !player.Grounded || player.Crouching!=crouch || Math.Abs(player.Y)>.001)
                        throw new InvalidDataException($"Invalid seawall contact at {name}.");
                }
                var contact = BotPoint.At(player);
                if (Math.Abs(contact.X-landwardLimit)>.002) throw new InvalidDataException($"Missed the seawall at {name}.");
                walker.Walk(at);
                wallTicks += pushTicks;
                seawall = new { landwardLimit, clearanceAfterStepMetres = Round(clearance), pushTicks, contact,
                    wallReturnErrorMetres = Round(at.Distance(BotPoint.At(player))) };
            }
            walker.Walk(start,approach:true);
            return new {name,start,pose,height,yaw,stepped,forwardMetres=Round(forward),stepReturnError=Round(stepReturnError),
                seawall,returnError=Round(BotPoint.At(player).Distance(start)),ticks=walker.Ticks-ticks+(waterfront ? pushTicks : 0)};
        }
        var views = new[]{
            View("Horn array",Radio,new(7,-18),Math.Atan2(-10.62,25.39)),
            View("Radio lane",Radio,new(-7,-13.5),.22),
            View("Centre strip",Receiver,new(-.125,16.75),0),
            View("Trawler lookout",Radio,new(8.5,-20),Math.Atan2(45,-5),waterfront:true),
            View("Quay",Receiver,new(8.5,3),Math.Atan2(45,-28),waterfront:true),
            View("Rear receiver",Receiver,new(6.75,11.55),Math.Atan2(-.75,-4.05)) };
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,sight,views,walker.Replans,
            totalTicks=walker.Ticks+wallTicks,totalMetres=Round(walker.Metres+wallMetres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Radio bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Radio,new(1,-8.7),new(1,-3.5),new(6,-3.5),Receiver,new(-.125,16.75)];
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
