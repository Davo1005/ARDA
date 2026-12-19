using System.Reflection;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

await OpeningRaces.CoalclayArrivals(Path.GetFullPath(args[0]), Path.GetFullPath(args[1]), args[2]);

internal static partial class OpeningRaces
{
    private static readonly string[] Fields = [
        "tick","x","y","z","metres","stepM","speedMps","surface","groundY","grounded","wallEvent","replan",
        "cursor","targetCell","targetX","targetZ","targetDistanceM","forward","strafe","yawRad","turnDeg",
        "targetChanged","phase","distanceS","startS","throttleS","steeringS","terrainS","collisionS"];

    internal static async Task CoalclayArrivals(string publication, string prefix, string label)
    {
        var web = Path.Combine(publication, "wwwroot");
        var world = new WorldCatalog(web).Get("gyumri");
        var serverHash = Hash(typeof(Player).Assembly.Location);
        if (serverHash != Hash(Path.Combine(publication, "PrismYard.Server.dll")))
            throw new InvalidDataException("Wrong server.");
        var layout = world.Frontline!;
        var deck = layout.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        var mesh = await BotNavigationMesh.Load(world);
        var spawns = new[] { "cyan", "amber" }.Select(team => Enumerable.Range(0, 8).Select(slot =>
        {
            var (x, z, yaw) = world.Spawn(team, slot);
            return new WorldSpawn(x, z, yaw);
        }).ToArray()).ToArray();
        // The fixed-heading controls need room to run past the real map boundary.
        var flat = new WorldDefinition(web, "gyumri", "Flat reference", world.MapId, 1000, [], spawns[0], spawns[1], null);
        var terrain = new WorldDefinition(web, "gyumri", "Terrain reference", world.MapId, world.HalfSize, [],
            spawns[0], spawns[1], null, world.WalkSurfaces);
        double speed = (double)typeof(MovementPhysics).GetField("WalkSpeed", BindingFlags.NonPublic | BindingFlags.Static)!.GetRawConstantValue()!;
        var paths = new List<object>();
        foreach (string team in new[] { "cyan", "amber" })
            for (int slot = 1; slot <= 8; slot++)
                foreach (string mark in new[] { "A", "B" })
                {
                    var route = new Racer(world, deck, team, slot - 1, mark == "A");
                    var body = route.Body;
                    Player Spawn(WorldDefinition w)
                    {
                        var p = new Player("QA control", team, slot: slot - 1);
                        p.Respawn(w);
                        return p;
                    }
                    var full = Spawn(flat);
                    var straight = Spawn(flat);
                    var flatSteer = Spawn(flat);
                    var terrainSteer = Spawn(terrain);
                    var samples = new List<object[]>();
                    var name = $"{team[0]}{slot}-{mark}";
                    var markFraction = mark == "A" ? -.25 : .25;
                    var markX = deck.X + (deck.Axis == "x" ? markFraction * deck.Width : 0);
                    var markZ = deck.Z + (deck.Axis == "z" ? markFraction * deck.Depth : 0);
                    samples.Add([0,body.X,body.Y,body.Z,0,0,0,"ground",world.GroundHeight(body.X,body.Z),true,false,
                         false,0,-1,body.X,body.Z,0,0,0,body.Yaw,0,false,"spawn",0,0,0,0,0,0]);
                    int oldCell = -1, plans = 0;
                    double maxFlatError = 0, maxTerrainError = 0, maxBudgetError = 0;
                    for (int tick = 1; tick <= 90 * Rate && !route.Entered.HasValue; tick++)
                    {
                        var pos = BotPoint.At(body);
                        double oldYaw = body.Yaw;
                        int contact = body.WallContactSequence;
                        var previousPlan = route.Route.Cells;
                        route.Move(world, mesh, deck, tick);
                        double step = pos.Distance(BotPoint.At(body)), input = Forward(body), strafe = Strafe(body);
                        double magnitude = Math.Min(1, double.Hypot(input, strafe));
                        bool planned = !ReferenceEquals(previousPlan, route.Route.Cells);
                        if (planned)
                            plans++;
                        var cursor = route.Route.Cursor;
                        int cell = cursor < route.Route.Cells.Count ? route.Route.Cells[cursor] : -1;
                        var target = cell >= 0 ? mesh.Point(cell) : pos;
                        bool changed = tick > 1 && cell != oldCell;
                        bool wall = body.WallContactSequence != contact;
                        double turn = tick > 1 ? Math.Abs(Math.IEEERemainder(body.Yaw - oldYaw, Math.Tau)) * 180 / Math.PI : 0;
                        double dFull = MoveControl(full, flat, 1, 0, 0);
                        double dStraight = MoveControl(straight, flat, magnitude, 0, 0);
                        double dFlat = MoveControl(flatSteer, flat, input, strafe, body.Yaw);
                        double dTerrain = MoveControl(terrainSteer, terrain, input, strafe, body.Yaw);
                        double flatError = BotPoint.At(body).Distance(BotPoint.At(flatSteer));
                        double terrainError = BotPoint.At(body).Distance(BotPoint.At(terrainSteer));
                        maxFlatError = Math.Max(maxFlatError, flatError);
                        maxTerrainError = Math.Max(maxTerrainError, terrainError);
                        var surface = layout.WalkSurfaces.FirstOrDefault(s => s.Contains(body.X, body.Z) && Math.Abs(s.HeightAt(body.X, body.Z) - body.Y) < 1e-7);
                        string surfaceName = surface == deck ? "deck" : surface != null ? (surface.X < deck.X ? "west-ramp" : "east-ramp")
                            : body.Y > 1e-7 ? "other-raised" : "ground";
                        string phase = magnitude < 1e-12 ? "no-input" : wall ? "wall-contact" : turn >= 15 ? "turn"
                            : magnitude < 1 - 1e-10 ? "waypoint-slowdown" : step * Rate < speed - 1e-8 ? "accelerating" : "cruise";
                        double distanceS = step / speed, startS = 1d / Rate - dFull / speed, throttleS = (dFull - dStraight) / speed,
                            steeringS = (dStraight - dFlat) / speed, terrainS = (dFlat - dTerrain) / speed, collisionS = (dTerrain - step) / speed;
                        maxBudgetError = Math.Max(maxBudgetError, Math.Abs(distanceS + startS + throttleS + steeringS + terrainS + collisionS - 1d / Rate));
                        samples.Add([tick,body.X,body.Y,body.Z,route.MetresToDeck,step,step*Rate,surfaceName,
                    world.GroundHeight(body.X,body.Z),body.Grounded,wall,planned && tick>1,cursor,cell,target.X,target.Z,
                    pos.Distance(target),input,strafe,body.Yaw,turn,changed,phase,distanceS,startS,throttleS,steeringS,terrainS,collisionS]);
                        oldCell = cell;
                    }
                    if (!route.Entered.HasValue || maxBudgetError > 1e-12)
                        throw new InvalidDataException($"Incomplete {name}.");
                    paths.Add(new
                    {
                        name,
                        team,
                        slot,
                        mark,
                        markX,
                        markZ,
                        arrivalTick = route.Entered,
                        route.MetresToDeck,
                        plans,
                        maxFlatError,
                        maxTerrainError,
                        maxBudgetError,
                        samples
                    });
                }
        var opts = new JsonSerializerOptions(JsonSerializerDefaults.Web);
        var result = new
        {
            release = label,
            world = "gyumri",
            mapRevision = world.MapRevision,
            serverSha256 = serverHash,
            geometrySha256 = Hash(Path.Combine(web, "assets/frontlines.json")),
            tickRate = Rate,
            walkSpeed = speed,
            deck,
            ramps = layout.WalkSurfaces.Where(s => s != deck),
            fields = Fields,
            paths
        };
        File.WriteAllText(prefix + "-tracks.json", JsonSerializer.Serialize(result, opts));
        File.WriteAllText(prefix + "-races.json", JsonSerializer.Serialize(MeasureSector(world, "Coalclay"), opts));
        await WriteStepTracks(world, prefix + "-xyz.json");
        await CoalclayReturn.Write(publication, prefix + "-returns.json");
    }

    private static double MoveControl(Player body, WorldDefinition world, double forward, double strafe, double yaw)
    {
        var from = BotPoint.At(body);
        body.SetInput(forward, strafe, yaw);
        body.Move(1d / Rate, world);
        return from.Distance(BotPoint.At(body));
    }

    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "forward")]
    private static extern ref double Forward(Player player);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "strafe")]
    private static extern ref double Strafe(Player player);
}
