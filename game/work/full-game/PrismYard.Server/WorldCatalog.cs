using System.Text.Json;

namespace PrismYard.Server;

internal sealed class WorldCatalog
{
    public WorldCatalog(string webRoot)
    {
        var frontlines = FrontlineLayout.LoadAll(webRoot);
        var platform = BoardingLine(webRoot);
        List<WorldDefinition> worlds =
        [
            new(webRoot, "depot", "Prism Yard", "prism-yard-tram-depot", Arena.HalfSize, Arena.Blocks,
                [(platform, -8), (-2.5, -9), (2.5, -9), (-7, -9), (7, -9), (-11, -11), (11, -11), (platform, -13)], frontlines.GetValueOrDefault("depot")),
            File.Exists(Path.Combine(webRoot, "assets", "maps", "observatory.json"))
                ? SharedWorldMap.LoadWithFrontline(webRoot, "observatory", frontlines.GetValueOrDefault("observatory"))
                : new(webRoot, "observatory", "Alpine Observatory", "prism-yard-observatory", 15,
                    [
                        new(5.5, 0, 7, 7, 6.02),       // Telescope dome
                        new(-6.25, -1, 4.5, 7, 4.055) // Instrument service house
                    ],
                    [(0, -10), (-5, -10), (5, -10), (-10, -10), (10, -10), (-12, -12), (12, -12), (0, -13)], frontlines.GetValueOrDefault("observatory")),
            File.Exists(Path.Combine(webRoot, "assets", "maps", "harbor.json"))
                ? SharedWorldMap.LoadWithFrontline(webRoot, "harbor", frontlines.GetValueOrDefault("harbor"))
                : new(webRoot, "harbor", "Harbor", "prism-yard-harbor", 15,
                    [
                        new(-10, 0, 6, 7, 4.85),      // Quayside service building
                        new(6, -5, 2.4, 2, 1.55),
                        new(6, 5, 2.4, 2, 1.55)
                    ],
                    [(0, -8), (-4, -10), (4, -10), (-8, -11), (8, -11), (-12, -13), (12, -13), (0, -13)], frontlines.GetValueOrDefault("harbor"))
        ];
        worlds.AddRange(SharedWorldMap.LoadCatalog(webRoot, frontlines));
        Worlds = worlds.AsReadOnly();
    }

    // Older publications put the lead and rear seats directly on the live rail.
    // Read the same boarding stripe as the client so archived tours can be replayed.
    private static double BoardingLine(string webRoot)
    {
        var path = Path.Combine(webRoot, "assets", "depot", "boarding.json");
        if (!File.Exists(path)) return 0;
        using var data = JsonDocument.Parse(File.ReadAllBytes(path));
        var x = data.RootElement.GetProperty("x").GetDouble();
        if (!double.IsFinite(x) || Math.Abs(x) > Arena.HalfSize - Arena.PlayerRadius)
            throw new InvalidDataException($"Boarding line outside the yard in {path}.");
        return x;
    }

    public IReadOnlyList<WorldDefinition> Worlds { get; }

    public WorldDefinition Get(string worldKey) =>
        Worlds.FirstOrDefault(world => world.Key == worldKey)
        ?? throw new ArgumentOutOfRangeException(nameof(worldKey), worldKey, "Selecting a world requires a catalog key.");
}

internal sealed partial class WorldDefinition
{
    private readonly IReadOnlyList<WorldSpawn> cyanSpawns;
    private readonly IReadOnlyList<WorldSpawn> amberSpawns;

    internal WorldDefinition(string webRoot, string key, string name, string mapId, double halfSize,
        IReadOnlyList<ArenaBlock> blocks, IReadOnlyList<(double X, double Z)> cyanSpawns, FrontlineLayout? frontline = null)
        : this(webRoot, key, name, mapId, halfSize, blocks,
            cyanSpawns.Select(p => new WorldSpawn(p.X, p.Z, 0)).ToArray(),
            cyanSpawns.Select(p => new WorldSpawn(p.X, -p.Z, Math.PI)).ToArray(), null, frontline: frontline)
    {
    }

    internal WorldDefinition(string webRoot, string key, string name, string mapId, double halfSize,
        IReadOnlyList<ArenaBlock> blocks, IReadOnlyList<WorldSpawn> cyanSpawns, IReadOnlyList<WorldSpawn> amberSpawns,
        byte[]? mapData, IReadOnlyList<WalkSurface>? walkSurfaces = null, IReadOnlyList<MapRoom>? rooms = null,
        FrontlineLayout? frontline = null)
    {
        Key = key;
        Name = name;
        MapId = mapId;
        HalfSize = halfSize;
        frontline?.Validate(key, halfSize);
        Frontline = frontline;
        blockData = [.. blocks, .. frontline?.Cover ?? []];
        Blocks = Array.AsReadOnly(blockData);
        surfaceData = [.. walkSurfaces ?? [], .. frontline?.WalkSurfaces ?? []];
        WalkSurfaces = Array.AsReadOnly(surfaceData);
        Rooms = Array.AsReadOnly(rooms?.ToArray() ?? []);
        foreach (var surface in WalkSurfaces)
        {
            if (surface is null || !surface.IsValid(halfSize))
            {
                throw new InvalidDataException($"Loading {key} found an invalid walk surface: {surface}.");
            }
        }
        pulseSurfaces = [.. frontline?.WalkSurfaces ?? [],
            .. (walkSurfaces ?? []).Where(surface => surface.BlocksPulse)];
        this.cyanSpawns = Array.AsReadOnly(cyanSpawns.ToArray());
        this.amberSpawns = Array.AsReadOnly(amberSpawns.ToArray());
        MapRevision = ArenaVersion.ComputeMapRevision(webRoot, key, mapId, halfSize, Blocks, mapData, frontline is not null);
    }

    public string Key { get; }
    public string Name { get; }
    public string MapId { get; }
    public string MapRevision { get; }
    public double HalfSize { get; }
    // The public views and the sweep loops share the same immutable layout.
    private readonly ArenaBlock[] blockData;
    private readonly WalkSurface[] surfaceData;
    internal ReadOnlySpan<ArenaBlock> SweepBlocks => blockData;
    public IReadOnlyList<ArenaBlock> Blocks { get; }
    internal FrontlineLayout? Frontline { get; }
    public IReadOnlyList<MapRoom> Rooms { get; }

    public (double X, double Z, double Yaw) Spawn(string team, int slot)
    {
        var point = team switch
        {
            "cyan" => cyanSpawns[slot],
            "amber" => amberSpawns[slot],
            _ => throw new ArgumentOutOfRangeException(nameof(team), team, "Spawning requires cyan or amber.")
        };
        return (point.X, point.Z, point.Yaw);
    }

    public bool CanOccupy(double x, double z) => Arena.CanOccupy(x, z, HalfSize, Blocks,
        WalkSurfaces.Count == 0 ? double.NegativeInfinity : GroundHeight(x, z));

    public bool PulseReaches(Player source, Player target) => PulseReaches(source, target, source.Yaw);

    internal bool PulseReaches(Player source, Player target, double yaw)
    {
        var (dx, dz) = Math.SinCos(yaw);
        if (!Arena.TryTargetDistance(source, target, dx, dz, out var distance, out var center)) return false;
        var slope = center > 1e-8 ? (target.TorsoY - source.TorsoY) / center : 0;
        return TracePulse(source.X, source.TorsoY, source.Z, dx, dz, slope, distance) == null;
    }
}
