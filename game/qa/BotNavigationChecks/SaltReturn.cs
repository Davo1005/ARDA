using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class SaltReturn
{
    private static readonly BotPoint Peaks = new(14.661,-15.86), Record = new(13.108,18.192), Drawers = new(32.655,-9.758);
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
        var file = Path.Combine(web,"assets","maps","salt-archive.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        var world = new WorldCatalog(web).Get("salt-archive");
        var mesh = await BotNavigationMesh.Load(world);
        var views = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
            foreach (var crouch in new[]{false,true}) views.Add(Scenic(world,mesh,team,crouch));
        Console.WriteLine("Paper drawer and Dish reader: eight native one-metre walks and returns passed.");
        var trips = new List<object>();
        var protections = new List<object>();
        var doorReturns = new List<object>();
        foreach (var crouch in new[]{false,true})
            protections.Add(ProtectedSeats(world,mesh,crouch));
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,team,crouch));
            foreach (var crouch in new[]{false,true})
                for (int seat=0;seat<8;seat++)
                    doorReturns.Add(SeatDoors(world,mesh,map.RootElement,team,seat,crouch));
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = Hash(placeFile), tickRate = 60, views, protections, doorReturns, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Salt Archive: four native team/stance circuits and two released bot turn circuits passed.");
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
        foreach(var (name,x,z,dx,dz) in new[]{("Core gallery south apron",9.7,19.86,0d,.8),("Core gallery north apron",10.6,28.62,0d,.8)})
        {
            var entry=new BotPoint(x-dx,z-dz);
            var exit=new BotPoint(x+dx,z+dz);
            walker.Walk(entry,approach:true); walker.Walk(exit); walker.Walk(entry);
            walker.Walk(spawn,approach:true);
            doors.Add(new {id=name,entry,opposite=exit,returnError=Round(BotPoint.At(visitor).Distance(spawn))});
        }
        var shelterReturns=new List<object>();
        foreach(var (name,stop,index) in new[]{("Salt peaks",Peaks,0),("Missing record",Record,1),("Archive drawers",Drawers,6)})
        {
            var observation=walker.Inspect(name,stop,world.Frontline!.Cover[index]);
            walker.Walk(stop);
            walker.Walk(spawn,approach:true);
            shelterReturns.Add(new {observation,returnError=Round(BotPoint.At(visitor).Distance(spawn))});
        }
        return new {team,slot=slot+1,crouch,spawn,doors,shelterReturns,walker.Ticks,walker.Replans};
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, JsonElement places,
        string team, bool crouch)
    {
        var player = new Player("Archive walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Field radio",new(16.296,-8.067),cover[0]),
            walker.Inspect("Salt peaks",Peaks,cover[0]),
            walker.Inspect("Charge bank",new(17.15,9.246),cover[1]),
            walker.Inspect("Missing record",Record,cover[1]),
            walker.Inspect("Archive drawers",Drawers,cover[6]),
            walker.Inspect("First core",new(3.5,20.75),world.Blocks.Single(b=>b.X==3.5 && b.Z==22.9)),
            walker.Inspect("Second core",new(6.6,20.75),world.Blocks.Single(b=>b.X==6.6 && b.Z==22.9)),
            walker.Inspect("Third core",new(9.7,20.75),world.Blocks.Single(b=>b.X==9.7 && b.Z==22.9)),
            walker.Inspect("Gallery section drawing",new(6.6,24.75),world.Blocks.Single(b=>b.X==6.6 && b.Z==26.8)) };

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
        BothWays("Salt peaks to archive drawers and receiver",Peaks,new(18,-16),new(33,-16),Drawers,
            new(33.5,-8.5),new(33.5,10),new(33.5,18.2),Record);
        BothWays("Sample and imprint halls",map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        var exterior=map.GetProperty("exteriorRoutes").EnumerateArray().ToArray();
        BothWays("Eastern register lane",exterior[0].EnumerateArray().Select(Point).ToArray());
        BothWays("Western archive lane",exterior[1].EnumerateArray().Select(Point).ToArray());
        foreach (var fixture in places.EnumerateObject().Where(p => p.Value.TryGetProperty("city",out var city) && city.GetString()=="salt-archive"))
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
        foreach(var x in new[]{37d,34.4,39.6})
        {
            var deck=x==37;
            var profile=new[]{(-7.25,0d),(-4,0),(-2.625,.625),(-1.25,1.25),(1,1.25),(3.25,1.25),(4.625,.625),(6,0),(9.25,0)};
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
                sight.Add(new { name, reverse, start, end, metres = Round(length), torsoY = Round(player.TorsoY),
                    hitMetres = hit.HasValue ? Round(hit.Value.Distance) : (double?)null });
            }
        }
        Sight("Across the raised crossing",new(34.4,1),new(39.6,1),new ArenaBlock(37,1,2.75,4.5,1.25));
        Sight("Sample hall door",new(18,-5),new(-6,-5),null);
        Sight("Imprint hall door",new(-6,5),new(18,5),null);
        Sight("Interior door",new(-6,-5),new(-6,5),null);
        Sight("Core gallery front aisle",new(2.03,20.75),new(10.6,20.75),null);
        Sight("Core gallery rear aisle",new(2.03,24.75),new(10.6,24.75),null);
        var closedShoulders = new List<object>();
        for(int i=0;i<cover.Length;i++)
        {
            var block=cover[i];
            var side=block.W>=block.D;
            foreach(var offset in new[]{0,-1,1})
            {
                var x=block.X+(side?offset*(block.W/2+.65):0);
                var z=block.Z+(side?0:offset*(block.D/2+.65));
                // At these three faces a neighbouring register narrows the central
                // approach. Test the accessible part of that same face from both sides.
                if (offset==0 && i==4) z=-1;
                if (offset==0 && i==7) z=3.3;
                if (offset==0 && i==8) x=18.6;
                var dx=side?0:block.W/2+.57;
                var dz=side?block.D/2+.57:0;
                var a=new BotPoint(x-dx,z-dz);
                var b=new BotPoint(x+dx,z+dz);
                var accessibleA=world.CanOccupy(a.X,a.Z);
                var accessibleB=world.CanOccupy(b.X,b.Z);
                var linkedShoulder=(i,offset) is (2,1) or (3,-1) or (4,-1) or (4,1) or (5,1) or (6,-1) or (7,-1);
                if (linkedShoulder)
                {
                    if (accessibleA && accessibleB) throw new InvalidDataException($"Register {i+1} lost its adjoining shelter.");
                    closedShoulders.Add(new {register=i+1,offset,a,b,accessibleA,accessibleB});
                    continue;
                }
                Sight($"Register {i+1}, edge {offset}",a,b,offset==0?block:null);
                if (offset!=0) { walker.Walk(a); walker.Walk(b); }

            }
        }

        BothWays("Around the joined register walls, south end",new(19.35,-4.25),new(21.55,-4.25),new(23.1,-4.25));
        BothWays("Around the joined register walls, north end",new(19.35,5.2),new(21.55,5.2),new(23.1,5.2));
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,sight,closedShoulders,walker.Replans,
            totalTicks=walker.Ticks,totalMetres=Round(walker.Metres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object Scenic(WorldDefinition world, BotNavigationMesh mesh, string team, bool crouch)
    {
        var player = new Player("Archive observer",team);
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
            View("Paper drawer",Peaks,new(30.4,-11.41),0),
            View("Dish reader",Record,new(35.5,12.5),-1.9391690133095505),
            View("Halite specimen case",Peaks,new(16.3,-6.5),-2.01815),
            View("Broken receiver",Record,new(33.5,16.2),Math.Atan2(8.42-33.5,2.58-16.2)) };
        var targetSight=new List<object>();
        void Artwork(string name,BotPoint pose,BotPoint target,double targetY,double detailEye,ArenaBlock? housing=null)
        {
            walker.Walk(pose,approach:true);
            var at=BotPoint.At(player);
            var distance=at.Distance(target);
            var dx=(target.X-at.X)/distance;
            var dz=(target.Z-at.Z)/distance;
            // The decorative drawer is recessed in its own solid. Stop at the
            // cabinet face to test every intervening collider up to the metalwork.
            var limit=housing==null ? distance : (Arena.PulseBlockEntry(at.X,at.Z,dx,dz,distance,housing)
                ?? throw new InvalidDataException("The ray misses the drawer housing."))-.001;
            foreach(var eye in new[]{player.Y+1.33-player.StanceLowering,detailEye})
            {
                var slope=(targetY-eye)/distance;
                var pulse=world.TracePulse(at.X,eye,at.Z,dx,dz,slope,limit);
                // The server projects legacy wall footprints to any height for pulses.
                // A camera ray clears a solid when its lowest point over the footprint clears the roof.
                var overhead = world.Blocks.Select(block=>(block,enter:Arena.PulseBlockEntry(at.X,at.Z,dx,dz,limit,block)))
                    .Where(v=>v.enter.HasValue).Select(v=>{
                        var reverseEntry=Arena.PulseBlockEntry(at.X+dx*limit,at.Z+dz*limit,-dx,-dz,limit,v.block);
                        var exit=reverseEntry.HasValue ? limit-reverseEntry.Value : limit;
                        return (double?)(eye+slope*(slope>=0?v.enter!.Value:exit)-v.block.H);
                    }).Min();
                if (overhead<=0 || (housing!=null && pulse!=null))
                    throw new InvalidDataException($"An intervening solid hides {name} from eye {eye:F2}.");
                targetSight.Add(new {name,at,target,targetY,eye,metres=Round(distance),testedMetres=Round(limit),
                    minimumRoofClearance=overhead.HasValue?Round(overhead.Value):(double?)null,
                    gameplayPulseContact=pulse.HasValue?Round(pulse.Value.Distance):(double?)null});
            }
        }
        Artwork("Folded paper",new(30.4,-11.41),new(30.389,-6.500),.95,.95,world.Frontline!.Cover[6]);
        Artwork("Receiver tally",new(35.5,12.5),new(10.492,2.58),6.19,7.19);
        Artwork("Missing return",new(35.5,12.5),new(10.50,3.025),6.19,7.19);
        return new {team,crouch,views,targetSight};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Archive bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Peaks,new(18,-5),new(12,-5),new(-6,-5),new(-6,5),new(12,5),new(18,5),
            new(18,16),new(-19,16),new(-19,-16),new(18,-16),Drawers,new(30.4,-11.41),
            new(34.4,-7.25),new(34.4,9.25),new(37,1),new(39.6,9.25),new(39.6,-7.25),
            new(35.5,12.5),Record,new(9.7,20.75),new(3.5,20.75),new(2.03,24.75),new(6.6,24.75),new(10.6,29.2)];
        BotPoint? previousGoal=null;
        foreach(var goal in path.Concat(path.Reverse().Skip(1)))
        {
            var route=new BotRoute();
            var origin=BotPoint.At(body);
            int plans=0;
            var peakHeight=body.Y;
            var flatReturn=previousGoal is {} last && last.X==goal.X && (goal.X is 34.4 or 39.6) && Math.Abs(last.Z-goal.Z)==16.5;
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
