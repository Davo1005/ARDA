using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var publication = Path.GetFullPath(args[0]);
var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("lisbon");
var server = SHA256.HashData(File.ReadAllBytes(typeof(Player).Assembly.Location));
var requested = SHA256.HashData(File.ReadAllBytes(Path.Combine(publication, "PrismYard.Server.dll")));
if (!server.SequenceEqual(requested)) throw new InvalidDataException("Loaded the wrong server for the lamp replay.");
var segments = JsonSerializer.Deserialize<double[][][]>(File.ReadAllBytes(args[1]))!;
var results = segments.Select(pair => new[] { FirstBlock(pair[0], pair[1]), FirstBlock(pair[1], pair[0]) }).ToArray();
File.WriteAllBytes(args[2], JsonSerializer.SerializeToUtf8Bytes(new
{
    revision = world.MapRevision,
    assembly = Convert.ToHexStringLower(server),
    results
}));

int FirstBlock(double[] start, double[] end)
{
    var distance = double.Hypot(end[0] - start[0], end[2] - start[2]);
    var dx = (end[0] - start[0]) / distance;
    var dz = (end[2] - start[2]) / distance;
    var slope = (end[1] - start[1]) / distance;
    var hit = world.TracePulse(start[0], start[1], start[2], dx, dz, slope, distance)
        ?? throw new InvalidDataException("An archived blocked lamp segment is now clear.");
    var x = start[0] + hit.Distance * dx;
    var z = start[2] + hit.Distance * dz;
    // A hit can also be on a ramp. Require a single matching block face
    // before assigning a block number to a contact from the server.
    const double tolerance = 1e-7;
    var faces = new List<int>();
    for (var i = 0; i < world.Blocks.Count; i++)
    {
        var block = world.Blocks[i];
        var xGap = Math.Abs(x - block.X) - block.W / 2;
        var zGap = Math.Abs(z - block.Z) - block.D / 2;
        if (xGap <= tolerance && zGap <= tolerance &&
            (Math.Abs(xGap) <= tolerance || Math.Abs(zGap) <= tolerance))
            faces.Add(i);
    }
    if (faces.Count != 1)
        throw new InvalidDataException($"Cannot assign contact at {x}, {z} to a unique face.");
    return faces[0];
}
