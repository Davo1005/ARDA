using System.Text.Json;
using PrismYard.Server;

// Replay the finite room pulse between consecutive 60 Hz samples. Only the
// original samples include actual players and damage. No timing is changed.
if (args is not [var package, var ledger, var output])
    throw new ArgumentException("Expected PUBLICATION SEALED_POSES OUTPUT");

var server = RoomDamageReplay.ServerHash(package);
var worlds = new WorldCatalog(Path.Combine(package, "wwwroot"));
using var data = JsonDocument.Parse(File.ReadAllBytes(ledger));
var feed = data.RootElement;
if (server != feed.GetProperty("serverSha256").GetString())
    throw new InvalidDataException("Publication does not match the supplied poses.");
var world = new[] { "cinder-library", "saffron-tideworks" }
    .Select(worlds.Get).Single(w => w.MapRevision == feed.GetProperty("revision").GetString());
var poses = feed.GetProperty("poses");
var labels = feed.GetProperty("labels");
var lanes = poses.EnumerateObject().Select(p => p.Name[..p.Name.LastIndexOf('/')]).Distinct();
var records = new List<object>();
foreach (var lane in lanes)
{
    for (int offset = -550; offset <= 550; offset++)
    {
        int left = Math.Min(500, (offset + 550) / 50 * 50 - 550);
        var a = Endpoints(poses.GetProperty($"{lane}/{left}"));
        var b = Endpoints(poses.GetProperty($"{lane}/{left + 50}"));
        double fraction = (offset - left) / 50d;
        double Blend(double from, double to) => from + fraction * (to - from);
        var from = a.Start.Zip(b.Start, Blend).ToArray();
        var to = a.End.Zip(b.End, Blend).ToArray();
        double dx = to[0] - from[0], dz = to[2] - from[2];
        double metres = double.Hypot(dx, dz);
        var hit = world.TracePulse(from[0], from[1], from[2], dx / metres, dz / metres,
            (to[1] - from[1]) / metres, metres);
        if (offset % 50 == 0 && hit.HasValue == labels.GetProperty($"{lane}/{offset}").GetProperty("pulse").GetBoolean())
            throw new InvalidDataException($"Pulse disagrees with room at {lane}/{offset}.");
        records.Add(new { lane, offset, from, to, stop = hit?.Distance });
    }
}
File.WriteAllBytes(output, JsonSerializer.SerializeToUtf8Bytes(records));
Console.WriteLine($"{records.Count} finite traces, including {labels.EnumerateObject().Count()} original controls.");

static (double[] Start, double[] End) Endpoints(JsonElement pose)
{
    var p = pose.GetProperty("camera");
    var q = pose.GetProperty("actors").EnumerateArray().Single(a =>
        a.GetProperty("id").GetString() == pose.GetProperty("target").GetString());
    var (ux, uz) = Math.SinCos(p.GetProperty("yaw").GetDouble());
    double x = p.GetProperty("x").GetDouble(), z = p.GetProperty("z").GetDouble();
    double dx = q.GetProperty("x").GetDouble() - x, dz = q.GetProperty("z").GetDouble() - z;
    double h = p.GetProperty("torsoY").GetDouble(), dh = q.GetProperty("torsoY").GetDouble() - h;
    double along = dx * ux + dz * uz, side = dx * uz - dz * ux;
    double entry = along - Math.Sqrt(.45 * .45 - side * side);
    if (!double.IsFinite(entry) || entry <= 0)
        throw new InvalidDataException("Signed aim misses the target cylinder.");
    return ([x, h, z], [x + entry * ux, h + entry * dh / along, z + entry * uz]);
}
