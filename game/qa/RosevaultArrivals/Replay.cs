using System.IO.Compression;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Text.Json;
using PrismYard.Server;

if (args.Length > 3 && args[3] == "--walk")
    await OpeningRaces.StationWalk(args[0], args[1], args[2]);
else if (args.Length > 3 && args[3] is "--relay" or "--panels")
    await OpeningRaces.RelayCapture(args[0], args[1], args[2], args[3] == "--panels");
else
    await OpeningRaces.Rosevault(Path.GetFullPath(args[0]), Path.GetFullPath(args[1]), args[2]);

internal static partial class OpeningRaces
{
    private static readonly JsonSerializerOptions Format = new(JsonSerializerDefaults.Web);
    private static readonly string[] Fields = [
        "tick","x","y","z","metres","stepM","speedMps","surface","groundY","grounded","wallEvent","replan",
        "cursor","targetCell","targetX","targetZ","targetDistanceM","forward","strafe","yawRad","turnDeg","targetChanged",
        "phase","distanceS","startS","throttleS","steeringS","terrainS","collisionS"];

    private static Player Spawn(WorldDefinition world, string team, int slot)
    {
        var player = new Player("Movement reference", team, slot: slot);
        player.Respawn(world);
        return player;
    }

    // Use the same ordered native counterfactuals as Tideglass. Steering inputs stay fixed
    // when terrain/blocks are removed, so these last two terms measure direct motion effects.
    private sealed class WalkControls(WorldDefinition flat, WorldDefinition terrain, string team, int slot, double speed)
    {
        private readonly Player full = Spawn(flat, team, slot), throttled = Spawn(flat, team, slot),
            turning = Spawn(flat, team, slot), noBlocks = Spawn(terrain, team, slot);
        internal double FlatError
        {
            get; private set;
        }
        internal double TerrainError
        {
            get; private set;
        }
        internal double BudgetError
        {
            get; private set;
        }
        private static double Move(Player actor, WorldDefinition world, double forward, double yaw, double strafe = 0)
        {
            var before = BotPoint.At(actor);
            actor.SetInput(forward, strafe, yaw);
            actor.Move(1d / Rate, world);
            return before.Distance(BotPoint.At(actor));
        }
        internal double[] Step(Player actual, double step, double forward, double strafe, double magnitude)
        {
            double a = Move(full, flat, 1, 0), b = Move(throttled, flat, magnitude, 0),
                c = Move(turning, flat, forward, actual.Yaw, strafe), d = Move(noBlocks, terrain, forward, actual.Yaw, strafe);
            double[] terms = [step / speed, 1d / Rate - a / speed, (a - b) / speed, (b - c) / speed, (c - d) / speed, (d - step) / speed];
            BudgetError = Math.Max(BudgetError, Math.Abs(terms.Sum() - 1d / Rate));
            FlatError = Math.Max(FlatError, BotPoint.At(turning).Distance(BotPoint.At(actual)));
            TerrainError = Math.Max(TerrainError, BotPoint.At(noBlocks).Distance(BotPoint.At(actual)));
            return terms;
        }
    }

