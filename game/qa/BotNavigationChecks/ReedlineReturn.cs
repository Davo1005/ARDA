using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class ReedlineReturn
{
    private static readonly BotPoint Crew = new(-19.737,-11.706), Machine = new(-4.845,23.038), Freight = new(-9.479,19.854);
    private static readonly BotPoint Bed = new(-20,-2.4), Shed = new(-26,15);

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
        var file = Path.Combine(web,"assets","maps","reedline-conservatory.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        var world = new WorldCatalog(web).Get("reedline-conservatory");
        var mesh = await BotNavigationMesh.Load(world);
        var views = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
            foreach (var crouch in new[]{false,true}) views.Add(Scenic(world,mesh,team,crouch));
        Console.WriteLine("Nursery lamp and Broken feed: eight native one-metre walks and returns passed.");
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
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,team,crouch));
            foreach (var crouch in new[]{false,true})
                for (int seat=0;seat<8;seat++)
                    doorReturns.Add(SeatDoors(world,mesh,map.RootElement,team,seat,crouch));
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = Hash(placeFile), tickRate = 60, views, protections, contacts, doorReturns, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Reedline Conservatory: four native team/stance circuits and two released bot turn circuits passed.");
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
        foreach(var (name,stop,index) in new[]{("Reed cuttings",Crew,0),("Nursery feed",Machine,1),("Seed freight",Freight,2)})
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
        var player = new Player("Nursery walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Charge bank",new(-6.875,22.98),cover[1]),
            walker.Inspect("Reed cuttings",Crew,cover[0]),
            walker.Inspect("Nursery feed",Machine,cover[1]),
            walker.Inspect("Seed freight",Freight,cover[2]),
            walker.Inspect("Portable nursery",new(-18.204,-4.067),cover[0]),
            walker.Inspect("Mounting house trial bed",new(-27.75,9.65),world.Blocks.Single(b=>b.X==-27.9)),
            walker.Inspect("Rush weaving bench",new(-14.95,27.4),world.Blocks.Single(b=>b.X==-14.95)),
            walker.Inspect("Hide field shelf",new(8.25,38.4),world.Blocks.Single(b=>b.X==9.94)) };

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
        BothWays("Interior relay lane through the seed library and mist gallery",map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        BothWays("Exterior relay lane around the west wall",map.GetProperty("exteriorRoutes")[0].EnumerateArray().Select(Point).ToArray());
        BothWays("Signed Weaver walk",new(7.8,32.8),new(7.8,39.1),new(4.79,38.92),new(2,38.92),
            new(2,28.72),new(-12.18,28.72),new(-14.95,27.68),new(-16.22,28.7));
        BothWays("West glasshouses past the deck at ground level",new(-26,15),new(-30.875,15),
            new(-34.5,15),new(-38.125,15),new(-42.875,15));
        foreach (var fixture in places.EnumerateObject().Where(p => p.Value.TryGetProperty("city",out var city) && city.GetString()=="reedline-conservatory"))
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
        foreach(var z in new[]{18d,15,20.25})
        {
            var deck=z==18;
            var profile=new[]{(-42.875,0d),(-39.625,0),(-38.125,.575),(-36.625,1.15),
                (-34.5,1.15),(-32.375,1.15),(-30.875,.575),(-29.375,0),(-26.125,0)};
            Crossing(deck?"Raised crossing":$"Ground return z={z}",profile.Select(p=>(new BotPoint(p.Item1,z),deck?p.Item2:0)).ToArray());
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
        Sight("Across the portable crossing",new(-34.5,15),new(-34.5,20.25),crouch?new ArenaBlock(-34.5,18,4.25,2.25,1.15):null);
        Sight("Southern bypass past both ramps",new(-42.875,15),Shed,null);
        Sight("Northern bypass past both ramps",new(-42.875,20.25),new(-26.125,20.25),null);
        Sight("Through seed library door",new(-16,-9),new(3,-9),null);
        Sight("Through mist gallery door",new(3,-9),new(3,6),null);
        Sight("Through garden door",new(2,6),new(2,21),null);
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
                // The east end of the freight crate sits beside the north wall.
                // Start in its walkable shoulder, still south of the crate face.
                var a=new BotPoint(x-dx,i==2 && offset==1 ? 15.72 : z-dz);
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
        var player = new Player("Nursery observer",team);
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
            View("Nursery lamp",Crew,Bed,Math.PI),
            View("Broken feed",Machine,Shed,-Math.PI/2) };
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
            // Survey the floor and both ramp profiles up to the shed or world boundary.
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
        var bed=world.Frontline!.Cover[0];
        foreach(var u in new[]{.039,.208,.377})
            Ray(u==.208?"Lit centre hood":"Dark outer hood",Bed,bed.X+u*bed.W,.738*bed.H,bed.Z+.422*bed.D,normalEye,bed);
        Ray("Hand crank",Bed,bed.X-.281*bed.W,.757*bed.H,bed.Z+.434*bed.D,normalEye,bed);
        var bank=world.Frontline.Cover[1];
        Ray("Nursery feed on five-cell bank",Machine,bank.X-.012*bank.W,.979*bank.H,bank.Z+.44*bank.D,normalEye,bank);
        var crate=world.Frontline.Cover[2];
        Ray("Seed freight face",Freight,crate.X,.55*crate.H,crate.Z+.4*crate.D,normalEye,crate);
        foreach(var eye in new[]{normalEye,2.98})
        {
            // The west shed uses original artwork at (-62,0,15), rotated
            // ninety degrees. Local nursery x runs south and local z runs east.
            void ShedRay(string feature,double u,double height,double depth) =>
                Ray(feature,Shed,-62+.63*depth,.63*height,15-.63*u,eye);
            ShedRay("Central glasshouse fan",0,9,-1);
            ShedRay("Left glasshouse fan",-13,7,-4);
            ShedRay("Right glasshouse fan",12,8,-5);
            ShedRay("Central fan hub",0,4.7,-.69);
            ShedRay("Lower broken feed terminal",-1.58,7.18,.86);
            ShedRay("Upper broken feed terminal",1.58,8.52,.86);
            ShedRay("Shed amber pulse",0,2.04,-.32);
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
                return new {crouch,route=outer?"exterior relay lane":"interior relay lane",firstSight,cyanHit,amberHit,cyan=a,amber=b};
            Move(cyan,ref cyanStep,1); Move(amber,ref amberStep,-1);
        }
        throw new InvalidDataException("No moving contact on the opposing walk.");
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Nursery bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Crew,Bed,new(-16,-9),new(-10,-9),new(3,-9),new(3,0),new(3,6),new(2,15),Machine,Freight,
            new(-16,21),new(-16,-9),Shed,new(-26.125,15),new(-42.875,15),new(-34.5,18),
            new(-42.875,20.25),new(-26.125,20.25),new(-26.25,12.9),new(-27.75,9.65),new(-23.9,8),
            new(-16.7,25.6),new(-14.95,27.4),new(-11.3,28.72),new(4.79,38.92),new(7.8,39.6),new(7.8,35)];
        BotPoint? previousGoal=null;
        foreach(var goal in path.Concat(path.Reverse().Skip(1)))
        {
            var route=new BotRoute();
            var origin=BotPoint.At(body);
            int plans=0;
            var peakHeight=body.Y;
            var flatReturn=previousGoal is {} last && last.Z==goal.Z && (goal.Z is 15 or 20.25) && Math.Abs(last.X-goal.X)==16.75;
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
