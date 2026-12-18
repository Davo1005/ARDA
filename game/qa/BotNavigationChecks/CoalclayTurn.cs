using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class CoalclayTurn
{
    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web) { WriteIndented = true };
    private static readonly BotPoint Yard = new(-.08, 4.7), Street = new(-15, -8);

    // Mesh nodes can sit exactly on the player-radius boundary of a wall.
    // A waypoint follower with a 2 mm arrival tolerance needs that tolerance
    // on the walkable side, too. Only adjust intermediate navigation nodes.
    internal static BotPoint ClearanceTarget(WorldDefinition world, BotNavigationMesh mesh, BotPoint from, BotPoint node)
    {
        const double clearance = .006;
        var x = node.X;
        var z = node.Z;
        foreach (var block in world.Blocks)
        {
            if (world.GroundHeight(x,z) >= block.H) continue;
            var gapX = Math.Abs(x-block.X)-block.W/2-Arena.PlayerRadius;
            var gapZ = Math.Abs(z-block.Z)-block.D/2-Arena.PlayerRadius;
            if (Math.Max(gapX,gapZ) >= clearance) continue;
            if (gapX >= gapZ) x += Math.CopySign(clearance-gapX, x-block.X);
            else z += Math.CopySign(clearance-gapZ, z-block.Z);
        }
        var safe = new BotPoint(x,z);
        return safe != node && world.CanOccupy(x,z) && mesh.CanWalk(from,safe) ? safe : node;
    }

    internal static async Task Write(string publication, string output)
    {
        var root = Path.GetFullPath(publication);
        static string Hash(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));
        var server = Hash(Path.Combine(root, "PrismYard.Server.dll"));
        if (server != Hash(typeof(Player).Assembly.Location)) throw new InvalidDataException("Load the selected publication's server DLL.");
        var web = Path.Combine(root, "wwwroot");
        var world = new WorldCatalog(web).Get("gyumri");
        var mesh = await BotNavigationMesh.Load(world);
        using var map = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(web,"assets","maps","gyumri.json")));
        JsonElement Scripted(bool original) => JsonSerializer.SerializeToElement(
            CoalclayReturn.Trip(world,mesh,map.RootElement,"cyan",true,original),Json);
        var original = Scripted(true);
        var adjusted = Scripted(false);
        var oldStops = original.GetProperty("replans");
        if (oldStops.GetArrayLength() != 1) throw new InvalidDataException("Expected one historical crouched stall.");
        var stalled = oldStops[0].GetProperty("at").Deserialize<BotPoint>(Json);
        if (stalled.Distance(new(-2.4,3.1))>.003 || adjusted.GetProperty("replans").GetArrayLength()!=0)
            throw new InvalidDataException("The archived corner did not reproduce or the adjusted QA walker still stalled.");
        var trials = new List<object>();
        foreach (var outward in new[]{ false,true })
        foreach (var scenario in new[]{"nominal","left offset","right offset","fixed facing","lateral input","held at turn"})
        {
            var bot = new Player("Wheelwright probe","cyan");
            bot.Respawn(world);
            var start = outward ? Yard : Street;
            var goal = outward ? Street : Yard;
            if (outward) Run(world,mesh,bot,Yard,"setup");
            var shift = scenario=="left offset" ? -.12 : scenario=="right offset" ? .12 : 0;
            var requested = new BotPoint(start.X+shift,start.Z-shift*.5);
            for (var t=0;;t++)
            {
                var p=BotPoint.At(bot);
                var rem=p.Distance(requested);
                if (rem<.001) break;
                if(t>=1200)throw new InvalidDataException("Cannot establish perturbed starting pose.");
                bot.SetInput(Math.Min(.5,rem),0,Math.Atan2(requested.X-p.X,requested.Z-p.Z));
                bot.Move(1d/60,world);
            }
            trials.Add(Run(world,mesh,bot,goal,scenario));
        }
        var cornerNode = oldStops[0].GetProperty("waypoint").Deserialize<BotPoint>(Json);
        var report = new { world=world.Key, revision=world.MapRevision, serverSha256=server,
            method="Direction is chosen by the released BotRoute.Steer at 60 Hz. Goal decisions use seat-zero's 400 ms cadence. Bots use the released standing gait; the historical QA circuit uses crouched player physics. Held trials suppress movement for 84 ticks while steering continues. Lateral input replaces six movement inputs near the corner before handing control back to BotRoute.",
            corner = new { scriptedWaypoint=cornerNode, adjustedWaypoint=ClearanceTarget(world,mesh,stalled,cornerNode), playerRadius=Arena.PlayerRadius },
            originalScripted=new{replans=oldStops,returnError=original.GetProperty("spawnReturnErrorMetres")},
            adjustedScripted=new{replans=adjusted.GetProperty("replans"),returnError=adjusted.GetProperty("spawnReturnErrorMetres")},trials };
        var file=Path.GetFullPath(output);
        Directory.CreateDirectory(Path.GetDirectoryName(file)!);
        File.WriteAllText(file,JsonSerializer.Serialize(report,Json)+"\n");
        Console.WriteLine($"One archived stall, zero adjusted scripted stalls; {trials.Count} production-route trips passed.");
    }

    private static object Run(WorldDefinition world,BotNavigationMesh mesh,Player bot,BotPoint goal,string scenario)
    {
        var start=BotPoint.At(bot);
        var route=new BotRoute();
        var plans=new List<object>();
        var cleared=0;
        var holdTick=-1;
        var crossed=false;
        var minCorner=double.PositiveInfinity;
        for (var tick=0;tick<7200;tick++)
        {
            var now=TimeSpan.FromSeconds(tick/60d);
            var here=BotPoint.At(bot);
            minCorner=Math.Min(minCorner,here.Distance(new(-2.4,3.1)));
            if(tick%24==0 && route.NeedsPlan(now,goal))
            {
                route.Plan(mesh,here,goal,new HashSet<int>(),now);
                plans.Add(new{tick,here,cells=route.Cells.Count});
            }
            if((scenario=="held at turn" || scenario=="lateral input") && holdTick<0 && here.Distance(new(-2.4,3.1))<.65) holdTick=tick;
            var cells=route.Cells.Count;
            route.Steer(bot,mesh,now,scenario=="fixed facing" ? Math.PI*.67 : null);
            if(cells>0 && route.Cells.Count==0) cleared++;
            if(scenario=="lateral input" && holdTick>=0 && tick-holdTick<6) bot.SetInput(0,1,bot.Yaw);
            if(scenario!="held at turn" || holdTick<0 || tick-holdTick>=84) bot.Move(1d/60,world);
            if(!world.CanOccupy(bot.X,bot.Z) || !bot.Grounded || bot.Crouching)
                throw new InvalidDataException("Production bot left its walkable standing surface.");
            if(Math.Abs(bot.Z-3.9)<.12 && Math.Abs(bot.X-2.1)<.65)crossed=true;
            if(route.Arrived)
            {
                var end=BotPoint.At(bot);var error=end.Distance(goal);
                if(error>.45 || !crossed || (scenario=="lateral input" && holdTick<0) ||
                    (scenario=="held at turn" && (holdTick<0 || cleared==0 || plans.Count<2)))
                    throw new InvalidDataException($"Incomplete production trial {scenario}: {start} to {goal}, end {end}, holds {holdTick}, clears {cleared}.");
                return new{scenario,start,goal,end,ticks=tick+1,anchorErrorMetres=Math.Round(error,4),
                    closestCornerMetres=Math.Round(minCorner,4),crossedArch=crossed,holdTick,cleared,plans};
            }
        }
        throw new InvalidDataException($"Production bot stalled in {scenario}: {start} toward {goal}, stopped at {BotPoint.At(bot)}.");
    }
}
