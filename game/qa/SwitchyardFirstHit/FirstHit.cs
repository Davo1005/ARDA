using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var publication = Path.GetFullPath(args[0]);
var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("depot");
var serverHash = Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(typeof(GameRoom).Assembly.Location)));
using var frames = JsonDocument.Parse(File.ReadAllBytes(args[1]));
var root = frames.RootElement;
if (root.GetProperty("revision").GetString() != world.MapRevision ||
    root.GetProperty("serverSha256").GetString() != serverHash ||
    !SHA256.HashData(File.ReadAllBytes(Path.Combine(publication, "PrismYard.Server.dll")))
        .SequenceEqual(Convert.FromHexString(serverHash)))
    throw new InvalidDataException("Publication mismatch.");
const int coverIndex = 9;
var guard = world.Frontline!.Cover[coverIndex];
var rows = new List<object>();
var apertures = new Dictionary<string, object>();
foreach (var frame in root.GetProperty("frames").EnumerateArray())
{
    int tick = frame.GetProperty("tick").GetInt32();
    if (tick > 3)
        continue;
    var shooter = frame.GetProperty("sh").GetString()!;
    var aim = frame.GetProperty("aim").GetString()!;
    var posture = frame.GetProperty("posture").GetString()!;
    int offsetMm = frame.GetProperty("offsetMm").GetInt32();
    var room = new GameRoom("switchyard-first-hit", world, 8);
    Access.Clock(room).Reset();
    var players = Enumerable.Range(0, 16).Select(i => room.TryJoin($"{(i % 2 == 0 ? "c" : "a")}{i / 2 + 1}", "wayfinder")!).ToArray();
    var source = players.Single(p => p.Name == shooter);
    var target = players.Single(p => p.Name == aim);
    var camera = frame.GetProperty("camera");
    double yaw = camera.GetProperty("yaw").GetDouble();
    bool sc = posture[0] == 'C', tc = posture[1] == 'C';
    for (int t = 0; t < tick; t++)
    {
        double dx = target.X - source.X, dz = target.Z - source.Z, range = double.Hypot(dx, dz);
        double priorYaw = Math.Atan2(dx, dz) + (Math.Abs(offsetMm) == 360
            ? Math.Asin(offsetMm / 1000d / range) : Math.Atan2(offsetMm / 1000d, range));
        source.SetMovementInput(Math.Sin(priorYaw), Math.Cos(priorYaw), priorYaw, sc, false);
        source.Move(1d / 60, world);
    }
    source.SetMovementInput(0, 0, yaw, sc, false);
    target.SetMovementInput(0, 0, target.Yaw, tc, false);
    if (source.X != camera.GetProperty("x").GetDouble() || source.Z != camera.GetProperty("z").GetDouble()
        || source.TorsoY != camera.GetProperty("torsoY").GetDouble())
        throw new InvalidDataException("Local camera and native mover differ.");

    var (rayX, rayZ) = Math.SinCos(yaw);
    if (!Arena.TryTargetDistance(source, target, rayX, rayZ, out var entry, out var along))
        throw new InvalidDataException("Signed ray missed the horizontal disk.");
    double slope = (target.TorsoY - source.TorsoY) / along;
    double lateral = (target.X - source.X) * rayZ - (target.Z - source.Z) * rayX;
    double halfChord = Math.Sqrt(Arena.PlayerRadius * Arena.PlayerRadius - lateral * lateral);
    if (Math.Abs(entry - (along - halfChord)) > 1e-10)
        throw new InvalidDataException("Circle-entry mismatch.");
    var firstSolid = world.TracePulse(source.X, source.TorsoY, source.Z, rayX, rayZ, slope, entry);
    double cornerX = guard.X + guard.W / 2, cornerZ = guard.Z - Math.Sign(rayZ) * guard.D / 2;
    double nearDistance = (cornerZ - source.Z) / rayZ;
    double guardGap = source.X + nearDistance * rayX - cornerX;
    var blockEntry = Arena.PulseBlockEntry(source.X, source.Z, rayX, rayZ, entry, guard);
    if (firstSolid?.Distance != blockEntry || (guardGap <= 0) != firstSolid.HasValue || world.PulseReaches(source, target) == firstSolid.HasValue)
        throw new InvalidDataException("The east gantry guard does not explain the first obstruction.");
    Point At(double t) => new(source.X + t * rayX, source.TorsoY + t * slope, source.Z + t * rayZ);
    var contact = At(entry);
    var (fwdX, fwdZ) = Math.SinCos(target.Yaw);
    double targetRight = (contact.X - target.X) * fwdZ - (contact.Z - target.Z) * fwdX;
    double targetForward = (contact.X - target.X) * fwdX + (contact.Z - target.Z) * fwdZ;

    var before = players.ToDictionary(p => p, p => p.Loadout.Hp + p.Loadout.Armor);
    var seq = source.Loadout.PulseSequence;
    room.Apply(source, new ClientCommand("pulse", null, null, null));
    var actual = players.SingleOrDefault(p => before[p] != p.Loadout.Hp + p.Loadout.Armor);
    var reported = frame.GetProperty("shot");
    int damage = actual == null ? 0 : before[actual] - actual.Loadout.Hp - actual.Loadout.Armor;
    if (source.Loadout.PulseSequence != seq + 1 || source.X != camera.GetProperty("x").GetDouble() ||
        actual?.Name != (firstSolid.HasValue ? null : aim) || actual?.Name != reported.GetProperty("recipient").GetString() ||
        damage != reported.GetProperty("damage").GetInt32())
        throw new InvalidDataException("Different actual shot.");

    string apertureKey = $"{shooter}/{posture}/{tick}";
    if (!apertures.ContainsKey(apertureKey))
        apertures[apertureKey] = Aperture(world, source, target, cornerX, cornerZ);
    rows.Add(new
    {
        sh = shooter,
        aim,
        posture,
        offsetMm,
        tick,
        apertureKey,
        yaw,
        sourceTorso = new Point(source.X, source.TorsoY, source.Z),
        groundY = source.Y,
        targetCentre = new Point(target.X, target.TorsoY, target.Z),
        targetYaw = target.Yaw,
        targetFeetY = target.Y,
        targetDiskOffsetMm = -1000 * lateral,
        diskEdgeMarginMm = 1000 * (Arena.PlayerRadius - Math.Abs(lateral)),
        entryDistanceM = entry,
        exitDistanceM = along + halfChord,
        diskEntry = contact,
        diskExit = At(along + halfChord),
        entryInTargetLocalAxes = new
        {
            rightM = targetRight,
            forwardM = targetForward,
            aboveTorsoM = contact.Y - target.TorsoY
        },
        rayHeightSlope = slope,
        guardNearFace = At(nearDistance),
        guardEastClearanceMm = 1000 * guardGap,
        firstBlocker = firstSolid.HasValue ? new
        {
            frontlineCoverIndex = coverIndex,
            distanceM = firstSolid.Value.Distance,
            point = At(firstSolid.Value.Distance)
        } : null,
        shot = new
        {
            accepted = true,
            recipient = actual?.Name,
            damage
        }
    });
}
if (rows.Count != 96 || apertures.Count != 32) throw new InvalidDataException("Incomplete first-step sample.");
var report = new
{
    release = root.GetProperty("release").GetString(),
    revision = world.MapRevision,
    serverSha256 = serverHash,
    radiusM = Arena.PlayerRadius,
    targetBottomY = (double?)null,
    targetTopY = (double?)null,
    cylinderRule = "Arena.TryTargetDistance intersects the horizontal disk. The server sets no upper/lower anatomical hit bounds. TracePulse follows a line from the shooter torso to the target torso at projected centre distance and stops at the front disk intersection or first solid.",
    guard = new
    {
        frontlineCoverIndex = coverIndex,
        geometry = guard
    },
    apertures,
    rows
};
File.WriteAllText(args[2], JsonSerializer.Serialize(report, new JsonSerializerOptions(JsonSerializerDefaults.Web)) + "\n");
Console.WriteLine($"{world.MapRevision}: {rows.Count} independent room pulses, {apertures.Count} aperture sweeps.");

