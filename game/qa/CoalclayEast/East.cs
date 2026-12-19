using System.IO.Compression;
using System.Runtime.CompilerServices;
using System.Text.Json;
using PrismYard.Server;

await OpeningRaces.East(Path.GetFullPath(args[0]), Path.GetFullPath(args[1]), args[2]);

internal static partial class OpeningRaces
{
    private sealed record Frame(int Tick, double X, double Y, double Z, string Surface, string Phase,
        double StepM, double TurnDeg, bool WallEvent, double Yaw);
    private sealed record Walk(string Id, string Team, int Seat, string Mark, string Mode, int RampTick,
        int DeckTick, int MarkTick, int? GroundReturnTick, List<Frame> Samples, object Plan);
    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web);

    internal static async Task East(string pub, string prefix, string release)
    {
        var world = new WorldCatalog(Path.Combine(pub,"wwwroot")).Get("gyumri");
        string dll = Hash(typeof(Player).Assembly.Location);
        if (dll != Hash(Path.Combine(pub, "PrismYard.Server.dll"))) throw new InvalidDataException("DLL mismatch");
        var mesh = await BotNavigationMesh.Load(world);
        var surfaces = world.Frontline!.WalkSurfaces;
        var deck = surfaces.Single(s => s.StartY == s.EndY);
        var east = surfaces.Single(s => s.X > deck.X);
        var west = surfaces.Single(s => s.X < deck.X);
        var choice = new Choice(mesh, deck);
        var walks = new List<Walk>();
        foreach (string team in new[] { "cyan", "amber" })
        for (int seat = 1; seat <= 8; seat++)
        foreach (string mark in new[] { "A", "B" })
        foreach (string mode in new[] { "auto", "east" })
        {
            var body = new Player("Signed walk", team, slot: seat - 1);
            body.Respawn(world);
            var goal = new BotPoint(deck.X + (mark == "A" ? -.25 : .25) * deck.Width, deck.Z);
            var foot = new BotPoint(east.X + east.Width/2 + .30, east.Z);
            var route = new BotRoute();
            route.Plan(mesh, BotPoint.At(body), goal, EmptyLane, TimeSpan.Zero);
            var native = route.Cells;
            var westPlan = choice.Through(native[0], native[^1], false);
            var eastPlan = choice.Through(native[0], native[^1], true);
            object Describe(List<int> path)
            {
                var score = choice.Score(path);
                return new { score.Total, score.Edges, restrictedEntries = score.Restricted, narrowEdges = score.Narrow };
            }
            var plan = new { automatic = Describe(native), west = Describe(westPlan), east = Describe(eastPlan),
                tieOrders = choice.TieOrders(native,eastPlan,westPlan) };
            if (choice.Score(native).Total != choice.Score(westPlan).Total) throw new InvalidDataException("West optimality");
            if (mode == "east") { native.Clear(); native.AddRange(eastPlan); }
            string Surface() => deck.Contains(body.X,body.Z) ? "deck" : east.Contains(body.X,body.Z) ? "east-ramp" :
                west.Contains(body.X,body.Z) ? "west-ramp" : "ground";
            var samples = new List<Frame> { new(0, body.X, body.Y, body.Z, Surface(), "spawn", 0, 0, false, body.Yaw) };
            int ramp = -1, entry = -1, atMark = -1;
            int? groundReturn = null;
            bool done = false;
            for (int tick = 1; tick <= 5400; tick++)
            {
                var p = BotPoint.At(body);
                double yaw = body.Yaw;
                int contacts = body.WallContactSequence;
                bool returning = atMark >= 0;
                if (returning || route.Arrived)
                {
                    var target = returning ? foot : goal;
                    body.SetInput(Math.Min(1, p.Distance(target) * 2), 0, Math.Atan2(target.X-p.X, target.Z-p.Z));
                }
                else
                {
                    route.Steer(body, mesh, TimeSpan.FromSeconds((tick - 1d)/Rate), null);
                    if (route.Cells.Count == 0) throw new InvalidDataException($"Stalled: {team}{seat}/{mark}/{mode}");
                }
                body.Move(1d / Rate, world);
                if (!body.Grounded || !world.CanOccupy(body.X, body.Z) ||
                    Math.Abs(body.Y-world.GroundHeight(body.X,body.Z))>1e-7) throw new InvalidDataException("Invalid footing");
                string surface = Surface();
                if (ramp < 0 && surface.EndsWith("-ramp")) ramp = tick;
                if (entry < 0 && surface == "deck") entry = tick;
                if (returning && groundReturn == null && surface == "ground") groundReturn = tick;
                var pos = BotPoint.At(body);
                double step = p.Distance(pos);
                double turn = tick == 1 ? 0 : Math.Abs(Math.IEEERemainder(body.Yaw-yaw, Math.Tau)) * 180/Math.PI;
                samples.Add(new(tick,body.X,body.Y,body.Z,surface,returning ? "descent" : entry >= 0 ? "to-mark" :
                    ramp >= 0 ? "ascent" : "approach",step,turn,body.WallContactSequence != contacts,body.Yaw));
                if (entry >= 0 && atMark < 0 && pos.Distance(goal) < .002)
                {
                    atMark = tick;
                    if (mode == "auto") { done = true; break; }
                }
                if (returning && groundReturn.HasValue && pos.Distance(foot) < .002) { done = true; break; }
            }
            if (!done || ramp < 0 || entry <= ramp || atMark <= entry ||
                samples[ramp].Surface != (mode == "auto" ? "west-ramp" : "east-ramp") ||
                samples.Any(s => s.WallEvent || (mode == "east" && s.Surface == "west-ramp")))
                throw new InvalidDataException($"Incomplete {team}{seat}{mark}/{mode}: {ramp},{entry},{atMark},{groundReturn},{samples[^1]}");
            walks.Add(new($"{team[0]}{seat}-{mark}",team,seat,mark,mode,ramp,entry,atMark,groundReturn,samples,plan));
        }

        var traces = walks.Select(w => new { w.Id, w.Mode, w.Team, w.Seat, w.Mark, w.RampTick, w.DeckTick,
            w.MarkTick, w.GroundReturnTick, samples = w.Samples.Select(f => new object[] {
                f.Tick,f.X,f.Y,f.Z,f.Surface,f.Phase,f.StepM,f.TurnDeg,f.WallEvent }) });
        Directory.CreateDirectory(Path.GetDirectoryName(prefix)!);
        using (var zip = new GZipStream(File.Create(prefix+"-east-tracks.json.gz"), CompressionLevel.Optimal))
            JsonSerializer.Serialize(zip, new { release, world = world.Key, world.MapRevision, tickRate = Rate,
                fields = new[]{"tick","x","y","z","surface","phase","stepM","turnDeg","wallEvent"}, paths = traces }, Json);
        var opponents = AutomaticOpponents(world, mesh, deck, walks, out var headings);
        var continuation = walks.Where(w => w.Mode == "auto").Select(w => new {
            w.Id, startTick = w.DeckTick, samples = opponents[w.Id].Skip(w.DeckTick).Select((p,i) =>
                new[] { p.X, world.GroundHeight(p.X,p.Z), p.Z, headings[w.Id][w.DeckTick+i] }) });
        using (var zip = new GZipStream(File.Create(prefix+"-east-yaw.json.gz"), CompressionLevel.Optimal))
            JsonSerializer.Serialize(zip, new { world.MapRevision, tickRate=Rate,
                paths=walks.Select(w => new { w.Id, w.Mode, yaw=w.Samples.Select(f => f.Yaw) }),
                automaticPostEntryFields=new[] {"x","y","z","yaw"}, automaticPostEntry=continuation }, Json);
        var outcomes = Exposure(world, mesh, walks, opponents);
        WritePairedChoices(world, mesh, walks, opponents, prefix, release, dll);
        object Metrics(IEnumerable<Frame> frames)
        {
            var steps = frames.ToList();
            return new { ticks = steps.Count, metres = steps.Sum(f => f.StepM),
                stoppedTicks = steps.Count(f => f.StepM < .000001), slowTicks = steps.Count(f => f.StepM < .02),
                turns15 = steps.Count(f => f.TurnDeg >= 15), walls = steps.Count(f => f.WallEvent) };
        }
        var summary = walks.Select(w => new {w.Id,w.Mode,w.Team,w.Seat,w.Mark,w.RampTick,w.DeckTick,w.MarkTick,
            w.GroundReturnTick, returnedFootTick = w.Mode == "east" ? (int?)w.Samples[^1].Tick : null, w.Plan,
            approach = Metrics(w.Samples.Skip(1).Take(w.RampTick)),
            ascent = Metrics(w.Samples.Skip(w.RampTick + 1).Take(w.DeckTick - w.RampTick)),
            deckToMark = Metrics(w.Samples.Skip(w.DeckTick + 1).Take(w.MarkTick - w.DeckTick)),
            descent = w.Mode == "east" ? Metrics(w.Samples.Skip(w.MarkTick + 1)) : null,
            descentBySurface = w.Mode == "east" ? w.Samples.Skip(w.MarkTick+1).GroupBy(f=>f.Surface)
                .ToDictionary(g=>g.Key, g=>Metrics(g)) : null });
        var signedRaces = MeasureSector(world, "Coalclay");
        File.WriteAllText(prefix+"-east.json", JsonSerializer.Serialize(new { release, world=world.Key, world.MapRevision,
            serverSha256=dll, geometrySha256=Hash(Path.Combine(pub,"wwwroot/assets/frontlines.json")), tickRate=Rate,
            deck,east,west,paths=summary, exposure=outcomes, signedRaces }, Json));
        await CoalclayReturn.Write(pub, prefix+"-east-returns.json");
        Console.WriteLine("PASS 32 automatic and 32 guided paths, 32 east-foot returns.");
    }

    private static Dictionary<string, List<BotPoint>> AutomaticOpponents(WorldDefinition world, BotNavigationMesh mesh, WalkSurface deck, List<Walk> walks,
        out Dictionary<string, List<double>> headings)
    {
        headings = new();
        int horizon = walks.Max(w => w.DeckTick);
        var opponents = new Dictionary<string, List<BotPoint>>();
        foreach (var w in walks.Where(w => w.Mode == "auto"))
        {
            var r = new Racer(world,deck,w.Team,w.Seat-1,w.Mark=="A");
            var positions = new List<BotPoint> { BotPoint.At(r.Body) };
            var yaw = new List<double> { r.Body.Yaw };
            for (int t=1; t<=horizon; t++)
            {
                r.Move(world,mesh,deck,t);
                positions.Add(BotPoint.At(r.Body));
                yaw.Add(r.Body.Yaw);
                if (!r.Body.Grounded || Math.Abs(r.Body.Y-world.GroundHeight(r.Body.X,r.Body.Z))>1e-7)
                    throw new InvalidDataException("Invalid automatic continuation footing.");
                if (t<=w.DeckTick && (positions[t] != new BotPoint(w.Samples[t].X, w.Samples[t].Z) ||
                    r.Body.Y != w.Samples[t].Y || r.Body.Yaw != w.Samples[t].Yaw)) throw new InvalidDataException($"{w.Id} automatic replay at {t}");
            }
            opponents.Add(w.Id,positions);
            headings.Add(w.Id,yaw);
        }
        return opponents;
    }

    private static object Exposure(WorldDefinition world, BotNavigationMesh mesh, List<Walk> walks,
        Dictionary<string, List<BotPoint>> opponents)
    {
        var results = new List<object>();
        var probe = new Player("Observer","cyan");
        var rival = new Player("Opponent","amber");
        foreach (var walk in walks)
        for (int seat=1;seat<=8;seat++)
        {
            var key = $"{(walk.Team=="cyan" ? 'a':'c')}{seat}-{(walk.Mark=="A" ? "B":"A")}";
            var target = opponents[key];
            int? first=null, firstIncoming=null, firstOutgoing=null;
            int incoming=0, outgoing=0, either=0;
            var windows = new List<int[]>();
            for (int tick=0; tick<=walk.DeckTick; tick++)
            {
                var f=walk.Samples[tick];
                PlaceOnWorld(probe,new(f.X,f.Z),world); PlaceOnWorld(rival,target[tick],world);
                bool sees=Sight(world,mesh,probe,rival), seen=Sight(world,mesh,rival,probe);
                if (sees) { outgoing++; firstOutgoing??=tick; }
                if (seen) { incoming++; firstIncoming??=tick; }
                if (!(sees || seen)) continue;
                first??=tick; either++;
                if (windows.Count>0 && windows[^1][1]==tick-1) windows[^1][1]=tick;
                else windows.Add([tick,tick]);
            }
            results.Add(new {walk.Id, walk.Mode, opponent=key, first, firstIncoming, firstOutgoing,
                incomingTicks=incoming, outgoingTicks=outgoing, eitherTicks=either, throughTick=walk.DeckTick, windows});
        }
        return results;
    }

    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="<X>k__BackingField")]
    private static extern ref double X(Player player);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="<Z>k__BackingField")]
    private static extern ref double Z(Player player);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="movement")]
    private static extern ref MovementPhysics Physics(Player player);
}
