using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class CoalclayReturn
{
    private static double Round(double value) => Math.Round(value, 4);
    private static BotPoint Point(JsonElement point) => new(point.GetProperty("x").GetDouble(), point.GetProperty("z").GetDouble());

    internal static async Task Write(string publication, string output)
    {
        static string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
        var root = Path.GetFullPath(publication);
        var server = Hash(Path.Combine(root, "PrismYard.Server.dll"));
        if (Hash(typeof(Player).Assembly.Location) != server) throw new InvalidDataException("Use the published server DLL.");
        var web = Path.Combine(root, "wwwroot");
        var mapFile = Path.Combine(web, "assets", "maps", "gyumri.json");
        using var json = JsonDocument.Parse(File.ReadAllBytes(mapFile));
        var map = json.RootElement;
        var world = new WorldCatalog(web).Get("gyumri");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var workshopReturns=new List<object>();
        var bots=new List<object>();
        var seats=new List<object>();
        using var archive=JsonDocument.Parse(File.ReadAllBytes(PlaceArchive(root)));
        var spawns = new List<object>();
        var edgeVisits = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
            foreach (var crouch in new[]{false,true}) edgeVisits.Add(DryingYard(world,mesh,team,crouch));
        Console.WriteLine("Drying yard: four signed approaches, one-metre steps and returns passed.");
        foreach (var team in new[] { "cyan", "amber" })
        {
            for (var slot = 0; slot < 8; slot++)
            {
                var seat = new Player("Seat check", team, slot: slot);
                seat.Respawn(world);
                var pose = BotPoint.At(seat);
                if (pose.Distance(Point(map.GetProperty("spawns").GetProperty(team)[slot])) > .001 ||
                    !world.CanOccupy(seat.X, seat.Z) || !seat.Grounded)
                    throw new InvalidDataException($"{team} seat {slot + 1} is blocked or moved.");
                spawns.Add(new { team, seat = slot + 1, pose });
            }
            bots.Add(BotCircuit(world,mesh,team));
            foreach (var crouch in new[] { false, true })
            {
                trips.Add(Trip(world,mesh,map,team,crouch));
                workshopReturns.Add(WorkshopReturn(world,mesh,map,archive.RootElement,team,crouch));
                for(int i=0;i<8;i++)seats.Add(SeatReturn(world,mesh,map,team,i,crouch));
            }
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(mapFile),
            tickRate = 60, spawns, edgeVisits, trips, workshopReturns, seats, bots };
        var file = Path.GetFullPath(output);
        Directory.CreateDirectory(Path.GetDirectoryName(file)!);
        File.WriteAllText(file, JsonSerializer.Serialize(report, new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true }) + "\n");
        Console.WriteLine("Coalclay: 16 clear spawns, four team/stance circuits, crossings, signed outpost approaches, doors and archived routes passed.");
    }

    private static object DryingYard(WorldDefinition world,BotNavigationMesh mesh,string team,bool crouch)
    {
        var body=new Player("Drying yard visitor",team);
        body.Respawn(world);
        var walker=new PublishedRouteWalker(world,mesh,body,crouch);
        var start=new BotPoint(-24.982,-22.459);
        var pose=new BotPoint(-24.55,-18.39);
        const double yaw=4.023461;
        walker.Walk(start,approach:true);
        walker.Walk(pose);
        var at=BotPoint.At(body);
        var displaySight=new List<object>();
        // The rack stands across the non-walkable west boundary. Its local X
        // runs along the shelves; the published visual checker covers the fence.
        foreach(var (u,y,v) in new[]{(-1.59,.77,.098),(-.41,.70,.098),(.365,.68,.098),(1.45,.81,.098),
            (-1.31,1.72,.098),(-.58,1.77,.098),(.52,1.74,.098),(1.22,1.68,.098),(-.94,.48,.218),(.82,.48,.218)})
        {
            var x=-30.21+u*Math.Cos(.882)+v*Math.Sin(.882);
            var z=-23.052+v*Math.Cos(.882)-u*Math.Sin(.882);
            var distance=at.Distance(new(x,z));
            var eye=body.Y+1.33-body.StanceLowering;
            var hit=world.TracePulse(at.X,eye,at.Z,(x-at.X)/distance,(z-at.Z)/distance,(y-eye)/distance,distance);
            if(hit.HasValue)throw new InvalidDataException("A server solid masks the drying rack.");
            displaySight.Add(new{x=Round(x),y,z=Round(z),eye,clearMetres=Round(distance)});
        }
        walker.Walk(new(at.X+Math.Sin(yaw),at.Z+Math.Cos(yaw)));
        var forward=at.Distance(BotPoint.At(body));
        if(Math.Abs(forward-1)>.003 || Math.Abs(body.Y)>.002 ||
            Math.Abs(Math.IEEERemainder(body.Yaw-yaw,2*Math.PI))>.003)throw new InvalidDataException("Drying yard step changed.");
        walker.Walk(at);
        walker.Walk(start);
        var returnError=Round(BotPoint.At(body).Distance(start));
        var original=new BotPoint(-25.33,-19.032);
        walker.Walk(original);
        var oldAt=BotPoint.At(body);
        var requested=new BotPoint(oldAt.X+Math.Sin(yaw),oldAt.Z+Math.Cos(yaw));
        // Run the same movement command against the original edge position.
        for(var tick=0;tick<360;tick++)
        {
            var here=BotPoint.At(body);
            body.SetMovementInput(Math.Min(1,here.Distance(requested)),0,Math.Atan2(requested.X-here.X,requested.Z-here.Z),crouch,false);
            body.Move(1d/60,world);
        }
        var boundary=BotPoint.At(body);
        if(Math.Abs(boundary.X+world.HalfSize-Arena.PlayerRadius)>.002 ||
            Math.Abs(boundary.Z-requested.Z)>.002 || !body.Grounded)
            throw new InvalidDataException("Original boundary control changed.");
        return new {team,crouch,start,pose,yaw,forwardMetres=Round(forward),height=body.Y,returnError,displaySight,
            originalControl=new{original,requested,boundary,shortfall=Round(boundary.Distance(requested))},walker.Ticks};
    }

    private static string PlaceArchive(string publication)
    {
        foreach(var start in new[]{Directory.GetCurrentDirectory(),publication})
            for(var dir=new DirectoryInfo(start);dir!=null;dir=dir.Parent)
            {
                var path=Path.Combine(dir.FullName,"game","work","full-game","checks","CityDistrictRoutes","place-routes.json");
                if(File.Exists(path))return path;
            }
        throw new DirectoryNotFoundException("Run inside the ARDA checkout to load the saved workshop walks.");
    }

    private static object SeatReturn(WorldDefinition world,BotNavigationMesh mesh,JsonElement map,string team,int index,bool crouch)
    {
        var body=new Player("Workshop seat",team,slot:index);
        body.Respawn(world);
        var spawn=BotPoint.At(body);
        var opposing=team=="cyan"?"amber":"cyan";
        var seen=new List<int>(); var reached=new List<int>();
        for(int i=0;i<8;i++)
        {
            var target=new Player("Opposing seat",opposing,slot:i);
            target.Respawn(world);
            var yaw=Math.Atan2(target.X-spawn.X,target.Z-spawn.Z);
            body.SetMovementInput(0,0,yaw,crouch,false);target.SetMovementInput(0,0,yaw+Math.PI,crouch,false);
            body.Move(1d/60,world); target.Move(1d/60,world);
            if(mesh.Visible(spawn,BotPoint.At(target),body.TorsoY,target.TorsoY))seen.Add(i+1);
            if(world.PulseReaches(body,target))reached.Add(i+1);
        }
        if(seen.Count!=0 || reached.Count!=0)throw new InvalidDataException($"Coalclay {team} seat {index+1} lost screening.");
        var walker=new PublishedRouteWalker(world,mesh,body,crouch);
        var doors=new List<object>();
        foreach(var door in map.GetProperty("doors").EnumerateArray())
        {
            var centre=Point(door);
            var offset=team=="cyan"?.65:-.65;
            var dx=door.GetProperty("axis").GetString()=="z"?offset:0;
            var dz=dx==0?offset:0;
            var entry=new BotPoint(centre.X-dx,centre.Z-dz);
            var exit=new BotPoint(centre.X+dx,centre.Z+dz);
            walker.Walk(entry,approach:true);walker.Walk(centre);walker.Walk(exit);walker.Walk(centre);walker.Walk(entry);
            walker.Walk(spawn,approach:true);
            doors.Add(new{id=door.GetProperty("id").GetString(),entry,exit,returnError=Round(BotPoint.At(body).Distance(spawn))});
        }
        return new{team,slot=index+1,crouch,spawn,seen,reached,doors,walker.Ticks};
    }

    private static object WorkshopReturn(WorldDefinition world,BotNavigationMesh mesh,JsonElement map,JsonElement archive,string team,bool crouch)
    {
        var body=new Player("Courtyard and street",team); body.Respawn(world);
        var spawn=BotPoint.At(body);
        var walker=new PublishedRouteWalker(world,mesh,body,crouch);
        var routes=new List<object>();
        static IEnumerable<BotPoint> Points(JsonElement rows)=>rows.EnumerateArray().Select(r=>new BotPoint(r[0].GetDouble(),r[1].GetDouble()));
        foreach(var fixture in archive.EnumerateObject().Where(f=>f.Name=="gyumri" || f.Value.TryGetProperty("city",out var city)&&city.GetString()=="gyumri"))
        {
            var place=fixture.Value;
            foreach(var reverse in new[]{false,true})
            {
                var through=Points(place.GetProperty("walk"));
                var approach=reverse?place.GetProperty("reverseApproaches"):place;
                var path=Points(approach.GetProperty(team)).Concat(reverse?through.Reverse():through).ToArray();
                walker.Walk(path[0],approach:true);
                var tick=walker.Ticks;
                foreach(var at in path.Skip(1))walker.Walk(at);
                routes.Add(new{fixture.Name,reverse,count=path.Length,ticks=walker.Ticks-tick,end=BotPoint.At(body)});
            }
        }
        var bypasses=new List<object>();
        foreach(var z in new[]{-25.25,-20.75})
            foreach(var westward in new[]{false,true})
            {
                var a=westward?23.3:12.7; var b=westward?12.7:23.3;
                walker.Walk(new(a,z),approach:true);
                foreach(var x in new[]{a,(a+b)/2,b})
                {
                    walker.Walk(new(x,z));
                    if(Math.Abs(body.Y)>.001)throw new InvalidDataException("Bypass left ground.");
                }
                bypasses.Add(new{z,westward,floor=body.Y});
            }
        var houses=new List<object>();
        foreach(var house in map.GetProperty("blocks").EnumerateArray().Where(h=>h.GetProperty("kind").GetString()=="house"))
        {
            var centre=Point(house);
            if(world.CanOccupy(centre.X,centre.Z))throw new InvalidDataException("A sealed house opened.");
            var block=world.Blocks.Single(b=>b.X==centre.X&&b.Z==centre.Z);
            var sides=new[]{new BotPoint(centre.X,centre.Z+block.D/2+1),new(centre.X,centre.Z-block.D/2-1),
                new(centre.X+block.W/2+1,centre.Z),new(centre.X-block.W/2-1,centre.Z)};
            var stand=sides.First(p=> Math.Abs(p.X)<world.HalfSize-.46 && Math.Abs(p.Z)<world.HalfSize-.46 &&
                world.CanOccupy(p.X,p.Z) && mesh.Plan(BotPoint.At(body),p,new HashSet<int>()).Count>0);
            walker.Walk(stand,approach:true);
            houses.Add(new{id=house.GetProperty("id").GetString(),stand,coreSolid=true});
        }
        var rays=new List<object>();
        void Face(string name,ArenaBlock block,BotPoint stand,double x,double y,double z)
        {
            walker.Walk(stand,approach:true);
            var at=BotPoint.At(body);var length=at.Distance(new(x,z));var dx=(x-at.X)/length;var dz=(z-at.Z)/length;
            var face=Arena.PulseBlockEntry(at.X,at.Z,dx,dz,length+.002,block)??throw new InvalidDataException("Missed "+name);
            var eye=body.Y+1.33-body.StanceLowering;
            var hit=world.TracePulse(at.X,eye,at.Z,dx,dz,(y-eye)/length,face-.001);
            if(hit.HasValue)throw new InvalidDataException("Blocked before "+name);
            rays.Add(new{name,stand,x,y,z,eye,clearToHousing=Round(face)});
        }
        var van=world.Frontline!.Cover[0]; var charger=world.Frontline.Cover[1];
        foreach(var sign in new[]{-1,1})
        {
            foreach(var u in new[]{-.303,-.092})
                Face("Mended jar",van,new(van.X+sign*2.3,van.Z),van.X+sign*.45*van.W,.75*van.H,van.Z-u*van.D);
            for(int i=-2;i<=2;i++)
                Face("Live cell "+(i+3),charger,new(charger.X,charger.Z+sign*2.3),charger.X+i*.142*charger.W,.958*charger.H,charger.Z+sign*.436*charger.D);
        }
        walker.Walk(spawn,approach:true);
        return new{team,crouch,routes,bypasses,houses,rays,returnError=Round(BotPoint.At(body).Distance(spawn))};
    }

    private static object BotCircuit(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var bot=new Player("Workshop bot",team);bot.Respawn(world);
        var spawn=BotPoint.At(bot);
        BotPoint[] stops=[spawn,new(-24.982,-22.459),new(-24.55,-18.39),new(12.7,-23),new(18,-23),
            new(23.3,-23),new(23.3,-20.75),new(12.7,-20.75),new(-6.45,-15.05),new(0,-8),
            new(8,-4),new(9.8,.3),new(12,5),new(12.726,7.922),new(3.45,6.19),new(-.08,4.7)];
        var legs=new List<object>();
        foreach(var goal in stops.Skip(1).Concat(stops.Reverse().Skip(1)))
        {
            var route=new BotRoute(); var origin=BotPoint.At(bot);
            for(int tick=0;;tick++)
            {
                if(tick>=7200)throw new InvalidDataException($"Bot stalled before {goal}.");
                var now=TimeSpan.FromSeconds(tick/60d);
                if(tick%24==0&&route.NeedsPlan(now,goal))route.Plan(mesh,BotPoint.At(bot),goal,new HashSet<int>(),now);
                route.Steer(bot,mesh,now,null);bot.Move(1d/60,world);
                if(!bot.Grounded||!world.CanOccupy(bot.X,bot.Z))throw new InvalidDataException("Bot lost footing.");
                if(!route.Arrived)continue;
                var error=BotPoint.At(bot).Distance(goal);
                if(error>.81)throw new InvalidDataException($"Missed {goal}.");
                legs.Add(new{origin,goal,ticks=tick+1,error=Round(error)});break;
            }
        }
        return new{team,legs};
    }

    internal static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, string team, bool crouch,
        bool originalCellTargets = false)
    {
        var body = new Player("Coalclay visitor", team);
        body.Respawn(world);
        var spawn = BotPoint.At(body);
        var reverse = team == "amber";
        var sector = world.Frontline ?? throw new InvalidDataException("Missing Coalclay outposts.");
        var walker = new PublishedRouteWalker(world, mesh, body, crouch, originalCellTargets);
        var outposts = new[] {
            walker.Inspect("Mended jar crew stop", new(-24.982,-22.459), sector.Cover[0]),
            walker.Inspect("Van outpost", new(-25.33,-19.032), sector.Cover[0]),
            walker.Inspect("Street charger cover", new(16.091,8.353), sector.Cover[1]),
            walker.Inspect("Charge bank", new(10.875,7.953), sector.Cover[1]),
            walker.Inspect("Power diversion machine log", new(12.726,7.922), sector.Cover[1]) };

        var west = new BotPoint(12.7,-23);
        var east = new BotPoint(23.3,-23);
        walker.Walk(reverse ? east : west, approach: true);
        var entry = BotPoint.At(body);
        var startCrossing = walker.Ticks;
        walker.Walk(new(18,-23));
        if (Math.Abs(body.Y - 1.4) > .001) throw new InvalidDataException("Deck centre moved.");
        walker.Walk(new(16.78,-23));
        var viewpoint = BotPoint.At(body);
        var height = body.Y;
        const double heading = 1.577;
        body.SetMovementInput(0,0,heading,crouch,false);
        if (Math.Abs(height-1.4) > .001 || body.Yaw != heading) throw new InvalidDataException("Cold kilns deck view moved.");
        // Centres of the three east-facing view targets in the published winter
        // kilns artwork. Project from the real player eye, including crouch.
        var kilnShutters = new List<object>();
        var eye = height + 1.33 - body.StanceLowering;
        foreach (var kiln in new[] { -12d, -4d, 7d })
        {
            var targetX = world.HalfSize + 17 - .32 * .88;
            var targetZ = -21 + kiln * .88;
            var targetY = (.21 + 2.73 / 2) * .88;
            var dx = targetX - body.X;
            var dz = targetZ - body.Z;
            var length = Math.Sqrt(dx * dx + dz * dz);
            if(world.TracePulse(body.X,eye,body.Z,dx/length,dz/length,(targetY-eye)/length,length).HasValue)
                throw new InvalidDataException("A server solid masks the cold kiln shutter.");
            var depth = dx * Math.Sin(heading) + dz * Math.Cos(heading);
            var screenX = 400 + 562.5 * (dx * Math.Cos(heading) - dz * Math.Sin(heading)) / depth;
            var screenY = 225 - 562.5 * (targetY - eye) / depth;
            var zoomX = 400 + 2 * (screenX - 400);
            var zoomY = 225 + 2 * (screenY - 225);
            if (depth <= 0 || zoomX is < 0 or >= 800 || zoomY is < 0 or >= 450)
                throw new InvalidDataException("A kiln shutter falls outside the 2Ã— Cold kilns view.");
            kilnShutters.Add(new { targetX, targetY, targetZ, screenX = Round(screenX), screenY = Round(screenY),
                zoomX = Round(zoomX), zoomY = Round(zoomY) });
        }
        walker.Walk(new(viewpoint.X+Math.Sin(heading), viewpoint.Z+Math.Cos(heading)));
        var forward = viewpoint.Distance(BotPoint.At(body));
        if (Math.Abs(forward-1)>.003 || Math.Abs(body.Y-height)>.001) throw new InvalidDataException("Cold kilns step left the deck.");
        walker.Walk(viewpoint);
        walker.Walk(reverse ? west : east);
        if (Math.Abs(body.Y)>.001) throw new InvalidDataException("Did not exit the opposite ramp.");
        var crossing = new { entry, viewpoint, height, yaw = heading, eye, kilnShutters,
            forwardMetres = Round(forward), exit = BotPoint.At(body), ticks = walker.Ticks-startCrossing };

        var doors = new List<object>();
        foreach (var door in map.GetProperty("doors").EnumerateArray())
        {
            var p = Point(door);
            var zNormal = door.GetProperty("axis").GetString() == "x";
            var offset = reverse ? -.65 : .65;
            var inX = zNormal ? 0 : offset;
            var inZ = zNormal ? offset : 0;
            walker.Walk(new(p.X-inX,p.Z-inZ), approach: true);
            var start = BotPoint.At(body);
            walker.Walk(p);
            walker.Walk(new(p.X+inX,p.Z+inZ));
            doors.Add(new { id = door.GetProperty("id").GetString(), centre = p, metres = Round(start.Distance(BotPoint.At(body))) });
        }
        var rooms = new List<object>();
        foreach (var room in world.Rooms)
        {
            // The wheelwright marker is close to the yard's front wall.
            // Enter via the authored arch before turning toward the workbench.
            if (room.Id == "wheelwrights-yard")
            {
                var gate = Point(map.GetProperty("doors").EnumerateArray()
                    .Single(d => d.GetProperty("id").GetString() == "wheelwright-arch-gate"));
                walker.Walk(new(gate.X,gate.Z-.8), approach: true);
                walker.Walk(gate);
                walker.Walk(new(gate.X,room.Z));
            }
            walker.Walk(new(room.X,room.Z), approach: room.Id != "wheelwrights-yard");
            rooms.Add(new { room.Id, pose = BotPoint.At(body) });
        }
        var routes = new List<object>();
        foreach (var route in map.GetProperty("exteriorRoutes").EnumerateArray().Prepend(map.GetProperty("route")))
        {
            var points = route.EnumerateArray().Select(Point).ToArray();
            if (reverse) Array.Reverse(points);
            walker.Walk(points[0], approach: true);
            var start = walker.Ticks;
            foreach (var p in points.Skip(1)) walker.Walk(p);
            routes.Add(new { waypoints = points.Length, reverse, ticks = walker.Ticks-start });
        }
        walker.Walk(spawn, approach: true);
        return new { team, crouch, spawn, outposts, crossing, doors, rooms, routes, replans = walker.Replans, totalTicks = walker.Ticks,
            totalMetres = Round(walker.Metres), spawnReturnErrorMetres = Round(BotPoint.At(body).Distance(spawn)) };
    }
}

