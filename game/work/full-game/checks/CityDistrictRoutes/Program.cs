using System.Diagnostics;
using System.Security.Cryptography;
using System.Text.Json;

if (args is ["--dispatch-access", var accessBaseline, var accessCandidate, var accessReport])
{
    DispatchAccess.Check(accessBaseline, accessCandidate, accessReport);
    return 0;
}

if (args is ["--canopy-access", var canopyPublication, var canopyReport])
{
    DispatchAccess.CheckCanopy(canopyPublication, canopyReport);
    return 0;
}

if (args is ["--folio-access", var folioPublication, var folioReport])
{
    FolioAccess.Check(folioPublication, folioReport);
    return 0;
}

if (args is ["--balance", var basePublication, var currentPublication, var metricsOutput])
{
    CompetitiveBalance.Measure(basePublication, currentPublication, metricsOutput);
    return 0;
}

if (args.Length is 2 or 3 && args[0] == "--frontlines")
{
    FrontlineRoutes.Check(args[1], args.Length == 3 ? args[2] : null);
    return 0;
}

if (args is ["--places", var placesPublication])
{
    PlaceRoutes.Check(placesPublication);
    return 0;
}

if (args is ["--houses", var publication])
{
    ResidentialRoutes.Check(publication);
    return 0;
}

if (args is ["--compare", var previous, var candidate, var comparison])
{
    await AreaComparison.Write(previous, candidate, comparison);
    return 0;
}

if (args.Length is not (5 or 6 or 7) || (args.Length == 7 && args[5] != "--probe"))
{
    Console.Error.WriteLine("Usage: CityDistrictRoutes --houses|--places|--frontlines <published directory> OR CityDistrictRoutes <origin|offline> <server.dll> <wwwroot> <city> <receipt.json> [raised-stop | --probe district-layout.json]");
    Console.Error.WriteLine("       CityDistrictRoutes --dispatch-access <prior publication> <current publication> <report.json>");
    Console.Error.WriteLine("       CityDistrictRoutes --canopy-access <publication> <report.json>");
    Console.Error.WriteLine("       CityDistrictRoutes --folio-access <publication> <report.json>");
    return 2;
}

var origin = args[0];
var dll = Path.GetFullPath(args[1]);
var webRoot = Path.GetFullPath(args[2]);
var city = args[3];
var webJson = new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true };
var physics = new ServerPhysics(dll, webRoot, city);
var revision = ServerPhysics.Property<string>(physics.World, "MapRevision");
using var http = origin == "offline" ? null : new HttpClient { BaseAddress = new Uri(origin) };
var hashes = new Dictionary<string, string>();

async Task<byte[]> ReadAsset(string path)
{
    var bytes = await File.ReadAllBytesAsync(Path.Combine(webRoot, path));
    if (http != null)
    {
        var served = await http.GetByteArrayAsync("/" + path);
        if (!bytes.AsSpan().SequenceEqual(served))
        {
            throw new InvalidDataException($"GET /{path} differs from the local package.");
        }
    }
    hashes[path] = Convert.ToHexStringLower(SHA256.HashData(bytes));
    return bytes;
}

var mapBytes = await ReadAsset($"assets/maps/{city}.json");
using var mapDocument = JsonDocument.Parse(mapBytes);
var map = mapDocument.RootElement;
if (map.GetProperty("key").GetString() != city)
{
    throw new InvalidDataException($"Expected the map for {city}.");
}
if (http != null)
{
    var path = "/api/arena?world=" + Uri.EscapeDataString(city);
    var bytes = await http.GetByteArrayAsync(path);
    hashes[path] = Convert.ToHexStringLower(SHA256.HashData(bytes));
    using var arenaDocument = JsonDocument.Parse(bytes);
    var arena = arenaDocument.RootElement;
    if (arena.GetProperty("world").GetString() != city || arena.GetProperty("mapRevision").GetString() != revision
        || arena.GetProperty("mapId").GetString() != map.GetProperty("mapId").GetString() || arena.GetProperty("halfSize").GetDouble() != physics.HalfSize)
    {
        throw new InvalidDataException($"The package and {origin}{path} disagree on the world, size or revision.");
    }
    var blocks = JsonSerializer.SerializeToElement(ServerPhysics.Property<object>(physics.World, "Blocks"), webJson);
    if (!JsonElement.DeepEquals(blocks, arena.GetProperty("blocks")))
    {
        throw new InvalidDataException($"The package and {origin}{path} have different collision blocks.");
    }
    var surfaces = physics.World.GetType().GetProperty("WalkSurfaces")?.GetValue(physics.World);
    if (surfaces != null || arena.TryGetProperty("walkSurfaces", out _))
    {
        if (!arena.TryGetProperty("walkSurfaces", out var served)
            || !JsonElement.DeepEquals(JsonSerializer.SerializeToElement(surfaces, webJson), served))
        {
            throw new InvalidDataException($"The package and {origin}{path} have different walkSurfaces.");
        }
    }
}

Stop[] probes = [];
static Stop[] ProbeStops(JsonElement layout) => layout.GetProperty("routes").EnumerateObject()
    .SelectMany(route => route.Value.EnumerateArray().Select(Stop.Read)).ToArray();
object? routes = null;
JsonElement? overhead = null;
if (args.Length == 6)
{
    var dir = $"assets/worlds/{city}";
    var layoutBytes = await ReadAsset(dir + "/district-layout.json");
    using var layout = JsonDocument.Parse(layoutBytes);
    probes = ProbeStops(layout.RootElement);
    routes = RouteCheck.Run(physics, layout.RootElement, args[5]);
    await ReadAsset(dir + "/district.js");
    await ReadAsset("assets/depot/geometry.js");
    var start = new ProcessStartInfo("node") { RedirectStandardOutput = true, UseShellExecute = false };
    start.ArgumentList.Add(Path.Combine(AppContext.BaseDirectory, "overhead.mjs"));
    start.ArgumentList.Add(webRoot);
    start.ArgumentList.Add(city);
    start.ArgumentList.Add(physics.Radius.ToString(System.Globalization.CultureInfo.InvariantCulture));
    using var probe = Process.Start(start) ?? throw new IOException("Could not start the ceiling mesh check.");
    var output = await probe.StandardOutput.ReadToEndAsync();
    await probe.WaitForExitAsync();
    if (probe.ExitCode != 0)
    {
        throw new InvalidDataException($"Ceiling mesh verification failed for {city}.");
    }
    overhead = JsonSerializer.Deserialize<JsonElement>(output);
}
else if (args.Length == 7)
{
    var probeBytes = await File.ReadAllBytesAsync(args[6]);
    hashes["comparisonProbeLayout"] = Convert.ToHexStringLower(SHA256.HashData(probeBytes));
    using var layout = JsonDocument.Parse(probeBytes);
    probes = ProbeStops(layout.RootElement);
}
var area = ReachableArea.Measure(physics, physics.Spawn().Feet, probes);
using var dllFile = File.OpenRead(dll);
var receipt = new { origin, city, revision, dllSha256 = Convert.ToHexStringLower(await SHA256.HashDataAsync(dllFile)),
    assetsSha256 = hashes, area, routes, overhead, execution = "Local server Player.Move at 60 Hz; HTTP identity checked when an origin is supplied." };
var receiptPath = Path.GetFullPath(args[4]);
Directory.CreateDirectory(Path.GetDirectoryName(receiptPath)!);
await File.WriteAllTextAsync(receiptPath, JsonSerializer.Serialize(receipt, webJson));
Console.WriteLine($"PASS {city} {origin} {revision} {receiptPath}");
return 0;
