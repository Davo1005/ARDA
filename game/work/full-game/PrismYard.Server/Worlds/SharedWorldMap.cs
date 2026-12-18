using System.Text.Json;

namespace PrismYard.Server;

internal readonly record struct WorldSpawn(double X, double Z, double Yaw);
internal sealed record MapRoom(string Id, double X, double Z);
internal sealed record TeamSpawns(WorldSpawn[] Cyan, WorldSpawn[] Amber);

internal sealed record SharedWorldMap(string Key, string Name, string MapId, double HalfSize,
    ArenaBlock[] Blocks, TeamSpawns Spawns, WalkSurface[]? WalkSurfaces = null, MapRoom[]? Rooms = null)
{
    private static readonly string[] CatalogKeys =
    [
        "kiln-arcade", "rain-gardens", "salt-archive", "tideglass-works", "reedline-conservatory",
        "opal-viaduct", "cinder-library", "saffron-tideworks", "cloudbell-conservatory",
        "kestrel-cableway"
    ];

    private static readonly JsonSerializerOptions JsonOptions = new(JsonSerializerDefaults.Web)
    {
        RespectRequiredConstructorParameters = true
    };

    internal static IEnumerable<WorldDefinition> LoadAll(string webRoot) =>
        LoadCatalog(webRoot, FrontlineLayout.LoadAll(webRoot));

    internal static IEnumerable<WorldDefinition> LoadCatalog(string webRoot, IReadOnlyDictionary<string, FrontlineLayout> frontlines)
    {
        var directory = Path.Combine(webRoot, "assets", "maps");
        if (!Directory.Exists(directory))
        {
            yield break;
        }

        // City releases can arrive separately. Advertise each only once its map and scene ship together.
        var catalogPath = Path.Combine(webRoot, "assets", "cities.json");
        using var catalog = JsonDocument.Parse(File.ReadAllBytes(catalogPath));
        var cities = catalog.RootElement.EnumerateObject().Select(city => city.Name).Where(key =>
            File.Exists(Path.Combine(directory, key + ".json")) &&
            File.Exists(Path.Combine(webRoot, "assets", "worlds", key, "scene.js")));
        foreach (var key in CatalogKeys.Concat(cities))
        {
            yield return LoadWithFrontline(webRoot, key, frontlines.GetValueOrDefault(key));
        }
    }

    internal static WorldDefinition Load(string webRoot, string key) =>
        LoadWithFrontline(webRoot, key, FrontlineLayout.LoadAll(webRoot).GetValueOrDefault(key));

    internal static WorldDefinition LoadWithFrontline(string webRoot, string key, FrontlineLayout? frontline)
    {
        var path = Path.Combine(webRoot, "assets", "maps", key + ".json");
        var bytes = File.ReadAllBytes(path);
        var map = JsonSerializer.Deserialize<SharedWorldMap>(bytes, JsonOptions)
            ?? throw new InvalidDataException($"Loading the world from {path} returned an empty map.");
        if (map.Key != key || map.MapId != $"prism-yard-{key}")
        {
            throw new InvalidDataException($"Loading {path} requires a matching filename, world key and map ID.");
        }

        var world = new WorldDefinition(webRoot, map.Key, map.Name, map.MapId, map.HalfSize, map.Blocks,
            map.Spawns.Cyan, map.Spawns.Amber, bytes, map.WalkSurfaces, map.Rooms, frontline);
        map.CheckSpawns(world);
        return world;
    }

    private void CheckSpawns(WorldDefinition world)
    {
        if (Spawns.Cyan.Length != 8 || Spawns.Amber.Length != 8)
        {
            throw new InvalidDataException($"Loading {Key} requires eight spawn points per team.");
        }

        var occupied = new List<WorldSpawn>(16);
        foreach (var spawn in Spawns.Cyan.Concat(Spawns.Amber))
        {
            if (!world.CanOccupy(spawn.X, spawn.Z) || !double.IsFinite(spawn.Yaw)
                || occupied.Any(other => double.Hypot(other.X - spawn.X, other.Z - spawn.Z) < 2 * Arena.PlayerRadius))
            {
                throw new InvalidDataException($"Loading {Key} found an obstructed or overlapping spawn at {spawn}.");
            }
            occupied.Add(spawn);
        }
    }
}