internal sealed class PublishedRouteWalker(WorldDefinition world, BotNavigationMesh mesh, Player body, bool crouch,
    bool originalCellTargets = false)
{
    internal int Ticks { get; private set; }
    internal double Metres { get; private set; }
    internal List<object> Replans { get; } = [];

    internal void Walk(BotPoint goal, bool approach = false)
    {
        // The scripted walker stops at every cell, unlike BotRoute's continuous
        // steering. Replan once around a stalled intermediate cell. The signed
        // endpoints, archived routes, doorways and deck never take a detour.
        if (approach && BotPoint.At(body).Distance(goal) > .002)
        {
            int avoid = -1;
            for (int attempt = 0; attempt < 2; attempt++)
            {
                var cells = mesh.Plan(BotPoint.At(body), goal, new HashSet<int>(), avoid);
                if (cells.Count == 0) throw new InvalidDataException($"No {body.Team} route to {goal}.");
                int blocked = -1;
                foreach (var cell in cells)
                {
                    var waypoint = mesh.Point(cell);
                    if (!originalCellTargets) waypoint = CoalclayTurn.ClearanceTarget(world, mesh, BotPoint.At(body), waypoint);
                    if (StepTo(waypoint)) continue;
                    blocked = cell;
                    break;
                }
                if (blocked == -1) break;
                if (attempt == 1) throw new InvalidDataException($"Failed to replan toward {goal}.");
                avoid = blocked;
                Replans.Add(new { at = BotPoint.At(body), waypoint = mesh.Point(blocked), goal });
            }
        }
        if (!StepTo(goal)) throw new InvalidDataException($"Blocked at {BotPoint.At(body)} before {goal}.");
    }

    bool StepTo(BotPoint stop)
    {
        var idle = 0;
        for (var i = 0; i < 1500; i++)
        {
            var from = BotPoint.At(body);
            var left = from.Distance(stop);
            if (left <= .002) return true;
            body.SetMovementInput(Math.Min(1, left), 0, Math.Atan2(stop.X-from.X, stop.Z-from.Z), crouch, false);
            body.Move(1d / 60, world);
            Ticks++;
            var step = from.Distance(BotPoint.At(body));
            Metres += step;
            if (!body.Grounded || body.Crouching != crouch || !world.CanOccupy(body.X, body.Z) ||
                Math.Abs(body.Y-world.GroundHeight(body.X, body.Z)) > .001)
                throw new InvalidDataException($"Invalid movement at {BotPoint.At(body)}.");
            idle = step < 1e-7 ? idle + 1 : 0;
            if (idle >= 30) return false;
        }
        return false;
    }
    internal object Inspect(string name, BotPoint stop, ArenaBlock target)
    {
        var start = Ticks;
        Walk(stop, approach: true);
        var pose = BotPoint.At(body);
        var length = pose.Distance(new(target.X,target.Z));
        var dx = (target.X-body.X)/length;
        var dz = (target.Z-body.Z)/length;
        var face = Arena.PulseBlockEntry(body.X, body.Z, dx, dz, length, target);
        var hit = world.TracePulse(body.X, body.TorsoY, body.Z, dx, dz, 0, length);
        if (face == null || hit == null || Math.Abs(hit.Value.Distance-face.Value) > .001)
            throw new InvalidDataException($"Lost direct sight to {name}.");
        Walk(new(pose.X+dx,pose.Z+dz));
        var forward = pose.Distance(BotPoint.At(body));
        if (Math.Abs(forward-1) > .003) throw new InvalidDataException($"{name} approach is blocked.");
        return new { name, stop, pose, firstHitMetres = Math.Round(hit.Value.Distance, 4), forwardMetres = Math.Round(forward, 4), ticks = Ticks-start };
    }
}
