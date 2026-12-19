using System.IO.Compression;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Text.Json;
using PrismYard.Server;

await OpeningRaces.Tideglass(Path.GetFullPath(args[0]), Path.GetFullPath(args[1]), args[2]);

internal static partial class OpeningRaces
{
    private static readonly JsonSerializerOptions Format = new(JsonSerializerDefaults.Web);
    private static readonly string[] Columns = [
        "tick","x","y","z","metres","stepM","speedMps","surface","groundY","grounded","wallEvent","replan",
        "cursor","targetCell","targetX","targetZ","targetDistanceM","forward","strafe","yawRad","turnDeg",
        "targetChanged","phase","distanceS","startS","throttleS","steeringS","terrainS","collisionS"];

    internal static async Task Tideglass(string publication, string prefix, string label)
    {
        var web = Path.Combine(publication, "wwwroot");
        var world = new WorldCatalog(web).Get("tideglass-works");
        string serverSha256 = Hash(typeof(Player).Assembly.Location);
        if (serverSha256 != Hash(Path.Combine(publication, "PrismYard.Server.dll")))
            throw new InvalidDataException("Wrong server DLL");
        Directory.CreateDirectory(Path.GetDirectoryName(prefix)!);
        var mesh = await BotNavigationMesh.Load(world);
        var layout = world.Frontline!;
        var deck = layout.WalkSurfaces.Single(s => s.StartY == s.EndY && s.StartY > 0);
        var contacts = ContactStudy(world, mesh, deck, prefix, label);
        var teams = new[] { "cyan", "amber" };
        var starts = teams.Select(team => Enumerable.Range(0, 8).Select(s =>
        {
            var (x, z, yaw) = world.Spawn(team, s);
            return new WorldSpawn(x, z, yaw);
        }).ToArray()).ToArray();
        var flat = new WorldDefinition(web, world.Key, "Flat control", world.MapId, 1000, [], starts[0], starts[1], null);
        var terrain = new WorldDefinition(web, world.Key, "Terrain control", world.MapId, world.HalfSize, [], starts[0], starts[1], null, world.WalkSurfaces);
        double speed = (double)typeof(MovementPhysics).GetField("WalkSpeed", BindingFlags.NonPublic | BindingFlags.Static)!.GetRawConstantValue()!;
        var paths = new List<object>();
        foreach (var team in teams)
            for (int seat = 1; seat <= 8; seat++)
                foreach (string mark in new[] { "A", "B" })
                {
                    var racer = new Racer(world, deck, team, seat - 1, mark == "A");
                    var body = racer.Body;
                    Player Actor(WorldDefinition w)
                    {
                        var p = new Player("control", team, slot: seat - 1);
                        p.Respawn(w);
                        return p;
                    }
                    var full = Actor(flat);
                    var throttled = Actor(flat);
                    var steered = Actor(flat);
                    var noBlocks = Actor(terrain);
                    double maxFlatError = 0, maxTerrainError = 0, maxBudgetError = 0;
                    int oldCell = -1, plans = 0;
                    var rows = new List<object[]> { new object[]{0,body.X,body.Y,body.Z,0,0,0,"ground",body.Y,body.Grounded,
                false,false,0,-1,body.X,body.Z,0,0,0,body.Yaw,0,false,"spawn",0,0,0,0,0,0} };
                    for (int t = 1; t <= 90 * Rate && racer.Entered == null; t++)
                    {
                        var from = BotPoint.At(body);
                        double oldYaw = body.Yaw;
                        int contact = body.WallContactSequence;
                        var lastPath = racer.Route.Cells;
                        racer.Move(world, mesh, deck, t);
                        bool planned = !ReferenceEquals(lastPath, racer.Route.Cells);
                        if (planned)
                            plans++;
                        int cursor = racer.Route.Cursor;
                        int cell = cursor < racer.Route.Cells.Count ? racer.Route.Cells[cursor] : -1;
                        var target = cell < 0 ? from : mesh.Point(cell);
                        double forward = Forward(body), strafe = Strafe(body), mag = Math.Min(1, double.Hypot(forward, strafe));
                        double step = from.Distance(BotPoint.At(body)), yaw = body.Yaw;
                        double turn = t == 1 ? 0 : Math.Abs(Math.IEEERemainder(yaw - oldYaw, Math.Tau)) * 180 / Math.PI;
                        double dFull = Move(full, flat, 1, 0, 0), dInput = Move(throttled, flat, mag, 0, 0);
                        double dSteer = Move(steered, flat, forward, strafe, yaw), dTerrain = Move(noBlocks, terrain, forward, strafe, yaw);
                        maxFlatError = Math.Max(maxFlatError, BotPoint.At(body).Distance(BotPoint.At(steered)));
                        maxTerrainError = Math.Max(maxTerrainError, BotPoint.At(body).Distance(BotPoint.At(noBlocks)));
                        var surface = layout.WalkSurfaces.SingleOrDefault(s => s.Contains(body.X, body.Z));
                        string ground = surface == deck ? "deck" : surface == null ? body.Y > 1e-7 ? "other-raised" : "ground" :
                            surface.Z > deck.Z ? "north-ramp" : "south-ramp";
                        bool wall = contact != body.WallContactSequence;
                        string phase = mag < 1e-12 ? "no-input" : wall ? "wall-contact" : turn >= 15 ? "turn" : mag < 1 - 1e-10 ? "waypoint-slowdown" :
                            step * Rate < speed - 1e-8 ? "accelerating" : "cruise";
                        double distanceS = step / speed, startS = 1d / Rate - dFull / speed, throttleS = (dFull - dInput) / speed,
                            steeringS = (dInput - dSteer) / speed, terrainS = (dSteer - dTerrain) / speed, collisionS = (dTerrain - step) / speed;
                        maxBudgetError = Math.Max(maxBudgetError, Math.Abs(distanceS + startS + throttleS + steeringS + terrainS + collisionS - 1d / Rate));
                        rows.Add([t,body.X,body.Y,body.Z,racer.MetresToDeck,step,step*Rate,ground,world.GroundHeight(body.X,body.Z),
                    body.Grounded,wall,planned && t>1,cursor,cell,target.X,target.Z,from.Distance(target),forward,strafe,yaw,turn,
                    t>1 && cell!=oldCell,phase,distanceS,startS,throttleS,steeringS,terrainS,collisionS]);
                        oldCell = cell;
                    }
                    if (racer.Entered is null || maxBudgetError > 1e-12)
                        throw new InvalidDataException("Incomplete walk/budget");
                    double fraction = mark == "A" ? -.25 : .25;
                    double markX = deck.X + (deck.Axis == "x" ? fraction * deck.Width : 0), markZ = deck.Z + (deck.Axis == "z" ? fraction * deck.Depth : 0);
                    paths.Add(new
                    {
                        name = $"{team[0]}{seat}-{mark}",
                        team,
                        slot = seat,
                        mark,
                        markX,
                        markZ,
                        arrivalTick = racer.Entered,
                        racer.MetresToDeck,
                        plans,
                        maxFlatError,
                        maxTerrainError,
                        maxBudgetError,
                        samples = rows
                    });
                }
        string geometrySha256 = Hash(Path.Combine(web, "assets/frontlines.json"));
        using (var zip = new GZipStream(File.Create(prefix + "-tideglass-tracks.json.gz"), CompressionLevel.Optimal))
            JsonSerializer.Serialize(zip, new
            {
                release = label,
                world = world.Key,
                world.MapRevision,
                serverSha256,
                geometrySha256,
                tickRate = Rate,
                walkSpeed = speed,
                deck,
                ramps = layout.WalkSurfaces.Where(s => s != deck),
                fields = Columns,
                paths
            }, Format);
        var race = MeasureSector(world, "Tideglass Works");
        File.WriteAllText(prefix + "-tideglass-openings.json", JsonSerializer.Serialize(new
        {
            release = label,
            world.MapRevision,
            serverSha256,
            geometrySha256,
            tickRate = Rate,
            race,
            contacts
        }, Format));
        await WriteStepTracks(world, Path.Combine(Path.GetDirectoryName(prefix)!, "..", Path.GetFileName(prefix) + "-xyz.json"));
        await TideglassReturn.Write(publication, prefix + "-tideglass-returns.json");
    }

    private static double Move(Player body, WorldDefinition world, double forward, double strafe, double yaw)
    {
        var old = BotPoint.At(body);
        body.SetInput(forward, strafe, yaw);
        body.Move(1d / Rate, world);
        return old.Distance(BotPoint.At(body));
    }
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "forward")]
    private static extern ref double Forward(Player player);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "strafe")]
    private static extern ref double Strafe(Player player);
}
