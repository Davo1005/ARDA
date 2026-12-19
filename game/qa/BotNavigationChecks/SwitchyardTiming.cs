using System.Diagnostics;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.Loader;
using System.Text.Json;
using System.Text.Json.Nodes;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    // The two releases have different engine binaries. Bind each replay, including
    // its navigator cache and native rooms, to the assembly from that publication.
    private sealed class TimingEdition(string folder, string worldKey, string name) : IDisposable
    {
        private readonly AssemblyLoadContext context = new(name + " timing", isCollectible: true);
        private MethodInfo? capture;

        internal JsonElement Run(int[][] picks)
        {
            if (capture is null)
            {
                var server = Path.GetFullPath(Path.Combine(folder, "PrismYard.Server.dll"));
                context.LoadFromAssemblyPath(server);
                var runner = context.LoadFromAssemblyPath(typeof(OpeningRaces).Assembly.Location);
                capture = runner.GetType(nameof(OpeningRaces), throwOnError: true)!
                    .GetMethod(nameof(CaptureContactTiming), BindingFlags.Static | BindingFlags.NonPublic)!;
            }
            var json = (string)capture.Invoke(null, [folder, worldKey, name, picks])!;
            return JsonSerializer.Deserialize<JsonElement>(json);
        }

        public void Dispose() => context.Unload();
    }

    private static bool TraceBothLeads(string worldKey) => worldKey is "harbor" or "rio-de-janeiro" or "opal-viaduct";

    internal static void WriteContactTiming(string worldKey, string beforeFolder, string afterFolder, string output)
    {
        var (name, expectedEarlier) = worldKey switch {
            "depot" => ("Switchyard", 12),
            "tokyo" => ("Coil Market", 4),
            "harbor" => ("Breakwater", (int?)null),
            "rio-de-janeiro" => ("Resonance", (int?)null),
            "opal-viaduct" => ("Opal Viaduct", (int?)null),
            "stockholm" => ("Rime Ferry", (int?)null),
            _ => throw new ArgumentOutOfRangeException(nameof(worldKey))
        };
        using var original = new TimingEdition(beforeFolder, worldKey, name);
        using var revised = new TimingEdition(afterFolder, worldKey, name);
        var oldRace = original.Run([]);
        var newRace = revised.Run([]);
        var selected = new List<int[]>();
        int earlier = 0, equal = 0, later = 0;
        for (int mark = 0; mark < 2; mark++)
        for (int c = 0; c < 8; c++)
        for (int a = 0; a < 8; a++)
        {
            int? Read(JsonElement race) => race.GetProperty("legs")[mark].GetProperty("contactTicksByStartingSeat")[c][a].Deserialize<int?>();
            var oldTick = Read(oldRace);
            var newTick = Read(newRace);
            var advanced = newTick.HasValue && (!oldTick.HasValue || newTick < oldTick);
            if (oldTick == newTick) equal++;
            else if (advanced) earlier++;
            else later++;
            if (advanced || (TraceBothLeads(worldKey) && c == 0 && a == 0) ||
                (worldKey == "stockholm" && (c == 6 || a == 4)))
                selected.Add([c + 1, a + 1, mark, oldTick ?? -1, newTick ?? -1]);
        }
        if (expectedEarlier.HasValue && earlier != expectedEarlier) throw new InvalidDataException($"Expected {expectedEarlier} earlier {name} encounters, found {earlier}.");
        var before = original.Run(selected.ToArray());
        var after = revised.Run(selected.ToArray());
        var pairs = selected.Select((s, i) =>
        {
            var oldTrace = before.GetProperty("traces")[i];
            var newTrace = after.GetProperty("traces")[i];
            if ((oldTrace.GetProperty("firstTick").Deserialize<int?>() ?? -1) != s[3] ||
                (newTrace.GetProperty("firstTick").Deserialize<int?>() ?? -1) != s[4])
                throw new InvalidDataException("Independent first-window trace differs from the full deck race.");
            return new { cyanSeat=s[0], amberSeat=s[1], cyanMark=s[2]==0?"A":"B", earlierByTicks=s[3]<0 || s[4]<0 ? (int?)null : s[3]-s[4],
                before=oldTrace, after=newTrace };
        }).ToArray();
        var report = new {
            world=worldKey, name, tickRate=Rate, evaluated=128, earlier, equal, later,
            method="Each release uses its own DLL and world. Recompute all paired opening races and trace the earlier pairs with the same standing Racer and aimed reciprocal torso/pulse checks. First windows include their first and last visible ticks. A censored window is still open at the last sample. Six-second totals use ticks 0 through 359. Race tracks continue until both arrivals and at least tick 359.",
            shelterMethod="Branch from the moving defender at the first racing contact. Keep the opponent fixed. Select the native CoverNear grid point within 6 m and physically steer toward it. FirstScreenedTicks counts movement ticks until the aimed torso line and pulse are blocked. Coordinates and distances are metres. A block index is zero based in the release block list.",
            botMethod="One separate classic duel per distinct seat pair, using the corresponding default-model bot seats. The QA fixture fills a two-bot room and starts a normal series. Production GameRoom.Tick moves, selects targets and fires on a controlled 60 Hz clock until the first round ends or 90 seconds elapse. Shots are actual pulse-sequence increments and impacts are server device events. Bots choose their own goals. The two deck marks are race instructions and have no separate bot-room equivalent.",
            before=before.GetProperty("release"), after=after.GetProperty("release"), pairs,
            botDuels=new {before=before.GetProperty("duels"),after=after.GetProperty("duels")}
        };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        var format = new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented=true, NewLine="\n" };
        var receipt = JsonSerializer.SerializeToNode(report,format)!.AsObject();
        if (TraceBothLeads(worldKey) || worldKey == "stockholm")
        {
            var focal = worldKey == "stockholm" ? "Include every cyan 7 or amber 5 pairing" : "Include cyan 1 and amber 1";
            receipt["selection"] = focal + " on both marks and every pairing whose first contact became earlier. A negative earlierByTicks denotes a delay. A null firstTick means neither side had aimed contact by both deck arrivals.";
            receipt["deckControl"] = new JsonObject {
                ["before"] = DeckControl(oldRace), ["after"] = DeckControl(newRace)
            };
            receipt[worldKey == "stockholm" ? "cyan7Amber5SixSeconds" : "leadSixSeconds"] = new JsonObject {
                ["method"]="Eight additional paired walks per release. Preserve the navigator's analog steering inputs in the assigned stance and sample actual body-height sight and aimed pulse independently in both directions on ticks 0 through 359.",
                ["before"]=before.GetProperty("leadStances").Deserialize<JsonNode>(),
                ["after"]=after.GetProperty("leadStances").Deserialize<JsonNode>()
            };
        }
        if (worldKey is "rio-de-janeiro" or "opal-viaduct" or "stockholm")
        {
            var changed = new JsonArray();
            for (int side=0; side<2; side++)
            for (int seat=0; seat<8; seat++)
            foreach (var mark in new[]{"A","B"})
            {
                var team = oldRace.GetProperty("sides")[side];
                var key = "mark"+mark+"DeckTicks";
                var oldTick = team.GetProperty("seats")[seat].GetProperty(key).GetInt32();
                var newTick = newRace.GetProperty("sides")[side].GetProperty("seats")[seat].GetProperty(key).GetInt32();
                if(oldTick!=newTick) changed.Add(new JsonObject { ["team"]=team.GetProperty("team").GetString(),
                    ["seat"]=seat+1, ["mark"]=mark, ["beforeTick"]=oldTick, ["afterTick"]=newTick });
            }
            receipt["deckArrivals"] = new JsonObject { ["tested"]=32, ["unchanged"]=32-changed.Count, ["changed"]=changed };
        }
        File.WriteAllText(output, receipt.ToJsonString(format)+"\n");
        Console.WriteLine($"{name}: {earlier} earlier contacts, {equal} unchanged, {later} later in 128 races.");
    }

    private static JsonNode DeckControl(JsonElement race)
    {
        var legs=race.GetProperty("legs").EnumerateArray().ToArray();
        return new JsonObject { ["cyanFirst"]=legs.Sum(l=>l.GetProperty("cyanFirst").GetInt32()),
            ["amberFirst"]=legs.Sum(l=>l.GetProperty("amberFirst").GetInt32()), ["tied"]=legs.Sum(l=>l.GetProperty("tied").GetInt32()) };
    }

    private static string CaptureContactTiming(string folder, string worldKey, string name, int[][] picks)
    {
        var web = Path.Combine(folder, "wwwroot");
        var world = new WorldCatalog(web).Get(worldKey);
        var server = Hash(typeof(Player).Assembly.Location);
        if (server != Hash(Path.Combine(folder, "PrismYard.Server.dll"))) throw new InvalidDataException("Wrong server DLL.");
        var json = new JsonSerializerOptions(JsonSerializerDefaults.Web);
        if (picks.Length == 0) return JsonSerializer.Serialize(MeasureSector(world, name), json);
        var mesh = BotNavigationMesh.Load(world).GetAwaiter().GetResult();
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        var layout = Hash(Path.Combine(web, "assets/frontlines.json"));
        var firstSeat = world.Spawn("cyan", 0);
        var opposite = world.Spawn("amber",0);
        var movedCyan = world.Spawn("cyan",6);
        var movedAmber = world.Spawn("amber",4);
        object release = worldKey=="stockholm"
            ? new {world.MapRevision, serverSha256=server,layoutSha256=layout,mapSha256=Hash(Path.Combine(web,"assets","maps",worldKey+".json")),
                cyanSeat7XZ=new[]{movedCyan.X,movedCyan.Z},amberSeat5XZ=new[]{movedAmber.X,movedAmber.Z}}
            : TraceBothLeads(worldKey)
            ? new {world.MapRevision, serverSha256=server, layoutSha256=layout, mapSha256=Hash(Path.Combine(web,"assets","maps",worldKey+".json")),
                cyanSeat1XZ=new[]{firstSeat.X,firstSeat.Z}, amberSeat1XZ=new[]{opposite.X,opposite.Z}}
            : worldKey == "depot"
            ? new { world.MapRevision, serverSha256=server, layoutSha256=layout, boardingX=firstSeat.X }
            : new { world.MapRevision, serverSha256=server, layoutSha256=layout,
                mapSha256=Hash(Path.Combine(web,"assets","maps",worldKey+".json")), cyanSeat1XZ=new[]{firstSeat.X,firstSeat.Z} };
        var traces = picks.Select(s => TimingTrace(world, mesh, deck, s[0], s[1], s[2]==0)).ToArray();
        var duels = picks.Select(s => (c:s[0], a:s[1])).Distinct().Select(seats => TimingDuel(world, mesh, seats.c, seats.a)).ToArray();
        if(TraceBothLeads(worldKey) || worldKey == "stockholm")
        {
            var (cyanSlot,amberSlot) = worldKey == "stockholm" ? (6,4) : (0,0);
            var leadStances=from markA in new[]{true,false} from cyanLow in new[]{false,true} from amberLow in new[]{false,true}
                select PairSixSeconds(world,mesh,deck,cyanSlot,amberSlot,markA,cyanLow,amberLow);
            return JsonSerializer.Serialize(new {release,traces,duels,leadStances},json);
        }
        return JsonSerializer.Serialize(new {release, traces, duels}, json);
    }

    private static double[] TimingPoint(Player p) => [Math.Round(p.X,4), Math.Round(p.Z,4)];

    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="forward")] private static extern ref double TimingForward(Player p);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="strafe")] private static extern ref double TimingStrafe(Player p);

    private static object PairSixSeconds(WorldDefinition world, BotNavigationMesh mesh, WalkSurface deck,
        int cyanSlot, int amberSlot, bool cyanAtA, bool cyanLow, bool amberLow)
    {
        Player[] bodies=[new("Cyan observer","cyan",slot:cyanSlot), new("Amber observer","amber",slot:amberSlot)];
        BotRoute[] routes=[new(),new()];
        bool[] crouched=[cyanLow,amberLow];
        BotPoint[] marks=new BotPoint[2];
        for(int i=0;i<bodies.Length;i++)
        {
            var body=bodies[i];
            body.Respawn(world);
            body.SetMovementInput(0,0,body.Yaw,crouched[i],false);
            var offset=((i==0)==cyanAtA) ? -.25 : .25;
            marks[i]=new(deck.X+(deck.Axis=="x"?deck.Width*offset:0),deck.Z+(deck.Axis=="z"?deck.Depth*offset:0));
        }
        bool Sees(Player from, Player to)
        {
            from.SetMovementInput(0,0,Math.Atan2(to.X-from.X,to.Z-from.Z),from.Crouching,false);
            return mesh.Visible(BotPoint.At(from),BotPoint.At(to),from.TorsoY,to.TorsoY) && world.PulseReaches(from,to);
        }
        var flags=new List<int>(6*Rate);
        for(int tick=0;tick<6*Rate;tick++)
        {
            if(tick>0)
                for(int i=0;i<bodies.Length;i++)
                {
                    var body=bodies[i]; var route=routes[i]; var now=TimeSpan.FromSeconds((tick-1d)/Rate);
                    if(route.NeedsPlan(now,marks[i])) route.Plan(mesh,BotPoint.At(body),marks[i],EmptyLane,now);
                    if(route.Cells.Count==0) throw new InvalidDataException("Lead seat has no route to its mark.");
                    route.Steer(body,mesh,now,null);
                    body.SetMovementInput(TimingForward(body),TimingStrafe(body),body.Yaw,crouched[i],false);
                    body.Move(1d/Rate,world);
                    if(!body.Grounded || !world.CanOccupy(body.X,body.Z) || body.Crouching!=crouched[i])
                        throw new InvalidDataException("Invalid footing or stance in the six-second lead walk.");
                }
            flags.Add((Sees(bodies[0],bodies[1])?1:0) | (Sees(bodies[1],bodies[0])?2:0));
        }
        return new {cyanMark=cyanAtA?"A":"B",cyanCrouched=cyanLow,amberCrouched=amberLow,
            cyanToAmber=TimingWindow(flags,1), amberToCyan=TimingWindow(flags,2), mutual=TimingWindow(flags,3)};
    }

    private static object? TimingWindow(List<int> flags,int mask)
    {
        var start=flags.FindIndex(x=>(x&mask)==mask);
        if(start<0) return null;
        var end=flags.FindIndex(start,x=>(x&mask)!=mask);
        var last=end<0?flags.Count-1:end-1;
        return new {firstTick=start,lastTick=last,ticks=last-start+1,censored=end<0,
            firstSixSecondsTicks=flags.Take(6*Rate).Count(x=>(x&mask)==mask)};
    }

    private static object TimingTrace(WorldDefinition world, BotNavigationMesh mesh, WalkSurface deck, int c, int a, bool cyanAtA)
    {
        Racer Create(bool cyan) => new(world, deck, cyan?"cyan":"amber", (cyan?c:a)-1, cyan==cyanAtA);
        var cyan = Create(true);
        var amber = Create(false);
        var flags = new List<int>();
        int first = -1;
        object? contact = null;
        for (int t=0; t<=90*Rate; t++)
        {
            if (t>0) { cyan.Move(world,mesh,deck,t); amber.Move(world,mesh,deck,t); }
            var bits=(Sight(world,mesh,cyan.Body,amber.Body)?1:0) | (Sight(world,mesh,amber.Body,cyan.Body)?2:0);
            flags.Add(bits);
            if (bits!=0 && first<0)
            {
                first=t;
                object? Shelter(bool forCyan)
                {
                    var branch=Create(forCyan);
                    for (var k=1; k<=t; k++) branch.Move(world,mesh,deck,k);
                    return TimingShelter(world,mesh,branch.Body,forCyan?amber.Body:cyan.Body);
                }
                contact=new {cyanXZ=TimingPoint(cyan.Body),amberXZ=TimingPoint(amber.Body),
                    rangeMetres=Math.Round(BotPoint.At(cyan.Body).Distance(BotPoint.At(amber.Body)),4),
                    cyanShelter=Shelter(true), amberShelter=Shelter(false)};
            }
            if(t>=6*Rate-1 && cyan.Entered.HasValue && amber.Entered.HasValue) break;
        }
        if(cyan.Entered is null || amber.Entered is null) throw new InvalidDataException("Unfinished timing trace.");
        int? raceFirst = first>=0 && first<=Math.Max(cyan.Entered.Value,amber.Entered.Value) ? first : null;
        return new {firstTick=raceFirst,endTick=flags.Count-1,cyanEntry=cyan.Entered,amberEntry=amber.Entered,
            cyanToAmber=TimingWindow(flags,1),amberToCyan=TimingWindow(flags,2),mutual=TimingWindow(flags,3),contact};
    }

    private static object? TimingShelter(WorldDefinition world,BotNavigationMesh mesh,Player walker,Player enemy)
    {
        var start=BotPoint.At(walker);
        if (mesh.CoverNear(start,BotPoint.At(enemy),enemy.TorsoY,walker.TorsoHeight) is not { } goal) return null;
        var route=new BotRoute();
        int? screened=null,arrived=null;
        var metres=0d;
        for(var step=1;step<=10*Rate;step++)
        {
            var now=TimeSpan.FromSeconds((step-1d)/Rate);
            var from=BotPoint.At(walker);
            if(route.NeedsPlan(now,goal)) route.Plan(mesh,from,goal,EmptyLane,now);
            if(route.Cells.Count==0) throw new InvalidDataException("Shelter has no ground route.");
            route.Steer(walker,mesh,now,null);
            if (route.Arrived)
                walker.SetInput(Math.Min(1,from.Distance(goal)),0,Math.Atan2(goal.X-from.X,goal.Z-from.Z));
            walker.Move(1d/Rate,world);
            var current=BotPoint.At(walker);
            if(!walker.Grounded || !world.CanOccupy(current.X,current.Z)) throw new InvalidDataException("Invalid shelter footing.");
            metres+=from.Distance(current);
            enemy.SetInput(0,0,Math.Atan2(walker.X-enemy.X,walker.Z-enemy.Z));
            if(!mesh.Visible(BotPoint.At(enemy),current,enemy.TorsoY,walker.TorsoY) && !world.PulseReaches(enemy,walker))
                screened??=step;
            if(current.Distance(goal)<.002) {arrived=step;break;}
        }
        var end=BotPoint.At(walker);
        var dx=walker.X-enemy.X; var dz=walker.Z-enemy.Z;
        var range=end.Distance(BotPoint.At(enemy));
        var hit=world.TracePulse(enemy.X,enemy.TorsoY,enemy.Z,dx/range,dz/range,(walker.TorsoY-enemy.TorsoY)/range,range);
        var hitBlocks=new List<int>();
        if(hit.HasValue)
        {
            for(var index=0;index<world.Blocks.Count;index++)
                if(Arena.PulseBlockEntry(enemy.X,enemy.Z,dx/range,dz/range,range,world.Blocks[index]) is double entry &&
                    Math.Abs(entry-hit.Value.Distance)<.001) hitBlocks.Add(index);
        }
        if(arrived is null || screened is null || hit is null || world.PulseReaches(enemy,walker))
            throw new InvalidDataException("Selected cover failed its grounded walk or final torso and pulse checks.");
        return new {goalXZ=new[]{Math.Round(goal.X,4),Math.Round(goal.Z,4)}, straightMetres=Math.Round(start.Distance(goal),4),
            walkedMetres=Math.Round(metres,4),firstScreenedTicks=screened,arrivalTicks=arrived,endXZ=TimingPoint(walker),
            finalRayBlocked=hit.HasValue,blockingSolids=hitBlocks.Select(i=>new {index=i,geometry=world.Blocks[i]}).ToArray()};
    }

    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="clock")] private static extern ref Stopwatch TimingClock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="_elapsed")] private static extern ref long TimingElapsed(Stopwatch clock);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="players")] private static extern ref List<Player> TimingPlayers(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="consoleBots")] private static extern ref HashSet<Player> TimingBots(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="phase")] private static extern ref string TimingPhase(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="recentImpacts")] private static extern ref Queue<(TimeSpan,object)> TimingImpacts(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Method, Name="ResetSeries")] private static extern void StartTimingSeries(GameRoom room);

    private static object TimingDuel(WorldDefinition world,BotNavigationMesh mesh,int cyanSeat,int amberSeat)
    {
        var room=new GameRoom(world.Key+"-timing",world,1);
        var clock=TimingClock(room);
        clock.Reset();
        Player[] bots=[new("Cyan bot","cyan",slot:cyanSeat-1),new("Amber bot","amber",slot:amberSeat-1)];
        foreach(var bot in bots) { TimingPlayers(room).Add(bot); TimingBots(room).Add(bot); }
        StartTimingSeries(room);
        int[] shots=[0,0],hits=[0,0];
        int?[] firstShot=[null,null],firstHit=[null,null];
        double[]?[] firstShotXZ=[null,null],firstImpactXZ=[null,null];
        var starts=bots.Select(BotPoint.At).ToArray();
        double[] farthest=[0,0];
        int? firstBotSight=mesh.Visible(starts[0],starts[1],bots[0].TorsoY,bots[1].TorsoY)?0:null;
        int shotsAtSixSeconds=0;
        int tick=0;
        long seen=0;
        while(tick<90*Rate && TimingPhase(room)=="playing")
        {
            tick++;
            TimingElapsed(clock)=(long)Math.Round(tick*(double)Stopwatch.Frequency/Rate);
            var previous=bots.Select(p=>p.Loadout.PulseSequence).ToArray();
            room.Tick();
            for(int i=0;i<2;i++)
            {
                farthest[i]=Math.Max(farthest[i],BotPoint.At(bots[i]).Distance(starts[i]));
                var added=bots[i].Loadout.PulseSequence-previous[i];
                if(added<=0) continue;
                firstShot[i]??=tick;
                firstShotXZ[i]??=TimingPoint(bots[i]);
                shots[i]+=added;
            }
            if (tick<=6*Rate) shotsAtSixSeconds=shots.Sum();
            if(firstBotSight is null && mesh.Visible(BotPoint.At(bots[0]),BotPoint.At(bots[1]),bots[0].TorsoY,bots[1].TorsoY))
                firstBotSight=tick;
            if(TimingImpacts(room).TryPeek(out _) && TimingImpacts(room).Last().Item1==clock.Elapsed)
                foreach(var (_,wire) in TimingImpacts(room))
                {
                    var data=JsonSerializer.SerializeToElement(wire);
                    var sequence=data.GetProperty("sequence").GetInt64();
                    if(sequence<=seen) continue;
                    seen=sequence;
                    var i=Array.FindIndex(bots,b=>b.Id==data.GetProperty("sourceId").GetString());
                    if(i<0 || bots[1-i].Id!=data.GetProperty("targetId").GetString()) throw new InvalidDataException("Unexpected duel impact.");
                    hits[i]++;
                    firstHit[i]??=tick;
                    firstImpactXZ[i]??=[Math.Round(data.GetProperty("x").GetDouble(),4),
                        Math.Round(data.GetProperty("z").GetDouble(),4)];
                }
        }
        object Side(int i)=>new {firstShotTick=firstShot[i],firstImpactTick=firstHit[i],firstShotXZ=firstShotXZ[i],firstImpactXZ=firstImpactXZ[i],device=bots[i].Loadout.DeviceKey,
            shots=shots[i],impacts=hits[i],maxDisplacementMetres=Math.Round(farthest[i],4)};
        return new {cyanSeat,amberSeat,observedTicks=tick,phase=TimingPhase(room),firstSampledTorsoSightTick=firstBotSight,shotsAtSixSeconds,cyan=Side(0),amber=Side(1)};
    }
}
