using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class SwitchyardReturn
{
    private static readonly BotPoint Cab = new(-3.264,-4.577), Interlock = new(.04,-4.94), Lock = new(1.414,4.202);
    private static readonly BotPoint[] RailItinerary =
        [Cab, new(-13,-12), new(-13,12), Interlock, new(13,-12), new(13,12), Lock];
    private static double Round(double value) => Math.Round(value,4);

    private static string BrassReference(string publication)
    {
        foreach (var start in new[]{Directory.GetCurrentDirectory(),Path.GetFullPath(publication)})
            for (var dir = new DirectoryInfo(start); dir != null; dir = dir.Parent)
            {
                var path=Path.Combine(dir.FullName,"game","verification","arda-worlds","brass","races.json");
                if (File.Exists(path)) return path;
            }
        throw new FileNotFoundException("Run from the ARDA checkout with the signed Brass race archive.");
    }

    internal static async Task Write(string publication, string output, bool sheltered=false)
    {
        static string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
        var server = Hash(Path.Combine(publication,"PrismYard.Server.dll"));
        if (server != Hash(typeof(Player).Assembly.Location)) throw new InvalidDataException("Load the selected publication's server DLL.");
        var web = Path.Combine(publication,"wwwroot");
        var world = new WorldCatalog(web).Get("depot");
        var mesh = await BotNavigationMesh.Load(world);
        var archive = BrassReference(publication);
        using var historical = JsonDocument.Parse(File.ReadAllBytes(archive));
        var reference = historical.RootElement.GetProperty("candidate").GetProperty("sectors").EnumerateArray()
            .Single(s => s.GetProperty("name").GetString()=="Switchyard");
        var measured = OpeningRaces.SwitchyardReturnRaces(world);
        var summary = measured.GetProperty("summary");
        int matched=0;
        if(sheltered)
        {
            if(summary.GetProperty("cyanFirstEntries").GetInt32()!=64 || summary.GetProperty("amberFirstEntries").GetInt32()!=64 ||
                summary.GetProperty("tiedEntries").GetInt32()!=0)
                throw new InvalidDataException("Sheltered starts require 64 deck entries first on each team.");
            var sides=measured.GetProperty("sides");var oldSides=reference.GetProperty("sides");
            for(int team=0;team<2;team++)
                for(int slot=0;slot<8;slot++)
                {
                    var seat=sides[team].GetProperty("seats")[slot];
                    if(seat.GetProperty("opponentsWithSight").GetInt32()!=0)
                        throw new InvalidDataException($"Sheltered {team}/{slot+1} starts exposed.");
                    if(slot is >0 and <7 && !JsonElement.DeepEquals(seat,oldSides[team].GetProperty("seats")[slot]))
                        throw new InvalidDataException($"Unmoved seat {team}/{slot+1} changed its deck run.");
                }
            for(int leg=0;leg<2;leg++)
            {
                var current=measured.GetProperty("legs")[leg];
                var old=reference.GetProperty("legs")[leg].GetProperty("contactTicksByStartingSeat");
                if(current.GetProperty("spawnContacts").GetInt32()!=0)throw new InvalidDataException("An opening is still exposed.");
                var matrix=current.GetProperty("contactTicksByStartingSeat");
                for(int c=1;c<7;c++)for(int a=1;a<7;a++)
                {
                    if(!JsonElement.DeepEquals(matrix[c][a],old[c][a]))throw new InvalidDataException($"Unchanged seats {c+1}/{a+1} changed contact.");
                    matched++;
                }
            }
        }
        else
        {
            foreach (var field in new[] {"legs","sides","summary"})
                if (!JsonElement.DeepEquals(measured.GetProperty(field),reference.GetProperty(field)))
                    throw new InvalidDataException($"Published Switchyard {field} differ from the Brass reference.");
            matched=128;
        }
        var starts=measured.GetProperty("legs")[0].GetProperty("contactTicksByStartingSeat");
        var visibleStarts=from cyan in Enumerable.Range(0,8) from amber in Enumerable.Range(0,8)
            where starts[cyan][amber].ValueKind==JsonValueKind.Number && starts[cyan][amber].GetInt32()==0
            select new {cyan=cyan+1,amber=amber+1};
        var races = new { referenceSha256=Hash(archive), contactTicksMatched=matched, visibleStarts, summary,
            legs=measured.GetProperty("legs"), sides=measured.GetProperty("sides") };
        var rails = new List<object>();
        var trips = new List<object>();
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true})
            {
                trips.Add(Trip(world,mesh,team,crouch));
                rails.AddRange(RailTrips(world,mesh,team,crouch,sheltered));
            }
            bots.Add(BotTurns(world,mesh,team));
        }
        var safetyPanels = new List<object>();
        foreach (var index in new[]{6,7})
        {
            var panel=world.Frontline!.Cover[index];
            var west=panel.X-panel.W/2;
            var east=panel.X+panel.W/2;
            var projection=east-(-.825);
            if (Math.Abs(west+1.575)>.00001 || Math.Abs(projection-.20)>.00001)
                throw new InvalidDataException($"Rail-side cabinet {index} shifted.");
            safetyPanels.Add(new {index,panel,west,east,railwardExtension=Round(projection),
                centreClearance=Round(-east-Arena.PlayerRadius),offsetClearance=Round(-.12-east-Arena.PlayerRadius)});
        }
        var report = new { world=world.Key, revision=world.MapRevision, serverSha256=server,tickRate=60,
            railsPerStance=34, safetyPanels, rails, trips, bots, races };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Switchyard: four native team/stance circuits and two released bot turn circuits passed.");
    }

    private static IEnumerable<object> RailTrips(WorldDefinition world,BotNavigationMesh mesh,string team,bool crouch,bool sheltered)
    {
        var dir = team=="cyan" ? 1 : -1;
        for (var slot=0;slot<8;slot++)
        foreach (var side in new[]{-1,1,0})
        {
            if (side==0 && slot!=7) continue;
            var body=new Player("Rail visitor",team,slot:slot);
            body.Respawn(world);
            var walker=new PublishedRouteWalker(world,mesh,body,crouch);
            var start=BotPoint.At(body);
            var end=new BotPoint(13*side,(side==0 ? 13 : 12)*dir);
            var entry=new BotPoint(13*side,-12*dir);
            var turns=new List<BotPoint>();
            if (side!=0)
            {
                var cells=mesh.Plan(start,entry,new HashSet<int>());
                if(cells.Count==0) throw new InvalidDataException("Missing outer rail approach.");
                foreach (var cell in cells)
                {
                    var point=CoalclayTurn.ClearanceTarget(world,mesh,BotPoint.At(body),mesh.Point(cell));
                    if (Math.Abs(world.GroundHeight(point.X,point.Z))>.001) throw new InvalidDataException("Outer rail approach left level ground.");
                    walker.Walk(point);
                    turns.Add(point);
                }
                walker.Walk(entry);
                turns.Add(entry);
            }
            else if(sheltered)
            {
                // The seat joins the historical centre rail at its signed end.
                // Test the uninterrupted original 26 m segment in both directions.
                var centreEnd=new BotPoint(0,-13*dir);
                walker.Walk(centreEnd);
                turns.Add(centreEnd);
            }
            walker.Walk(end);
            var far = BotPoint.At(body);
            foreach (var point in turns.AsEnumerable().Reverse()) walker.Walk(point);
            walker.Walk(start);
            yield return new {team,slot=slot+1,crouch,rail=side<0 ? "west" : side>0 ? "east" : "centre",start,
                far,farError=Round(far.Distance(end)),returnError=Round(BotPoint.At(body).Distance(start)),walker.Ticks};
        }
    }

    private static object Trip(WorldDefinition world,BotNavigationMesh mesh,string team,bool crouch)
    {
        var player = new Player("Switchyard walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Evacuation cab",new(-3.129,-7.828),cover[0]),
            walker.Inspect("Last tram",Cab,cover[0]),
            walker.Inspect("Tram interlock",Interlock,cover[7]),
            walker.Inspect("Machine outpost",new(10.547,7.625),cover[1]),
            walker.Inspect("Rail lock",Lock,cover[1]) };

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
        BothWays("Cab to interlock and rail lock",Cab,new(-3.264,-4.5),new(.04,-4.5),Interlock,
            new(0,-3.5),new(0,3.8),Lock);
        BothWays("Centre track",new(0,-13),new(0,13));
        BothWays("Offset centre track",new(-.12,-13),new(-.12,13));
        foreach (var reverse in new[]{false,true})
        {
            var path = reverse ? RailItinerary.Reverse().ToArray() : RailItinerary;
            walker.Walk(path[0],approach:true);
            var startTicks=walker.Ticks;
            var startMetres=walker.Metres;
            for (var i=1;i<path.Length;i++)
            {
                var onOuterRail=Math.Abs(path[i].X)==13 && path[i].X==path[i-1].X;
                walker.Walk(path[i],approach:!onOuterRail);
            }
            routes.Add(new {name="Cab and both outer rails via the interlock to the siding lock",reverse,
                start=path[0],end=path[^1],stops=path.Length,metres=Round(walker.Metres-startMetres),ticks=walker.Ticks-startTicks});
        }
        var crossings = new List<object>();
        foreach (var x in new[]{-3d,-4.3,0})
        foreach (var reverse in new[]{false,true})
        {
            var heights = new[]{(-4.5,0d),(-3.25,0),(-2.25,.4),(0,.8),(2.25,.4),(3.25,0),(6.5,0)};
            if(reverse) Array.Reverse(heights);
            walker.Walk(new(x,heights[0].Item1),approach:true);
            var trace = new List<object>();
            foreach (var (z,deckHeight) in heights)
            {
                walker.Walk(new(x,z));
                if (Math.Abs(player.Y-(x==-3 ? deckHeight : 0))>.002) throw new InvalidDataException($"Crossing height changed at {x}, {z}.");
                trace.Add(new {z,height=Round(player.Y)});
            }
            crossings.Add(new {x,reverse,trace});
        }
        var sight = new List<object>();
        void Sight(string name, BotPoint a, BotPoint b, ArenaBlock? expectedBlock,double slope=0)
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
                var hit = world.TracePulse(player.X,player.TorsoY,player.Z,dx,dz,slope,length);
                if (expectedBlock == null || (slope == 0 && player.TorsoY>expectedBlock.H) ? hit.HasValue :
                    hit == null || Arena.PulseBlockEntry(player.X,player.Z,dx,dz,length,expectedBlock) is not {} face ||
                    Math.Abs(hit.Value.Distance-face) > .002)
                    throw new InvalidDataException($"Sight changed on {name}, reversed: {reverse}.");
                sight.Add(new { name, start, end, metres = Round(length), torsoY = Round(player.TorsoY),slope,
                    hitMetres = hit.HasValue ? Round(hit.Value.Distance) : (double?)null });
            }
        }
        Sight("Level along both ramps",new(-3,-4.5),new(-3,6.5),null);
        // The raised standing torso clears the interlock; the raised crouched
        // torso and both ground-side returning rays are below its 1.85 m top.
        Sight("From the deck across the interlock",new(-3,-1),new(.2,-1),cover[7]);
        Sight("Centre track",new(0,-13),new(0,13),null);
        Sight("Offset track",new(-.12,-13),new(-.12,13),null);
        Sight("Across the siding lock",new(6,2.95),new(6,7.4),cover[1]);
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
            View("Transfer clock",Lock,new(10,14.45),Math.Atan2(-12,-14.45)),
            View("Taped lens",Cab,new(-5.8,-2.5),1.39),
            View("Raised signal",Lock,new(1.3,-13.75),-.17) };
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,crossings,sight,views,walker.Replans,
            totalTicks=walker.Ticks,totalMetres=Round(walker.Metres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Switchyard bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        foreach(var goal in RailItinerary.Concat(RailItinerary.Reverse().Skip(1)))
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

internal static partial class OpeningRaces
{
    // Reuse the original deterministic racer and swapped quarter-deck marks.
    internal static JsonElement SwitchyardReturnRaces(WorldDefinition world) =>
        JsonSerializer.SerializeToElement(MeasureSector(world,"Switchyard"),new JsonSerializerOptions(JsonSerializerDefaults.Web));
}
