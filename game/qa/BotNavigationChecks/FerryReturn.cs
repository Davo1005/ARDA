using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class FerryReturn
{
    private const double Tolerance = .008;
    private const int Rate = 60;
    private static readonly BotPoint Hand = new(12.1,-8.15);
    private const double HandYaw = -1.1985654647482151;

    internal static Task Rime(string publication,string output)
    {
        for(var dir=new DirectoryInfo(Directory.GetCurrentDirectory());dir!=null;dir=dir.Parent)
        {
            var fixture=Path.Combine(dir.FullName,"game","work","full-game","checks","CityDistrictRoutes","place-routes.json");
            if(File.Exists(fixture))return Write(publication,fixture,output,true);
        }
        throw new DirectoryNotFoundException("Run from inside the ARDA checkout containing the signed ferry routes.");
    }

    internal static async Task Write(string publication, string routeFixture, string output,bool expanded=false)
    {
        static string Hash(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));
        var web = Path.Combine(Path.GetFullPath(publication), "wwwroot");
        var serverHash = Hash(Path.Combine(publication, "PrismYard.Server.dll"));
        if (Hash(typeof(Player).Assembly.Location) != serverHash)
            throw new InvalidDataException("Use the server assembly from the selected publication.");
        using var fixture = JsonDocument.Parse(File.ReadAllBytes(routeFixture));
        var dock = fixture.RootElement.GetProperty("stockholm-ferry").GetProperty("walk").EnumerateArray()
            .Select(p => new BotPoint(p[0].GetDouble(), p[1].GetDouble())).Prepend(new(-10, -21.8)).ToArray();
        var world = new WorldCatalog(web).Get("stockholm");
        var mesh = await BotNavigationMesh.Load(world);
        var handRelease=new List<object>();
        if(expanded)
        {
            foreach(var team in new[]{"cyan","amber"})
                foreach(var crouch in new[]{false,true})handRelease.Add(Release(world,mesh,team,crouch));
            Console.WriteLine("Hand release: four signed approaches, one-metre steps and returns passed.");
        }
        var trips = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        foreach (var crouch in new[] { false, true })
            trips.Add(Trip(world, mesh, team, crouch, dock));
        object? district=null;
        if(expanded)
        {
            using var map=JsonDocument.Parse(File.ReadAllBytes(Path.Combine(web,"assets","maps","stockholm.json")));
            using var homes=JsonDocument.Parse(File.ReadAllBytes(Path.Combine(Path.GetDirectoryName(routeFixture)!,"residential-routes.json")));
            var circuits=new List<object>();
            var seats=new List<object>();
            var bots=new List<object>();
            foreach(var team in new[]{"cyan","amber"})
            {
                bots.Add(BotCircuit(world,mesh,team));
                foreach(var crouch in new[]{false,true})
                {
                    circuits.Add(District(world,mesh,map.RootElement,fixture.RootElement,homes.RootElement.GetProperty("stockholm"),team,crouch));
                    for(int slot=0;slot<8;slot++)seats.Add(Seat(world,mesh,map.RootElement,team,slot,crouch));
                }
            }
            district=new{circuits,seats,bots};
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = serverHash,
            layoutSha256 = Hash(Path.Combine(web, "assets", "frontlines.json")), routeFixtureSha256 = Hash(routeFixture),
            tickRate = Rate, method = "Grounded movement from the first team seat. Walk each ramp and both ground returns, inspect the receiver and nursery, walk the dock in both directions and return to spawn. Then approach Winter ferry, walk directly to Both banks, advance and backpedal one metre at its signed yaw, and return via Winter ferry to spawn. Sight uses eye-to-fitting segments against server solids and ramp heights. The separate pulse trace includes the canal movement barrier. Tick counts include slowing at waypoints.", trips };
        var file = Path.GetFullPath(output);
        Directory.CreateDirectory(Path.GetDirectoryName(file)!);
        var options=new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true};
        var receipt=JsonSerializer.SerializeToNode(report,options)!.AsObject();
        if(expanded)
        {
            receipt["handRelease"]=JsonSerializer.SerializeToNode(handRelease,options);
            receipt["district"]=JsonSerializer.SerializeToNode(district,options);
        }
        File.WriteAllText(file,receipt.ToJsonString(options)+"\n");
        Console.WriteLine($"Rime Ferry: {trips.Count} standing/crouched team circuits, eight raised crossings, eight ground returns, eight directed dock walks and four market-bend returns passed.");
    }

    private static object Release(WorldDefinition world,BotNavigationMesh mesh,string team,bool crouch)
    {
        var visitor=new Player("Hand release visitor",team);
        visitor.Respawn(world);
        var walker=new PublishedRouteWalker(world,mesh,visitor,crouch);
        var sluice=new BotPoint(13.507,-9.55);
        var pose=Hand;
        var yaw=HandYaw;
        walker.Walk(sluice,approach:true);
        var start=walker.Ticks;
        var before=visitor.WallContactSequence;
        var corner=new BotPoint(pose.X,-9.55);
        walker.Walk(corner);
        walker.Walk(pose);
        var at=BotPoint.At(visitor);
        walker.Walk(new(at.X+Math.Sin(yaw),at.Z+Math.Cos(yaw)));
        var advanced=BotPoint.At(visitor);
        if(Math.Abs(advanced.Distance(at)-1)>.003 || Math.Abs(visitor.Y)>.001 || Math.Abs(visitor.Yaw-yaw)>.003)
            throw new InvalidDataException("The Hand release step changed.");
        walker.Walk(at);
        walker.Walk(corner);
        walker.Walk(sluice);
        if(visitor.WallContactSequence!=before)throw new InvalidDataException("Hand release contacted a wall.");
        return new{team,crouch,sluice,corner,pose,yaw,advanced,forwardMetres=Math.Round(advanced.Distance(at),4),
            returnError=Math.Round(BotPoint.At(visitor).Distance(sluice),4),wallContacts=visitor.WallContactSequence-before,ticks=walker.Ticks-start};
    }

    private static object Seat(WorldDefinition world,BotNavigationMesh mesh,JsonElement map,string team,int slot,bool crouch)
    {
        var body=new Player("Quay seat",team,slot:slot);
        body.Respawn(world);
        var at=BotPoint.At(body);
        var authored=map.GetProperty("spawns").GetProperty(team)[slot];
        if(at.Distance(new(authored.GetProperty("x").GetDouble(),authored.GetProperty("z").GetDouble()))>.001 ||
            !body.Grounded || Math.Abs(body.Yaw-authored.GetProperty("yaw").GetDouble())>.001)
            throw new InvalidDataException("Moved ferry seat.");
        var sightings=new List<int>();var hits=new List<int>();
        for(int i=0;i<8;i++)
        {
            var target=new Player("Opposite quay",team=="cyan"?"amber":"cyan",slot:i);
            target.Respawn(world);
            var yaw=Math.Atan2(target.X-at.X,target.Z-at.Z);
            body.SetMovementInput(0,0,yaw,crouch,false);target.SetMovementInput(0,0,yaw+Math.PI,crouch,false);
            body.Move(1d/Rate,world);target.Move(1d/Rate,world);
            if(mesh.Visible(at,BotPoint.At(target),body.TorsoY,target.TorsoY))sightings.Add(i+1);
            if(world.PulseReaches(body,target))hits.Add(i+1);
        }
        if(sightings.Count!=0 || hits.Count!=0)throw new InvalidDataException("Ferry starting sight changed.");
        var walker=new PublishedRouteWalker(world,mesh,body,crouch);
        var doors=new List<object>();
        foreach(var door in map.GetProperty("doors").EnumerateArray())
        {
            var id=door.GetProperty("id").GetString();
            var centre=new BotPoint(door.GetProperty("x").GetDouble(),door.GetProperty("z").GetDouble());
            var crossX=door.TryGetProperty("axis",out var axis)?axis.GetString()=="z":id!="stone-lane-door";
            var offset=team=="cyan"?.62:-.62;
            var dx=crossX?offset:0;var dz=crossX?0:offset;
            var entry=new BotPoint(centre.X-dx,centre.Z-dz);var exit=new BotPoint(centre.X+dx,centre.Z+dz);
            walker.Walk(entry,approach:true);walker.Walk(centre);walker.Walk(exit);
            walker.Walk(centre);walker.Walk(entry);walker.Walk(at,approach:true);
            doors.Add(new{id,entry,exit,returnError=Math.Round(BotPoint.At(body).Distance(at),4)});
        }
        return new{team,slot=slot+1,crouch,spawn=at,sightings,hits,doors};
    }

    private static object District(WorldDefinition world,BotNavigationMesh mesh,JsonElement map,JsonElement archive,JsonElement home,string team,bool crouch)
    {
        var body=new Player("Ferry district",team);
        body.Respawn(world);
        var spawn=BotPoint.At(body);
        var walker=new PublishedRouteWalker(world,mesh,body,crouch);
        var routes=new List<object>();
        static IEnumerable<BotPoint> Points(JsonElement rows)=>rows.EnumerateArray().Select(r=>new BotPoint(r[0].GetDouble(),r[1].GetDouble()));
        void WalkRoute(string name,IEnumerable<BotPoint> points,bool reverse)
        {
            var path=points.ToArray();
            walker.Walk(path[0],approach:true);
            var min=body.Y;var max=body.Y;var start=walker.Ticks;
            foreach(var p in path.Skip(1))
            {
                try {walker.Walk(p);}catch(InvalidDataException exc){throw new InvalidDataException($"{name}, reverse={reverse} to {p}",exc);}
                min=Math.Min(min,body.Y);max=Math.Max(max,body.Y);
            }
            routes.Add(new{name,reverse,waypoints=path.Length,ticks=walker.Ticks-start,minHeight=min,maxHeight=max,end=BotPoint.At(body)});
        }
        foreach(var reverse in new[]{false,true})
        {
            foreach(var row in map.GetProperty("routes").EnumerateObject())
            {
                var points=Points(row.Value);WalkRoute(row.Name,reverse?points.Reverse():points,reverse);
            }
            var house=Points(home.GetProperty("approach")).Concat(Points(home.GetProperty("throughHouse")));
            WalkRoute("Pilot house to upper bedroom",reverse?house.Reverse():house,reverse);
            if(!reverse && Math.Abs(body.Y-home.GetProperty("upperMetres").GetDouble())>.002)
                throw new InvalidDataException("Pilot bedroom elevation changed.");
            foreach(var place in archive.EnumerateObject().Where(r=>r.Name=="stockholm"||r.Value.TryGetProperty("city",out var city)&&city.GetString()=="stockholm"))
            {
                var through=Points(place.Value.GetProperty("walk"));
                var approach=reverse?(place.Value.TryGetProperty("reverseApproaches",out var other)?Points(other.GetProperty(team)):[]):Points(place.Value.GetProperty(team));
                WalkRoute(place.Name,approach.Concat(reverse?through.Reverse():through),reverse);
            }
        }
        var rooms=new List<object>();
        foreach(var room in world.Rooms)
        {
            walker.Walk(new(room.X,room.Z),approach:true);rooms.Add(new{room.Id,reached=BotPoint.At(body)});
        }
        var gables=new List<object>();
        foreach(var house in map.GetProperty("blocks").EnumerateArray().Where(b=>b.GetProperty("kind").GetString()=="gable"))
        {
            var x=house.GetProperty("x").GetDouble();var z=house.GetProperty("z").GetDouble();
            var w=house.GetProperty("w").GetDouble()/2;var d=house.GetProperty("d").GetDouble()/2;
            if(world.CanOccupy(x,z))throw new InvalidDataException("A closed quay house opened.");
            var sides=new[]{0,.68,-.68}.SelectMany(f=>new[]{new BotPoint(x+w+1,z+d*f),new(x-w-1,z+d*f),
                new(x+w*f,z+d+1),new(x+w*f,z-d-1)});
            var side=sides.First(pos=>
            {
                if(Math.Max(Math.Abs(pos.X),Math.Abs(pos.Z))>=world.HalfSize-.45 || !world.CanOccupy(pos.X,pos.Z))return false;
                var path=mesh.Plan(BotPoint.At(body),pos,new HashSet<int>());
                return path.Count>0 && mesh.CanWalk(mesh.Point(path[^1]),pos);
            });
            walker.Walk(side,approach:true);
            gables.Add(new{name=house.GetProperty("id").GetString(),reached=BotPoint.At(body),coreSolid=true});
        }
        var shore=new List<object>();
        foreach(var block in map.GetProperty("blocks").EnumerateArray().Where(b=>b.GetProperty("kind").GetString()=="water"))
        {
            var x=block.GetProperty("x").GetDouble();var z=block.GetProperty("z").GetDouble();
            if(world.CanOccupy(x,z))throw new InvalidDataException("Canal became walkable.");
            foreach(var side in new[]{-1,1})
            {
                var bankZ=block.GetProperty("id").GetString()=="central-canal"?-12.8:z;
                var bank=new BotPoint(x+side*(block.GetProperty("w").GetDouble()/2+.84),bankZ);
                walker.Walk(bank,approach:true);
                shore.Add(new{name=block.GetProperty("id").GetString(),side,bank=BotPoint.At(body),height=body.Y});
            }
        }
        var hardware=new List<object>();
        var nursery=world.Frontline!.Cover[0];var receiver=world.Frontline.Cover[1];
        foreach(var side in new[]{-1,1})
        {
            var nurserySpot=new BotPoint(nursery.X+side*2.75,nursery.Z);
            walker.Walk(nurserySpot,approach:true);
            body.SetMovementInput(0,0,-side*Math.PI/2,crouch,false);
            foreach(var lower in new[]{2,24})
            {
                var u=.21-side*(70.5-50)*.0052;
                hardware.Add(Sight(world,body,lower==2?"Lower tray tally":"Upper tray tally",nursery,-u*nursery.D,.57+(lower+9)*.0055));
            }
            foreach(var x in new[]{-.156,.23})
                hardware.Add(Sight(world,body,"Empty bronze nursery clip",nursery,.243*nursery.D+side*x,.679/nursery.H,side*.47*nursery.W));
            var stand=side>0?Hand:new BotPoint(5.661,-4.914);
            walker.Walk(stand,approach:true);
            body.SetMovementInput(0,0,side>0?HandYaw:Math.Atan2(receiver.X-body.X,receiver.Z-body.Z),crouch,false);
            foreach(var (label,x,y,d) in new[]{("Ratchet socket",-.657,.681,.463),("Bound grip",-.15,.740,.468),("Loose green binding",-.04,.68,.472)})
                hardware.Add(Sight(world,body,label,receiver,side*x,y/receiver.H,side*d*receiver.W));
            foreach(var (label,u,y) in new[]{("Left shutter",11d,14d),("Right shutter",29,14),("Latch",20,12),
                ("Amber bar 1",52,14),("Amber bar 2",59,14),("Amber bar 3",66,14),("Funnel 1",91,21),("Funnel 2",104,21)})
                hardware.Add(Sight(world,body,label,receiver,side*(u-60)*.0053*receiver.D,.555+y*.0128));
        }
        var saved=new List<object>();
        foreach(var (name,stop,yaw) in new[]{("Frozen gate",new BotPoint(0,-22.25),Math.PI),
            ("Waiting ferry",new BotPoint(6,-27),Math.Atan2(-6.35,-19))})
        {
            walker.Walk(stop,approach:true);
            var at=BotPoint.At(body);var before=body.WallContactSequence;
            walker.Walk(new(at.X+Math.Sin(yaw),at.Z+Math.Cos(yaw)));var advanced=BotPoint.At(body);
            walker.Walk(at);
            if(Math.Abs(advanced.Distance(at)-1)>.003 || body.WallContactSequence!=before)
                throw new InvalidDataException($"{name} saved step changed.");
            var hullSight=new List<object>();
            foreach(var x in new[]{-.35-1.28,-.35+1.28})
            {
                var target=new BotPoint(x,-47.65);var distance=at.Distance(target);var eye=body.Y+1.33-body.StanceLowering;
                var hit=world.TracePulse(at.X,eye,at.Z,(x-at.X)/distance,(target.Z-at.Z)/distance,(5.4-eye)/distance,distance);
                // The canal is a blocking gameplay volume. Sight to the ferry
                // must clear the visible surface; retain the separate pulse contact.
                CheckVisualSegment(world,name,null,at.X,at.Z,eye,(x-at.X)/distance,(target.Z-at.Z)/distance,(5.4-eye)/distance,distance);
                hullSight.Add(new{x,z=target.Z,y=5.4,eye,distance,firstPulseContact=hit?.Distance});
            }
            saved.Add(new{name,stop,yaw,advanced,forwardMetres=Math.Round(advanced.Distance(at),4),hullSight});
        }
        walker.Walk(spawn,approach:true);
        return new{team,crouch,routes,rooms,gables,shore,hardware,saved,spawnError=Math.Round(BotPoint.At(body).Distance(spawn),4)};
    }

    private static object BotCircuit(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Ferry bot",team);body.Respawn(world);
        BotPoint[] path=[BotPoint.At(body),new(-22.337,-10.661),new(-22.5,-9),new(-20.75,0),new(-6.8,-6.3),
            new(-6.91,.62),new(-14.85,-17.85),new(-15.45,-23.83),new(-18.78,-23.15),new(-18.78,-28.04),
            new(-15.12,-26.68),new(-5.25,-20.9),new(-.75,-20.9),new(3.75,-20.9),new(0,-22.25),
            new(6,-27),new(13.507,-9.55),Hand,new(5.661,-4.914),new(8.5,8)];
        var legs=new List<object>();
        foreach(var goal in path.Skip(1).Concat(path.Reverse().Skip(1)))
        {
            var route=new BotRoute();var origin=BotPoint.At(body);
            for(var tick=0;;tick++)
            {
                if(tick>=7200)throw new InvalidDataException($"Ferry bot stalled before {goal}.");
                var now=TimeSpan.FromSeconds(tick/(double)Rate);
                if(tick%24==0 && route.NeedsPlan(now,goal))route.Plan(mesh,BotPoint.At(body),goal,new HashSet<int>(),now);
                route.Steer(body,mesh,now,null);body.Move(1d/Rate,world);
                if(!body.Grounded||!world.CanOccupy(body.X,body.Z))throw new InvalidDataException("Ferry bot lost footing.");
                if(!route.Arrived)continue;
                var error=BotPoint.At(body).Distance(goal);
                if(error>.81)throw new InvalidDataException($"Bot missed {goal}.");
                legs.Add(new{origin,goal,ticks=tick+1,error=Math.Round(error,4)});break;
            }
        }
        return new{team,legs};
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, string team, bool crouch, BotPoint[] dock)
    {
        var visitor = new Player("Ferry visitor", team);
        visitor.Respawn(world);
        var spawn = BotPoint.At(visitor);
        var ticks = 0;
        var maxError = 0d;

        void Walk(BotPoint target, bool flat = false, double? fixedYaw = null, bool backward = false, bool precise = false)
        {
            for (var step = 0; step < 2400; step++)
            {
                var current = BotPoint.At(visitor);
                var distance = current.Distance(target);
                var measuredStep = precise || fixedYaw.HasValue;
                if (distance <= (measuredStep ? .0005 : Tolerance))
                {
                    maxError = Math.Max(maxError, distance);
                    return;
                }
                var yaw = fixedYaw ?? Math.Atan2(target.X - current.X, target.Z - current.Z);
                var speed = measuredStep ? Math.Min(.35, distance * .6) : Math.Min(1, distance * 2);
                visitor.SetMovementInput(backward ? -speed : speed, 0, yaw, crouch, false);
                visitor.Move(1d / Rate, world);
                ticks++;
                if (!visitor.Grounded || visitor.Crouching != crouch || !world.CanOccupy(visitor.X, visitor.Z) ||
                    Math.Abs(visitor.Y - world.GroundHeight(visitor.X, visitor.Z)) > .01 || (flat && Math.Abs(visitor.Y) > .001))
                    throw new InvalidDataException($"{team} left the intended surface on the way to {target}.");
            }
            throw new InvalidDataException($"{team} ({(crouch ? "crouched" : "standing")}) stopped at {BotPoint.At(visitor)} before {target}.");
        }

        void Approach(BotPoint target)
        {
            var path = mesh.Plan(BotPoint.At(visitor), target, new HashSet<int>());
            if (path.Count == 0) throw new InvalidDataException($"No approach to {target}.");
            foreach (var cell in path) Walk(mesh.Point(cell));
            Walk(target);
        }

        object Inspect(string name, BotPoint pose, ArenaBlock body)
        {
            Approach(pose);
            var dx = body.X - visitor.X;
            var dz = body.Z - visitor.Z;
            var length = double.Hypot(dx, dz);
            dx /= length;
            dz /= length;
            var expected = Arena.PulseBlockEntry(visitor.X, visitor.Z, dx, dz, length, body);
            var contact = world.TracePulse(visitor.X, visitor.TorsoY, visitor.Z, dx, dz, 0, length);
            if (expected == null || contact == null || Math.Abs(contact.Value.Distance - expected.Value) > .001)
                throw new InvalidDataException($"The {name} is hidden at its signed stop.");
            var from = BotPoint.At(visitor);
            Walk(new(from.X + dx, from.Z + dz), flat: true);
            var step = from.Distance(BotPoint.At(visitor));
            if (Math.Abs(step - 1) > Tolerance) throw new InvalidDataException($"The {name} approach is blocked.");
            return new { name, x = pose.X, z = pose.Z, firstHitMetres = Math.Round(contact.Value.Distance, 3), forwardMetres = Math.Round(step, 3) };
        }

        var sector = world.Frontline ?? throw new InvalidDataException("Rime Ferry is missing its two-ramp landing.");
        var deck = sector.WalkSurfaces.Single(s => s.StartY == s.EndY);
        // The north edge meets the canal. The signed quay and farther ground line share the southern corridor.
        var west = new BotPoint(-5.25, -20.9);
        var east = new BotPoint(3.75, -20.9);
        var entry = team == "cyan" ? west : east;
        var exit = team == "cyan" ? east : west;
        Approach(entry);
        var crossings = new List<object>();
        foreach (var bypassZ in new[] { -22.25, -23.5 })
        {
            var start = ticks;
            Walk(new(deck.X, deck.Z));
            var peak = visitor.Y;
            if (Math.Abs(peak - 1.1) > .001) throw new InvalidDataException("The raised stop has lost its signed height.");
            Walk(exit);
            var over = ticks - start;
            Walk(new(exit.X, bypassZ), flat: true);
            Walk(new(entry.X, bypassZ), flat: true);
            Walk(entry, flat: true);
            crossings.Add(new { bypassZ, deckHeight = peak, crossingTicks = over, bypassTicks = ticks - start - over });
        }
        var outposts = new[]
        {
            Inspect("Brick lane receiver", new(5.661, -4.914), sector.Cover[1]),
            Inspect("Sluice lock machine stop", new(13.507, -9.55), sector.Cover[1]),
            Inspect("Dock nursery crew stop", new(-22.337, -10.661), sector.Cover[0]),
            Inspect("Dock nursery outpost", new(-24.433, -12.296), sector.Cover[0])
        };
        Approach(dock[0]);
        var dockStart = ticks;
        foreach (var point in dock.Skip(1)) Walk(point, flat: true);
        var outwardTicks = ticks - dockStart;
        foreach (var point in dock.Reverse().Skip(1)) Walk(point, flat: true);
        var returnTicks = ticks - dockStart - outwardTicks;
        Approach(spawn);
        const double bendYaw = 1.77092;
        var crew = new BotPoint(-22.337, -10.661);
        var bend = new BotPoint(-22.5, -9);
        var startDetour = ticks;
        Approach(crew);
        var crewStart = BotPoint.At(visitor);
        var crewTick = ticks;
        var contactsBefore = visitor.WallContactSequence;
        Walk(bend, flat: true, precise: true);
        visitor.SetMovementInput(0, 0, bendYaw, crouch, false);
        for (var i = 0; i < 12; i++)
        {
            visitor.Move(1d / Rate, world);
            ticks++;
        }
        var atBend = BotPoint.At(visitor);
        var bendTick = ticks;
        object[] Views() =>
        [
            Sight(world, visitor, "Nursery tray", sector.Cover[0], -.21 * sector.Cover[0].D, .65),
            Sight(world, visitor, "Ferry receiver bars", sector.Cover[1], 0, .735)
        ];
        var bendSight = Views();
        var (sin, cos) = Math.SinCos(bendYaw);
        Walk(new(atBend.X + sin, atBend.Z + cos), flat: true, fixedYaw: bendYaw);
        var advanced = BotPoint.At(visitor);
        var advanceTick = ticks;
        var stepSight = Views();
        Walk(atBend, flat: true, fixedYaw: bendYaw, backward: true);
        var returned = BotPoint.At(visitor);
        var backTick = ticks;
        var advance = atBend.Distance(advanced);
        var retreat = advanced.Distance(returned);
        if (Math.Abs(advance - 1) > .0011 || Math.Abs(retreat - 1) > .0011 ||
            atBend.Distance(bend) > .001 || returned.Distance(bend) > .0011 || visitor.Yaw != bendYaw)
            throw new InvalidDataException($"{team} failed the signed step: outbound {advance:F5}, back {retreat:F5}, bend error {returned.Distance(bend):F5}, yaw {visitor.Yaw:F5}, start {atBend}.");
        Walk(crew, flat: true, precise: true);
        var crewReturn = BotPoint.At(visitor);
        var crewReturnTick = ticks;
        var wallContacts = visitor.WallContactSequence - contactsBefore;
        if (wallContacts != 0) throw new InvalidDataException($"{team} contacted a wall between Winter ferry and Both banks.");
        Approach(spawn);
        var bothBanks = new { crew, bend, yaw = bendYaw, crewStart, atBend, advanced, returned, crewReturn,
            forwardMetres = Math.Round(advance, 4), backwardMetres = Math.Round(retreat, 4), wallContacts,
            crewApproachTicks = crewTick - startDetour, directWalkTicks = bendTick - crewTick,
            forwardTicks = advanceTick - bendTick, backwardTicks = backTick - advanceTick,
            crewReturnTicks = crewReturnTick - backTick, spawnReturnTicks = ticks - crewReturnTick,
            bendSight, stepSight };
        return new { team, crouch, spawn, crossings, outposts, signedDockWaypoints = dock.Length, bothBanks,
            outwardTicks, returnTicks, totalTicks = ticks, largestArrivalErrorMetres = Math.Round(maxError, 4),
            spawnReturnErrorMetres = Math.Round(BotPoint.At(visitor).Distance(spawn), 4) };
    }

    private static void CheckVisualSegment(WorldDefinition world,string name,ArenaBlock? body,double x,double z,
        double eyeY,double dx,double dz,double slope,double toFace)
    {
        foreach (var block in world.Blocks)
        {
            if (block == body) continue;
            double entry = 0, exit = toFace;
            if (Arena.ClipToAxis(x, dx, block.X - block.W / 2, block.X + block.W / 2, ref entry, ref exit) &&
                Arena.ClipToAxis(z, dz, block.Z - block.D / 2, block.Z + block.D / 2, ref entry, ref exit) &&
                Arena.ClipToAxis(eyeY, slope, 0, block.H, ref entry, ref exit))
                throw new InvalidDataException($"{name} hidden by solid at ({block.X},{block.Z}) from ({x},{z}).");
        }
        foreach (var surface in world.WalkSurfaces)
        {
            double entry = 0, exit = toFace;
            if (!Arena.ClipToAxis(x, dx, surface.X - surface.Width / 2, surface.X + surface.Width / 2, ref entry, ref exit) ||
                !Arena.ClipToAxis(z, dz, surface.Z - surface.Depth / 2, surface.Z + surface.Depth / 2, ref entry, ref exit))
                continue;
            double Clearance(double t) => eyeY + t * slope - surface.HeightAt(x + t * dx, z + t * dz);
            if (Math.Min(Clearance(entry), Clearance(exit)) <= 0)
                throw new InvalidDataException($"{name} hidden by a walking surface from ({x},{z}).");
        }
    }

    private static object Sight(WorldDefinition world, Player viewer, string name, ArenaBlock body,
        double targetZOffset, double heightFraction, double targetXOffset=0)
    {
        var x = viewer.X;
        var z = viewer.Z;
        var eyeY = viewer.Y + 1.33 - viewer.StanceLowering;
        var targetZ = body.Z + targetZOffset;
        var targetY = body.H * heightFraction;
        var targetX = body.X+targetXOffset;
        var distance = double.Hypot(targetX - x, targetZ - z);
        var dx = (targetX - x) / distance;
        var dz = (targetZ - z) / distance;
        var slope = (targetY - eyeY) / distance;
        var toFace = Arena.PulseBlockEntry(x, z, dx, dz, distance, body)
            ?? throw new InvalidDataException($"Sight missed the {name} footprint.");
        CheckVisualSegment(world,name,body,x,z,eyeY,dx,dz,slope,toFace);
        var headingOffset = Math.IEEERemainder(Math.Atan2(dx, dz) - viewer.Yaw, 2 * Math.PI);
        if (Math.Abs(headingOffset) >= Math.Atan(400d / 562.5))
            throw new InvalidDataException($"{name} leaves the normal 800 by 450 view at the signed heading.");
        var pulse = world.TracePulse(x, eyeY, z, dx, dz, slope, distance);
        var firstPulseBlock = pulse is { } impact ? world.Blocks.FirstOrDefault(block =>
            Arena.PulseBlockEntry(x, z, dx, dz, distance, block) is { } entry &&
            Math.Abs(entry - impact.Distance) < .001) : null;
        return new { name, eyeY, targetX, targetZ, targetY, firstVisibleSolidMetres = Math.Round(toFace, 4),
            horizontalOffsetRad = Math.Round(headingOffset, 4), insideDoubleZoom = Math.Abs(headingOffset) < Math.Atan(400d / 1125),
            firstPulseContactMetres = pulse is { } hit ? Math.Round(hit.Distance, 4) : (double?)null, firstPulseBlock };
    }
}
