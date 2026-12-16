namespace PrismYard.Server;

internal sealed class WorldCatalog
{
    public WorldCatalog(string webRoot)
    {
        List<WorldDefinition> worlds =
        [
            new(webRoot, "depot", "Prism Yard", "prism-yard-tram-depot", Arena.HalfSize, Arena.Blocks,
                [(0, -8), (-2.5, -9), (2.5, -9), (-7, -9), (7, -9), (-11, -11), (11, -11), (0, -13)]),
            File.Exists(Path.Combine(webRoot, "assets", "maps", "observatory.json"))
                ? SharedWorldMap.Load(webRoot, "observatory")
                : new(webRoot, "observatory", "Alpine Observatory", "prism-yard-observatory", 15,
                    [
                        new(5.5, 0, 7, 7, 6.02),       // Telescope dome
                        new(-6.25, -1, 4.5, 7, 4.055) // Instrument service house
                    ],
                    [(0, -10), (-5, -10), (5, -10), (-10, -10), (10, -10), (-12, -12), (12, -12), (0, -13)]),
            File.Exists(Path.Combine(webRoot, "assets", "maps", "harbor.json"))
                ? SharedWorldMap.Load(webRoot, "harbor")
                : new(webRoot, "harbor", "Harbor", "prism-yard-harbor", 15,
                    [
                        new(-10, 0, 6, 7, 4.85),      // Quayside service building
                        new(6, -5, 2.4, 2, 1.55),
                        new(6, 5, 2.4, 2, 1.55)
                    ],
                    [(0, -8), (-4, -10), (4, -10), (-8, -11), (8, -11), (-12, -13), (12, -13), (0, -13)])
        ];
        worlds.AddRange(SharedWorldMap.LoadAll(webRoot));
        Worlds = worlds.AsReadOnly();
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
        IReadOnlyList<ArenaBlock> blocks, IReadOnlyList<(double X, double Z)> cyanSpawns)
        : this(webRoot, key, name, mapId, halfSize, blocks,
            cyanSpawns.Select(p => new WorldSpawn(p.X, p.Z, 0)).ToArray(),
            cyanSpawns.Select(p => new WorldSpawn(p.X, -p.Z, Math.PI)).ToArray(), null)
    {
    }

    internal WorldDefinition(string webRoot, string key, string name, string mapId, double halfSize,
        IReadOnlyList<ArenaBlock> blocks, IReadOnlyList<WorldSpawn> cyanSpawns, IReadOnlyList<WorldSpawn> amberSpawns,
        byte[]? mapData, IReadOnlyList<WalkSurface>? walkSurfaces = null, IReadOnlyList<MapRoom>? rooms = null)
    {
        Key = key;
        Name = name;
        MapId = mapId;
        HalfSize = halfSize;
        Blocks = Array.AsReadOnly(blocks.ToArray());
        WalkSurfaces = Array.AsReadOnly(walkSurfaces?.ToArray() ?? []);
        Rooms = Array.AsReadOnly(rooms?.ToArray() ?? []);
        foreach (var surface in WalkSurfaces)
        {
            if (surface is null || !surface.IsValid(halfSize))
            {
                throw new InvalidDataException($"Loading {key} found an invalid walk surface: {surface}.");
            }
        }
        this.cyanSpawns = Array.AsReadOnly(cyanSpawns.ToArray());
        this.amberSpawns = Array.AsReadOnly(amberSpawns.ToArray());
        MapRevision = ArenaVersion.ComputeMapRevision(webRoot, key, mapId, halfSize, Blocks, mapData);
    }

    public string Key { get; }
    public string Name { get; }
    public string MapId { get; }
    public string MapRevision { get; }
    public double HalfSize { get; }
    public IReadOnlyList<ArenaBlock> Blocks { get; }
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

    public bool PulseReaches(Player source, Player target) => Arena.PulseReaches(source, target, Blocks);
}
