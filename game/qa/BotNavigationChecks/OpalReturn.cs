using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class OpalReturn
{
    private const int Rate = 60;
    private const double Step = 1d / Rate;
    private const double Arrival = .001;
    private readonly record struct Edge(int Tick, double X, bool Visible);

    internal static async Task Write(string publication, string output)
    {
        string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
        var root = Path.GetFullPath(publication);
        var server = Hash(Path.Combine(root, "PrismYard.Server.dll"));
        if (server != Hash(typeof(Player).Assembly.Location))
            throw new InvalidDataException("Run this check with the server DLL from the selected publication.");
        var web = Path.Combine(root, "wwwroot");
        var world = new WorldCatalog(web).Get("opal-viaduct");
        var mesh = await BotNavigationMesh.Load(world);
        var views = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        foreach (var crouch in new[] { false, true })
            views.Add(Scenic(world, mesh, team, crouch));
        Console.WriteLine("Footpath chart and Stranded car passed eight native approaches, heading steps and returns.");
        var lanes = new List<object>();
        var crossings = new List<object>();
        var vanApproaches = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        foreach (var crouch in new[] { false, true })
        {
            if (!crouch) vanApproaches.Add(SurveyVan(world, team));
            foreach (var lane in new[] { 0d, 10d })
                lanes.Add(GroundReturn(world, mesh, team, crouch, lane));
            foreach (var observerCrouches in new[] { false, true })
                crossings.Add(CrossCabinet(world, mesh, team, crouch, observerCrouches));
        }
        using var map = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(web,"assets","maps","opal-viaduct.json")));
        var placeFile = Path.Combine(ArchiveRoot(publication),"game","work","full-game","checks","CityDistrictRoutes","place-routes.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        var protections = new List<object>();
        var doorReturns = new List<object>();
        var trips = new List<object>();
        var bots = new List<object>();
        foreach (var crouch in new[]{false,true}) protections.Add(ProtectedSeats(world,mesh,crouch));
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true})
            {
                trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,team,crouch));
                for (int slot=0;slot<8;slot++) doorReturns.Add(SeatDoors(world,mesh,map.RootElement,team,slot,crouch));
            }
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new
        {
            world = world.Key, revision = world.MapRevision, serverSha256 = server,
            layoutSha256 = Hash(Path.Combine(web, "assets", "frontlines.json")), tickRate = Rate,
            method = "Real seat-one spawns and grounded inputs. The centre and east walks retain their original timing gates at z = ±20. At each sample, aim both ways and compare bot torso visibility with an authoritative pulse. Each one-second hold switches stance for its middle 20 ticks. Coordinates are in metres. Approach times include easing into each stop.",
            lanes, crossings, vanApproaches, views, protections, doorReturns, trips, bots, archiveSha256=Hash(placeFile)
        };
        var file = Path.GetFullPath(output);
        Directory.CreateDirectory(Path.GetDirectoryName(file)!);
        File.WriteAllText(file, JsonSerializer.Serialize(report, new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true }) + "\n");
        Console.WriteLine($"Opal Viaduct: {lanes.Count} signed returns, {crossings.Count*2} cabinet legs, {trips.Count} native circuits, {doorReturns.Count} seat/stance returns and {bots.Count} bot circuits passed.");
    }

    private static readonly BotPoint Crew = new(-9.916, -16.105), Machine = new(-1.701, 8.702), Panels = new(-.81, -20.955);
    private static readonly BotPoint Chart = new(4.602,-20.26), Span = new(14.45,22);

    private static object Scenic(WorldDefinition world, BotNavigationMesh mesh, string team, bool crouch)
    {
        var player = new Player("Survey visitor",team);
        player.Respawn(world);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var stops = new List<object>();
        var cameraSight = new List<object>();
        foreach (var (name, guide, target, yaw) in new[]{
            ("Footpath chart",Crew,Chart,0d), ("Stranded car",Machine,Span,Math.PI+.095) })
        {
            walker.Walk(guide,approach:true);
            walker.Walk(target,approach:true);
            var at=BotPoint.At(player);
            var height=player.Y;
            void Ray(string feature, double x, double y, double z, double eye)
            {
                var metres=at.Distance(new(x,z));
                var dx=(x-at.X)/metres;
                var dz=(z-at.Z)/metres;
                var slope=(y-eye)/metres;
                var hit=world.TracePulse(at.X,eye,at.Z,dx,dz,slope,metres);
                // Pulses project old walls above their physical tops. Camera rays
                // use the complete finite height of each wall and sloping deck.
                double? clearance=null;
                void Surface(double cx,double cz,double width,double depth,Func<double,double> heightAt)
                {
                    double enter=0,exit=metres;
                    if (!Arena.ClipToAxis(at.X,dx,cx-width/2,cx+width/2,ref enter,ref exit) ||
                        !Arena.ClipToAxis(at.Z,dz,cz-depth/2,cz+depth/2,ref enter,ref exit)) return;
                    double Above(double t) => eye+slope*t-heightAt(t);
                    clearance=Math.Min(clearance??double.PositiveInfinity,Math.Min(Above(enter),Above(exit)));
                }
                foreach(var block in world.Blocks) Surface(block.X,block.Z,block.W,block.D,_=>block.H);
                foreach(var ramp in world.WalkSurfaces)
                    Surface(ramp.X,ramp.Z,ramp.Width,ramp.Depth,t=>ramp.HeightAt(at.X+dx*t,at.Z+dz*t));
                if (clearance<=0) throw new InvalidDataException($"An intervening solid hides {feature} at {eye:F2} m.");
                cameraSight.Add(new {name,feature,at,eye,x,y,z,metres=Round(metres),minimumClearance=clearance,
                    gameplayPulseContact=hit.HasValue?Round(hit.Value.Distance):(double?)null});
            }
            var normalEye=player.Y+1.33-player.StanceLowering;
            if (target==Chart)
            {
                Ray("First survey pin",3.487,1.410,-14.310,normalEye);
                Ray("Footpath arrow",5.736,1.310,-14.308,normalEye);
            }
            else
            {
                foreach(var eye in new[]{normalEye,11.5})
                {
                    // South arcade local coordinates: (14,0,-57), scale 1.18.
                    Ray("Lower footpath, centre lamp",14-1.18*7,1.18*6.13,-57-1.18*.18,eye);
                    Ray("Lower footpath, last lamp",14+1.18*11,1.18*6.13,-57-1.18*.18,eye);
                    Ray("Centre carriage window",14+1.18*(-21.21+2*2.68),1.18*15.3,-57-1.18*1.63,eye);
                    Ray("Hanging cable loop",14+1.18*15.6,1.18*4.04,-57+1.18*.145,eye);
                    Ray("Survey arrow at rail gap",14+1.18*13.99,1.18*11.73,-57+1.18*.063,eye);
                }
            }
            walker.Walk(new(at.X+Math.Sin(yaw),at.Z+Math.Cos(yaw)));
            var forward=at.Distance(BotPoint.At(player));
            if (Math.Abs(forward-1)>.003 || Math.Abs(player.Y)>.002 || Math.Abs(height)>.002 ||
                Math.Abs(Math.IEEERemainder(player.Yaw-yaw,2*Math.PI))>.003)
                throw new InvalidDataException($"The {name} camera step is obstructed.");
            walker.Walk(at);
            walker.Walk(guide,approach:true);
            stops.Add(new {name,guide,target,yaw,at,height,forward,returnError=BotPoint.At(player).Distance(guide)});
        }
        return new {team,crouch,stops,cameraSight};
    }

    private static (Player Mover, Player Observer) Spawn(WorldDefinition world, string team)
    {
        var mover = new Player("Walker", team);
        var observer = new Player("Lookout", team == "cyan" ? "amber" : "cyan");
        mover.Respawn(world);
        observer.Respawn(world);
        return (mover, observer);
    }

    // Ease into each mark so natural braking finishes inside the one-millimetre tolerance.
    private static int Walk(WorldDefinition world, Player body, double x, double z, bool crouch, Action? sample = null, double tolerance = Arrival)
    {
        for (var tick = 0; tick < 2400; tick++)
        {
            var dx = x - body.X;
            var dz = z - body.Z;
            var distance = Math.Sqrt(dx * dx + dz * dz);
            if (distance <= tolerance) return tick;
            var yaw = Math.Atan2(dx, dz);
            body.SetMovementInput(Math.Min(1, distance * 2), 0, yaw, crouch, false);
            body.Move(Step, world);
            CheckFloor(world, body);
            sample?.Invoke();
        }
        throw new InvalidDataException($"{body.Team} could not reach ({x}, {z}).");
    }

    private static void CheckFloor(WorldDefinition world, Player body)
    {
        if (!body.Grounded || Math.Abs(body.Y) > Arrival || !world.CanOccupy(body.X, body.Z))
            throw new InvalidDataException($"{body.Team} left the ground at ({body.X}, {body.Z}).");
    }

    private static bool CanSee(WorldDefinition world, BotNavigationMesh mesh, Player from, Player to)
    {
        from.SetMovementInput(0, 0, Math.Atan2(to.X - from.X, to.Z - from.Z), from.Crouching, false);
        var sight = mesh.Visible(BotPoint.At(from), BotPoint.At(to), from.TorsoY, to.TorsoY);
        if (world.PulseReaches(from, to) != sight)
            throw new InvalidDataException($"Bot sight and aimed pulse disagree at ({from.X}, {from.Z}) to ({to.X}, {to.Z}).");
        return sight;
    }

    private static bool Mutual(WorldDefinition world, BotNavigationMesh mesh, Player mover, Player observer)
    {
        var outward = CanSee(world, mesh, mover, observer);
        if (CanSee(world, mesh, observer, mover) != outward)
            throw new InvalidDataException("The reciprocal sight checks disagree.");
        return outward;
    }

    private static void Rest(WorldDefinition world, Player body, bool crouch)
    {
        body.SetMovementInput(0, 0, body.Yaw, crouch, false);
        body.Move(Step, world);
        CheckFloor(world, body);
    }

    private static void Hold(WorldDefinition world, Player body, bool crouch, Action sample)
    {
        var start = BotPoint.At(body);
        for (var tick = 0; tick < Rate; tick++)
        {
            var stance = tick is >= 20 and < 40 ? !crouch : crouch;
            Rest(world, body, stance);
            if (BotPoint.At(body).Distance(start) > Arrival || body.Crouching != stance)
                throw new InvalidDataException("The stopped player drifted or changed stance.");
            sample();
        }
    }

    private static bool ShelteredStart(WorldDefinition world) => world.Spawn("cyan", 0) switch
    {
        (0, -20, 0) => false,
        (-5, -19.25, 0) => true,
        _ => throw new InvalidDataException("Unexpected southern bridge start.")
    };

    private static int JoinLane(WorldDefinition world, Player body, bool crouch)
    {
        if (body.Team != "cyan" || !ShelteredStart(world)) return 0;
        return Walk(world, body, 0, -20, crouch, tolerance: .00001);
    }

    private static object GroundReturn(WorldDefinition world, BotNavigationMesh mesh, string team, bool crouch, double lane)
    {
        var (mover, lookout) = Spawn(world, team);
        // Preserve the original 40 m timing gate and time the new approach separately.
        var startPoint = BotPoint.At(mover);
        var approachTicks = JoinLane(world, mover, crouch);
        JoinLane(world, lookout, crouch);
        var start = team == "cyan" ? -20d : 20d;
        var finish = -start;
        Walk(world, lookout, lane, finish, crouch);
        var visible = 0;
        void SeeAcrossLane()
        {
            Rest(world, lookout, crouch);
            if (!Mutual(world, mesh, mover, lookout))
                throw new InvalidDataException($"The clear passage at x={lane} is screened.");
            visible++;
        }
        int Leg(double end)
        {
            var ticks = Walk(world, mover, lane, mover.Z, crouch);
            ticks += Walk(world, mover, lane, -6, crouch, SeeAcrossLane);
            Hold(world, mover, crouch, SeeAcrossLane);
            ticks += Walk(world, mover, lane, end, crouch, SeeAcrossLane);
            return ticks + Walk(world, mover, 0, end, crouch) + Rate;
        }
        var outwardTicks = Leg(finish);
        var returnTicks = Leg(start);
        // Porter reference times include braking and the one-second hold on each leg.
        var expected = (lane, crouch) switch { (0, false) => 540, (0, true) => 964, (_, false) => 820, _ => 1468 };
        if (outwardTicks != expected || returnTicks != expected)
            throw new InvalidDataException($"Ground arrival changed on {team}, x={lane}: {outwardTicks}/{returnTicks}, expected {expected}.");
        var homeTicks = Walk(world, mover, startPoint.X, startPoint.Z, crouch);
        return new { team, laneX = lane, crouch, approachTicks, outwardTicks, returnTicks, homeTicks,
            returnError = Round(BotPoint.At(mover).Distance(startPoint)), reciprocalVisibleSamples = visible };
    }

    private static object SurveyVan(WorldDefinition world, string team)
    {
        var (visitor, _) = Spawn(world, team);
        // The northern approach uses the east pier return before joining the signed van viewpoint.
        if (team == "amber")
        {
            Walk(world, visitor, 10, 20, false);
            Walk(world, visitor, 10, -20, false);
        }
        const double x = -8.861, z = -17.25, yaw = -.261799;
        Walk(world, visitor, x, -20, false);
        Walk(world, visitor, x, z, false);
        var (dx, dz) = Math.SinCos(yaw);
        var van = world.Frontline!.Cover[0];
        var expected = Arena.PulseBlockEntry(visitor.X, visitor.Z, dx, dz, 8, van);
        var hit = world.TracePulse(visitor.X, visitor.TorsoY, visitor.Z, dx, dz, 0, 8);
        if (expected is null || hit is null || Math.Abs(hit.Value.Distance - expected.Value) > Arrival)
            throw new InvalidDataException("The signed survey van viewpoint no longer faces its nearest solid.");
        var start = BotPoint.At(visitor);
        Walk(world, visitor, x + dx, z + dz, false);
        var forwardMetres = BotPoint.At(visitor).Distance(start);
        if (Math.Abs(forwardMetres - 1) > .003) throw new InvalidDataException("The van approach is obstructed.");
        return new { team, x, z, firstHitMetres = Math.Round(hit.Value.Distance, 3), forwardMetres = Math.Round(forwardMetres, 3) };
    }

    private static object CrossCabinet(WorldDefinition world, BotNavigationMesh mesh, string team, bool moverCrouches, bool observerCrouches)
    {
        var (mover, observer) = Spawn(world, team);
        JoinLane(world, mover, moverCrouches);
        JoinLane(world, observer, observerCrouches);
        const double centreX = .9, cabinetZ = -6, halfCross = 2.5;
        var side = team == "cyan" ? -1 : 1;
        var moverZ = cabinetZ + 3 * side;
        var observerZ = cabinetZ - 3 * side;
        Walk(world, mover, 0, moverZ, moverCrouches);
        Walk(world, mover, centreX - halfCross, moverZ, moverCrouches);
        Walk(world, observer, 0, observerZ, observerCrouches);
        Walk(world, observer, centreX, observerZ, observerCrouches);
        var legs = new List<object>();
        foreach (var direction in new[] { 1, -1 })
        {
            bool? last = null;
            var edges = new List<Edge>();
            var samples = 0;
            var hiddenSamples = 0;
            void Sample()
            {
                Rest(world, observer, observerCrouches);
                var seen = Mutual(world, mesh, mover, observer);
                if (seen != last)
                    edges.Add(new Edge(samples, Math.Round(mover.X, 3), seen));
                if (!seen) hiddenSamples++;
                last = seen;
                samples++;
            }
            Sample();
            if (last != true) throw new InvalidDataException("Cabinet crossing must begin in the clear.");
            Walk(world, mover, centreX, moverZ, moverCrouches, Sample);
            Hold(world, mover, moverCrouches, () =>
            {
                Sample();
                if (last != false) throw new InvalidDataException("The cabinet exposed a stopped player.");
            });
            Walk(world, mover, centreX + direction * halfCross, moverZ, moverCrouches, Sample);
            if (last != true || edges.Count != 3) throw new InvalidDataException("Expected one continuous cabinet shadow between two clear views.");
            var (lossTick, returnTick) = moverCrouches ? (42, 177) : (26, 137);
            if (edges[1].Tick != lossTick || edges[2].Tick != returnTick)
                throw new InvalidDataException($"Cabinet shadow changed from {team}: ticks {edges[1].Tick} to {edges[2].Tick}, expected {lossTick} to {returnTick}.");
            legs.Add(new { direction, samples, hiddenSamples, edges });
        }
        return new { movingTeam = team, moverCrouches, observerCrouches, moverZ, observerZ, legs };
    }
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
                var sight=mesh.Visible(BotPoint.At(shooter),BotPoint.At(target),shooter.TorsoY,target.TorsoY);
                var pulse=world.PulseReaches(shooter,target);
                if (sight!=(!ShelteredStart(world) && i==0 && j==0) || pulse!=sight)
                    throw new InvalidDataException($"The opening from {team} seat {i+1} to seat {j+1} changed.");
                if (sight) lines[i]++;
                if (pulse) pulses[i]++;
            }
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
        if (spawn.Distance(Point(authored))>Arrival || !visitor.Grounded || !world.CanOccupy(spawn.X,spawn.Z) ||
            Math.Abs(visitor.Yaw-authored.GetProperty("yaw").GetDouble())>Arrival)
            throw new InvalidDataException($"Authored spawn {team} {slot+1} is obstructed or displaced.");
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
        foreach(var (name,stop,index) in new[]{("Broken span",Crew,0),("Span survey",Machine,1),("Survey panels",Panels,2)})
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
        var player = new Player("Viaduct walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Survey van",new(-8.861,-17.25),cover[0]),
            walker.Inspect("Broken span",Crew,cover[0]),
            walker.Inspect("Span survey",Machine,cover[1]),
            walker.Inspect("Survey panels",Panels,cover[2]),
            walker.Inspect("Bridge scanner",new(-1.933,11.296),cover[1]),
            walker.Inspect("Arch tracing bench",new(22,11.55),world.Blocks.Single(b=>b.X==22 && b.Z==7.82)),
            walker.Inspect("Projection table",new(23.4,22.55),world.Blocks.Single(b=>b.X==20.96 && b.Z==22.42)),
            walker.Inspect("Viewing rail",new(20.96,28.95),world.Blocks.Single(b=>b.X==20.96 && b.Z==31.25)) };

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
        BothWays("Bridge passage",map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        BothWays("Eastern ground route past the pavilion",map.GetProperty("exteriorRoutes")[0].EnumerateArray().Select(Point).ToArray());
        foreach (var fixture in places.EnumerateObject().Where(p => p.Value.TryGetProperty("city",out var city) && city.GetString()=="opal-viaduct"))
        {
            var place = fixture.Value;
            var archiveWalk = Archived(place.GetProperty("walk"));
            var exit=place.TryGetProperty("exitPath",out var onward)?Archived(onward):[];
            BothWays(fixture.Name, [..Archived(place.GetProperty(team)), ..archiveWalk, ..exit]);
            if (place.TryGetProperty("reverseApproaches",out var reverse))
            {
                var onwardReturn=place.TryGetProperty("reverseExitPath",out var other)?Archived(other):[];
                BothWays(fixture.Name+" other entrance",[..Archived(reverse.GetProperty(team)),..archiveWalk.Reverse(),..onwardReturn]);
            }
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
        foreach(var x in new[]{17d,14.75,19.25})
        {
            var deck=x==17;
            var profile=new[]{(-8.5,0d),(-5.25,0),(-3.875,.5),(-2.5,1),(-.5,1),(1.5,1),(2.875,.5),(4.25,0),(6.2,0)};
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
        Sight("Across the raised crossing",new(14.75,-.5),new(19.25,-.5),crouch?new ArenaBlock(17,-.5,2.5,4,1):null);
        Sight("Under the pavilion",new(0,-20),new(0,20),null);
        Sight("East of the pavilion",new(10,-20),new(10,20),null);
        Sight("Western shoulder of the deck",new(14.75,13.75),new(14.75,-20),null);
        Sight("Through the camera passage gate",new(16.95,10.68),new(20.85,10.68),null);
        Sight("Through the tracing camera gate",new(23.85,10.68),new(23.85,15),null);
        var zone=ZoneCatalog.ForWorld(world.Key) ?? throw new InvalidDataException("Missing Opal zone.");
        if (zone.X!=0 || zone.Z!=0 || zone.Radius!=3) throw new InvalidDataException("The signed central objective moved.");
        var zoneMarks=new List<object>();
        foreach(var reverse in new[]{false,true})
        {
            var marks=new[]{-3.1,-2.9,0,2.9,3.1};
            foreach (var z in reverse?marks.Reverse():marks)
            {
                walker.Walk(new(0,z),approach:z==(reverse?3.1:-3.1));
                var inside=zone.Contains(player.X,player.Z);
                if(inside!=(Math.Abs(z)<3)) throw new InvalidDataException("Unexpected bridge zone occupancy.");
                zoneMarks.Add(new {reverse,z,inside,at=BotPoint.At(player)});
            }
        }
        var closedShoulders = new List<object>();
        for(int i=0;i<cover.Length;i++)
        {
            var block=cover[i];
            var side=block.W>=block.D;
            foreach(var offset in new[]{0,-1,1})
            {
                var x=block.X+(side?offset*(block.W/2+.65):0);
                var z=block.Z+(side?0:offset*(block.D/2+.65));
                // At the south screen the bridgehouse backs the central face. Its
                // west end still allows an observer to stand on either side.
                if (offset==0 && i==2) x=-6.75;
                var dx=side?0:block.W/2+.57;
                var dz=side?block.D/2+.57:0;
                var a=new BotPoint(x-dx,z-dz);
                var b=new BotPoint(x+dx,z+dz);
                var accessibleA=world.CanOccupy(a.X,a.Z);
                var accessibleB=world.CanOccupy(b.X,b.Z);
                var linkedShoulder=i==4 && offset==-1;
                if (linkedShoulder)
                {
                    if (accessibleA && accessibleB) throw new InvalidDataException($"Cover {i+1} lost its adjoining shelter.");
                    closedShoulders.Add(new {cover=i+1,offset,a,b,accessibleA,accessibleB});
                    continue;
                }
                Sight($"Cover {i+1}, edge {offset}",a,b,offset==0?block:null);
                if (offset!=0) { walker.Walk(a); walker.Walk(b); }

            }
        }

        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,sight,zoneMarks,closedShoulders,walker.Replans,
            totalTicks=walker.Ticks,totalMetres=Round(walker.Metres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Viaduct bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Crew,Chart,Panels,new(0,-14),new(0,0),Machine,new(0,14),new(10,17),Span,
            new(18.2,10.68),new(22,11.55),new(23.85,13.46),new(24,19.83),new(22.05,20.83),
            new(23.4,22.55),new(22.75,25.2),new(20.5,26.8),new(20.96,28.95),
            new(14.75,6.2),new(14.75,-8.5),new(17,-.5),new(19.25,-8.5),new(19.25,6.2)];
        BotPoint? previousGoal=null;
        foreach(var goal in path.Concat(path.Reverse().Skip(1)))
        {
            var route=new BotRoute();
            var origin=BotPoint.At(body);
            int plans=0;
            var peakHeight=body.Y;
            var flatReturn=previousGoal is {} last && last.X==goal.X && (goal.X is 14.75 or 19.25) && Math.Abs(last.Z-goal.Z)>14;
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
