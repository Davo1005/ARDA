using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class SaffronReturn
{
    private static readonly BotPoint Crew = new(.279,-20.197), Machine = new(17.226,5.33), Winch = new(10.72,-11.93);
    private static readonly BotPoint Chest = new(0,-10.15), Wheel = new(15,-2);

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
        var file = Path.Combine(web,"assets","maps","saffron-tideworks.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        var world = new WorldCatalog(web).Get("saffron-tideworks");
        var mesh = await BotNavigationMesh.Load(world);
        var views = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
            foreach (var crouch in new[]{false,true}) views.Add(Scenic(world,mesh,team,crouch));
        Console.WriteLine("Open latch and Missing vane: eight native one-metre walks and returns passed.");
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
        Console.WriteLine("Saffron Tideworks: four native team/stance circuits and two released bot turn circuits passed.");
    }

    private static object ProtectedSeats(WorldDefinition world,BotNavigationMesh mesh,bool crouch)
    {
        var matrices = new List<object>();
        var screenedByWinch=new List<object>();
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
                var cyanSlot=team=="cyan"?i:j;
                var amberSlot=team=="amber"?i:j;
                if(cyanSlot==6 && amberSlot is 2 or 4)
                {
                    var metres=BotPoint.At(shooter).Distance(BotPoint.At(target));
                    var (dx,dz)=Math.SinCos(yaw);
                    var face=Arena.PulseBlockEntry(shooter.X,shooter.Z,dx,dz,metres,world.Frontline!.Cover[4]);
                    var hit=world.TracePulse(shooter.X,shooter.TorsoY,shooter.Z,dx,dz,0,metres);
                    if(face is null || hit is null || hit.Value.Distance>face.Value+.002)
                        throw new InvalidDataException($"Unscreened winch ray C7/A{amberSlot+1} from {team}.");
                    var front=Math.Abs(face.Value-hit.Value.Distance)<.002;
                    // From the amber side, the crouched A5 shot reaches the
                    // sloping approach before reaching the intersected cabinet.
                    if(!front)
                    {
                        var x=shooter.X+dx*hit.Value.Distance;
                        var z=shooter.Z+dz*hit.Value.Distance;
                        if(team!="amber" || amberSlot!=4 || !crouch || Math.Abs(world.GroundHeight(x,z)-shooter.TorsoY)>.002)
                            throw new InvalidDataException($"Unexpected prior hit C7/A{amberSlot+1} at ({x:F3},{z:F3}), torso {shooter.TorsoY:F3}, ground {world.GroundHeight(x,z):F3}.");
                    }
                    screenedByWinch.Add(new {team,cyanSeat=cyanSlot+1,amberSeat=amberSlot+1,firstSurface=front?"winch":"ramp",
                        hitMetres=Round(hit.Value.Distance),winchMetres=Round(face.Value)});
                }
            }
            if (lines.Sum()!=0 || pulses.Sum()!=0) throw new InvalidDataException($"An opposing {team} seat can see or hit its target.");
            matrices.Add(new {team,opposingSeatsPerStart=8,lines,pulses});
        }
        return new {crouch,matrices,screenedByWinch};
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
        foreach(var (name,stop,index) in new[]{("Clinic case",Crew,0),("Hoist hold",Machine,1),("Clinic winch",Winch,4)})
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
        var player = new Player("Clinic walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Clinic outpost",new(-3.097,-12.577),cover[0]),
            walker.Inspect("Clinic case",Crew,cover[0]),
            walker.Inspect("Hoist hold",Machine,cover[1]),
            walker.Inspect("Clinic winch",Winch,cover[4]),
            walker.Inspect("Hoist",new(19.796,14.933),cover[1]),
            walker.Inspect("Grading screens and trays",new(-15.84,-6.5),world.Blocks.Single(b=>b.X==-15.84)),
            walker.Inspect("Tide gauge",new(-4,4),world.Blocks.Single(b=>b.X==-1 && b.Z==5.5)) };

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
        BothWays("Gauge hall and tidal apron",map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        BothWays("Quay bypass",map.GetProperty("exteriorRoutes")[0].EnumerateArray().Select(Point).ToArray());
        BothWays("Signed Salt walk from the pans to the hall gauge",
            new(-43,-12),new(-40,-12),new(-30.5,-12),new(-18.1,-12),new(-18.1,-8.64),new(-17.38,-3.75),
            new(-14.76,-3.75),new(-13.26,-5.09),new(-12.05,-5.09),new(-10.73,-5.09),new(-10.9,-7.5),
            new(-10.9,-10),new(-4,-10),new(-4,-6),new(-4,4),new(9,4),new(22,4));
        foreach (var fixture in places.EnumerateObject().Where(p => p.Value.TryGetProperty("city",out var city) && city.GetString()=="saffron-tideworks"))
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
        foreach(var x in new[]{16.625,14.125,19.125})
        {
            var deck=x==16.625;
            var profile=new[]{(-22.75,0d),(-19.5,0),(-18,.7),(-16.5,1.4),(-14.75,1.4),
                (-13,1.4),(-11.5,.7),(-10,0),(-6.75,0)};
            Crossing(deck?"Clinic crossing":$"Quay bypass x={x}",profile.Select(p=>(new BotPoint(x,p.Item1),deck?p.Item2:0)).ToArray());
        }
        Crossing("Salt pan footbridge",new[]{(-43d,0d),(-41,0),(-38,1),(-35,2),(-30.5,2),
            (-26,2),(-23,1),(-20,0),(-18,0)}.Select(p=>(new BotPoint(p.Item1,-12),p.Item2)).ToArray());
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
        Sight("Clinic deck face",new(14.125,-14.75),new(19.125,-14.75),new ArenaBlock(16.625,-14.75,3,3.5,1.4));
        Sight("Quay west bypass beside clinic winch",new(14.125,-22.75),new(14.125,-6.75),null);
        Sight("Quay east bypass",new(19.125,-22.75),new(19.125,-6.75),null);
        Sight("Gauge hall entry and quay door",new(-4,-20),new(-4,4),null);
        Sight("Apron to gauge hall",new(-4,4),new(22,4),null);
        Sight("Through landing door into grading shed",new(-18.1,-10.02),new(-18.1,-6.5),null);
        Sight("Through grading shed HALL door",new(-15.84,-5.09),new(-10.82,-5.09),null);
        for(int i=0;i<cover.Length;i++)
        {
            var block=cover[i];
            // The tide gauge stands flush against the sloping deck. A horizontal
            // shot from the ramp side starts above the cabinet. Walk along the
            // quay to test its two ends, with clear lanes on the ramp and outside.
            if (i == 5)
            {
                const double south = -18, north = -15.6;
                const double centreX = 18.4;
                Sight("Tide gauge", new(centreX, south), new(centreX, north), block);
                foreach (var x in new[] { 17.2, 19.2 })
                {
                    var a = new BotPoint(x, south);
                    var b = new BotPoint(x, north);
                    Sight(x < block.X ? "Ramp past gauge" : "Quay past gauge", a, b, null);
                    walker.Walk(a);
                    walker.Walk(b);
                }
                continue;
            }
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
        var player = new Player("Clinic observer",team);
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
            View("Open latch",Crew,Chest,Math.PI),
            View("Missing vane",Machine,Wheel,0) };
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
            // Check the foreground floor, including sloping surfaces, up to the world boundary.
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
        var chest=world.Frontline!.Cover[0];
        var hoist=world.Frontline.Cover[1];
        var winch=world.Frontline.Cover[4];
        foreach(var eye in new[]{normalEye,.95})
        {
            foreach(var (side,pose) in new[]{(1,Chest),(-1,new BotPoint(0,-23.1))})
            {
                Ray("Red lever on open catch",pose,chest.X+.337*chest.W,.857*chest.H,chest.Z+side*.424*chest.D,eye,chest);
                Ray("Lift plate white stripe",pose,chest.X+.243*chest.W,.742*chest.H,chest.Z+side*.394*chest.D,eye,chest);
            }
        }
        foreach(var (side,pose) in new[]{(-1,Machine),(1,new BotPoint(18,15.85))})
            Ray("Hoist centre tackle",pose,hoist.X,.775*hoist.H,hoist.Z+side*.394*hoist.D,normalEye,hoist);
        foreach(var (side,pose) in new[]{(1,Winch),(-1,new BotPoint(12.875,-20.2))})
            Ray("Winch bands above vent",pose,winch.X+.29*winch.W,.398*winch.H,winch.Z+side*.469*winch.D,normalEye,winch);
        foreach(var eye in new[]{normalEye,8.58})
        {
            void WheelRay(string name,double u,double y,double depth) =>
                Ray(name,Wheel,15-1.33*u,y*1.33,56-1.33*depth,eye);
            WheelRay("Bare saddle",0,14.52,.26);
            WheelRay("Saddle stripe",.19,14.52,.26);
            foreach(var side in new[]{-1,1})
            {
                var angle=Math.PI/2+side*Math.PI/10;
                WheelRay("Adjacent vane edge",9.262*Math.Cos(angle),6.55+9.262*Math.Sin(angle),.35);
            }
            WheelRay("Wheel axle",0,6.55,1.27);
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
                return new {crouch,route=outer?"quay bypass":"gauge hall",firstSight,cyanHit,amberHit,cyan=a,amber=b};
            Move(cyan,ref cyanStep,1); Move(amber,ref amberStep,-1);
        }
        throw new InvalidDataException("No moving contact on the opposing walk.");
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Clinic bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Crew,Chest,new(-4,-6),new(-4,4),new(9,4),Machine,Wheel,Winch,
            new(14.125,-22.75),new(14.125,-6.75),new(16.625,-14.75),new(19.125,-6.75),new(19.125,-22.75),
            new(-43,-12),new(-30.5,-12),new(-18.1,-12),new(-18.1,-8.64),new(-15.84,-6.5),
            new(-12.05,-5.09),new(-10.9,-10),new(-4,4)];
        BotPoint? previousGoal=null;
        foreach(var goal in path.Concat(path.Reverse().Skip(1)))
        {
            var route=new BotRoute();
            var origin=BotPoint.At(body);
            int plans=0;
            var peakHeight=body.Y;
            var flatReturn=previousGoal is {} last && last.X==goal.X && (goal.X is 14.125 or 19.125) && Math.Abs(last.Z-goal.Z)==16;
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