static object Aperture(WorldDefinition world, Player source, Player target, double edgeX, double edgeZ)
{
    double cx = target.X - source.X, cz = target.Z - source.Z, distance = double.Hypot(cx, cz);
    double edgeYaw = Math.Atan2(edgeX - source.X, edgeZ - source.Z), centreYaw = Math.Atan2(cx, cz);
    var eastSign = Math.Sign(cz);
    double threshold = distance * Math.Sin(edgeYaw - centreYaw) * eastSign;
    double r = Arena.PlayerRadius, q = threshold / r;
    if (q <= 0 || q >= 1)
        throw new InvalidDataException("Guard failed to intersect the target disk.");
    double capFraction = (Math.Acos(q) - q * Math.Sqrt(1 - q * q)) / Math.PI;
    int clear = 0, blocked = 0;
    double minClear = double.PositiveInfinity, maxBlocked = double.NegativeInfinity;
    foreach (double mm in Enumerable.Range(-449, 899).Select(i => (double)i).Prepend(-449.99).Append(449.99))
    {
        var (dx, dz) = Math.SinCos(centreYaw + Math.Asin(eastSign * mm / 1000 / distance));
        if (!Arena.TryTargetDistance(source, target, dx, dz, out var entry, out var centre))
            throw new InvalidDataException("Sweep missed disk.");
        var slope = (target.TorsoY - source.TorsoY) / centre;
        var hit = world.TracePulse(source.X, source.TorsoY, source.Z, dx, dz, slope, entry);
        if (hit.HasValue == (mm / 1000 > threshold))
            throw new InvalidDataException("Another solid or an aperture mismatch.");
        if (hit.HasValue)
        {
            blocked++;
            maxBlocked = Math.Max(maxBlocked, mm);
        }
        else
        {
            clear++;
            minClear = Math.Min(minClear, mm);
        }
    }
    return new
    {
        eastTangentYaw = edgeYaw,
        eastChordThresholdMm = threshold * 1000,
        eastPlaneThresholdMm = eastSign * distance * Math.Tan(edgeYaw - centreYaw) * 1000,
        horizontalDiskAreaFractionEastOfGuard = capFraction,
        sampledClear = clear,
        sampledBlocked = blocked,
        minSampleClearEastMm = minClear,
        maxSampleBlockedEastMm = maxBlocked
    };
}

internal sealed record Point(double X, double Y, double Z);
internal static class Access
{
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "clock")]
    internal static extern ref Stopwatch Clock(GameRoom room);
}