    internal static async Task Rosevault(string pub, string prefix, string release)
    {
        var web = Path.Combine(pub, "wwwroot");
        var world = new WorldCatalog(web).Get("yerevan");
        string serverSha256 = Hash(typeof(Player).Assembly.Location), geometrySha256 = Hash(Path.Combine(web, "assets/frontlines.json"));
        if (serverSha256 != Hash(Path.Combine(pub, "PrismYard.Server.dll")))
            throw new InvalidDataException("Mismatched server DLL");
        Directory.CreateDirectory(Path.GetDirectoryName(prefix)!);
        var mesh = await BotNavigationMesh.Load(world);
        var surfaces = world.Frontline!.WalkSurfaces;
        var deck = surfaces.Single(s => s.StartY == s.EndY && s.StartY > 0);
        var contacts = RosevaultOpenings(world, mesh, deck, prefix, release);
        var teams = new[] { "cyan", "amber" };
        var starts = teams.Select(team => Enumerable.Range(0, 8).Select(i =>
        {
            var (x, z, yaw) = world.Spawn(team, i);
            return new WorldSpawn(x, z, yaw);
        }).ToArray()).ToArray();
        var flat = new WorldDefinition(web, world.Key, "Flat reference", world.MapId, 1000, [], starts[0], starts[1], null);
        var terrain = new WorldDefinition(web, world.Key, "Terrain reference", world.MapId, world.HalfSize, [], starts[0], starts[1], null, world.WalkSurfaces);
        double speed = (double)typeof(MovementPhysics).GetField("WalkSpeed", BindingFlags.NonPublic | BindingFlags.Static)!.GetRawConstantValue()!;
        var paths = new List<object>();
        foreach (string team in teams)
            for (int slot = 1; slot <= 8; slot++)
                foreach (string mark in new[] { "A", "B" })
                {
                    var racer = new Racer(world, deck, team, slot - 1, mark == "A");
                    var body = racer.Body;
                    var controls = new WalkControls(flat, terrain, team, slot - 1, speed);
                    var samples = new List<object[]> { new object[]{0,body.X,body.Y,body.Z,0,0,0,"ground",body.Y,true,false,
                false,0,-1,body.X,body.Z,0,0,0,body.Yaw,0,false,"spawn",0,0,0,0,0,0} };
                    int plans = 0, lastCell = -1;
                    for (int t = 1; t <= 90 * Rate && racer.Entered == null; t++)
                    {
                        var p = BotPoint.At(body);
                        double yaw = body.Yaw;
                        int wallSequence = body.WallContactSequence;
                        var previous = racer.Route.Cells;
                        racer.Move(world, mesh, deck, t);
                        bool plan = !ReferenceEquals(previous, racer.Route.Cells);
                        if (plan)
                            plans++;
                        int cursor = racer.Route.Cursor, cell = racer.Route.Cells[cursor];
                        var target = mesh.Point(cell);
                        double step = p.Distance(BotPoint.At(body)), forward = Forward(body), strafe = Strafe(body), mag = Math.Min(1, double.Hypot(forward, strafe));
                        double turn = t == 1 ? 0 : Math.Abs(Math.IEEERemainder(body.Yaw - yaw, Math.Tau)) * 180 / Math.PI;
                        bool wall = wallSequence != body.WallContactSequence;
                        var s = surfaces.FirstOrDefault(s => s.Contains(body.X, body.Z));
                        string ground = s == deck ? "deck" : s is null ? "ground" : s.Z < deck.Z ? "south-ramp" : "north-ramp";
                        string phase = mag < 1e-12 ? "no-input" : wall ? "wall-contact" : turn >= 15 ? "turn" : mag < 1 - 1e-10 ? "waypoint-slowdown" :
                            step * Rate < speed - 1e-8 ? "accelerating" : "cruise";
                        var budget = controls.Step(body, step, forward, strafe, mag);
                        samples.Add([t,body.X,body.Y,body.Z,racer.MetresToDeck,step,step*Rate,ground,world.GroundHeight(body.X,body.Z),
                    body.Grounded,wall,t>1&&plan,cursor,cell,target.X,target.Z,p.Distance(target),forward,strafe,body.Yaw,turn,
                    t>1&&cell!=lastCell,phase,budget[0],budget[1],budget[2],budget[3],budget[4],budget[5]]);
                        lastCell = cell;
                    }
                    if (racer.Entered == null || controls.BudgetError > 1e-12)
                        throw new InvalidDataException("Incomplete movement");
                    paths.Add(new
                    {
                        name = $"{team[0]}{slot}-{mark}",
                        team,
                        slot,
                        mark,
                        markX = deck.X,
                        markZ = deck.Z + (mark == "A" ? -.25 : .25) * deck.Depth,
                        arrivalTick = racer.Entered,
                        racer.MetresToDeck,
                        plans,
                        maxBudgetError = controls.BudgetError,
                        maxFlatError = controls.FlatError,
                        maxTerrainError = controls.TerrainError,
                        samples
                    });
                }
        using (var zip = new GZipStream(File.Create(prefix + "-rosevault-tracks.json.gz"), CompressionLevel.Optimal))
            JsonSerializer.Serialize(zip, new
            {
                release,
                world = world.Key,
                world.MapRevision,
                serverSha256,
                geometrySha256,
                tickRate = Rate,
                walkSpeed = speed,
                deck,
                ramps = surfaces.Where(s => s != deck),
                fields = Fields,
                paths
            }, Format);
        var race = MeasureSector(world, "Rosevault");
        File.WriteAllText(prefix + "-rosevault-openings.json", JsonSerializer.Serialize(new
        {
            release,
            world.MapRevision,
            serverSha256,
            geometrySha256,
            tickRate = Rate,
            race,
            contacts
        }, Format));
        await WriteStepTracks(world, Path.Combine(Path.GetDirectoryName(prefix)!, "..", Path.GetFileName(prefix) + "-xyz.json"));
        await RosevaultReturn.Write(pub, prefix + "-rosevault-returns.json");
    }

    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "forward")]
    private static extern ref double Forward(Player player);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "strafe")]
    private static extern ref double Strafe(Player player);
}
