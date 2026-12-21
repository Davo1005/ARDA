using System.Security.Cryptography;
using System.Text;

namespace PrismYard.Server;

internal sealed record ArenaVersion(string MapId, string MapRevision)
{
    private const string DepotMapId = "prism-yard-tram-depot";
    // These two shared engine files were part of every archived map's v1 identity.
    // Keep their 54896 inputs while continuing to hash each world's current geometry and authored assets.
    private static readonly byte[] ArchivedArenaRenderer = Convert.FromHexString("8f3ebd1b09986b80b62237f4ae22b7bcab3867ec4cb747e686e9a7d21226e8f5");
    private static readonly byte[] ArchivedWorldRenderer = Convert.FromHexString("e895b23838d6b28ca5f4201a1561d9e415ba23ffc0580f7304d155db0eabecdd");
    private static readonly HashSet<string> ArchivedWorlds = new(StringComparer.Ordinal)
    {
        "depot", "observatory", "harbor", "kiln-arcade", "rain-gardens", "salt-archive", "tideglass-works",
        "reedline-conservatory", "opal-viaduct", "cinder-library", "saffron-tideworks", "cloudbell-conservatory",
        "kestrel-cableway"
    };

    public static ArenaVersion Create(string webRoot)
    {
        return new ArenaVersion(DepotMapId, ComputeRevision(webRoot, Arena.HalfSize, Arena.Blocks));
    }

    public static string ComputeRevision(string webRoot, double halfSize, IEnumerable<ArenaBlock> blocks)
    {
        var frontline = FrontlineLayout.LoadAll(webRoot).GetValueOrDefault("depot");
        return ComputeMapRevision(webRoot, "depot", DepotMapId, halfSize, blocks.Concat(frontline?.Cover ?? []),
            includesFrontline: frontline is not null);
    }

    internal static string ComputeMapRevision(string webRoot, string worldKey, string mapId,
        double halfSize, IEnumerable<ArenaBlock> blocks, byte[]? mapData = null, bool includesFrontline = false)
    {
        var geometryHash = ComputeGeometryHash(halfSize, blocks);
        using var manifest = new MemoryStream();
        using var writer = new BinaryWriter(manifest, Encoding.UTF8, leaveOpen: true);
        writer.Write("prism-yard.map.v1");
        writer.Write(mapId);
        writer.Write(Convert.FromHexString(geometryHash));
        if (mapData is not null)
        {
            // The renderer reads these same bytes for doors, room landmarks and spawn positions.
            writer.Write($"assets/maps/{worldKey}.json");
            writer.Write(SHA256.HashData(mapData));
        }

        // The base renderer also contains the Canvas fallback and procedural sky.
        var requiredScene = $"assets/worlds/{worldKey}/scene.js";
        var assetPaths = GetVisualAssetPaths(webRoot, worldKey, mapData is not null);
        if (includesFrontline)
        {
            assetPaths.UnionWith(["assets/frontlines.json", "assets/frontline-art.js", "assets/survey-craft.js", "assets/crew-marks.js",
                "assets/machine-panels.js", "assets/sector-profiles.js"]);
            if (worldKey is "depot" or "kestrel-cableway" or "cape-town")
            {
                assetPaths.Add("assets/relay-yard.js");
            }
            if (worldKey is "melbourne" or "rio-de-janeiro" or "lisbon")
            {
                assetPaths.Add("assets/signal-works.js");
            }
            if (worldKey == "observatory")
            {
                assetPaths.Add("assets/array-yard.js");
            }
            if (worldKey is "tokyo" or "opal-viaduct" or "saffron-tideworks")
            {
                assetPaths.Add("assets/dispatch-yard.js");
            }
            if (worldKey is "cinder-library" or "harbor" or "depot")
            {
                assetPaths.Add("assets/folio-works.js");
            }
            if (worldKey is "salt-archive" or "cinder-library" or "opal-viaduct" or "reedline-conservatory"
                or "cloudbell-conservatory" or "gyumri" or "seoul" or "tideglass-works" or "cape-town" or "saffron-tideworks")
            {
                assetPaths.Add("assets/outer-works.js");
            }
            if (worldKey == "kiln-arcade")
            {
                assetPaths.Add("assets/kiln-trolley.js");
            }
            if (worldKey == "cloudbell-conservatory")
            {
                assetPaths.Add("assets/glass-crown.js");
            }
            if (worldKey is "rain-gardens" or "kiln-arcade" or "marrakesh" or "cloudbell-conservatory")
            {
                assetPaths.Add("assets/canopy-works.js");
            }
        }
        foreach (var assetPath in assetPaths)
        {
            writer.Write(assetPath);
            var fullPath = Path.Combine(webRoot, assetPath);
            if (assetPath != "arena.js" && (assetPath != requiredScene || mapData is not null) && !File.Exists(fullPath))
            {
                writer.Write(false);
                continue;
            }

            using var asset = File.OpenRead(fullPath);
            writer.Write(true);
            var historicalInput = ArchivedWorlds.Contains(worldKey) ? assetPath switch
            {
                "arena.js" => ArchivedArenaRenderer,
                "world-renderer.js" => ArchivedWorldRenderer,
                _ => null
            } : null;
            writer.Write(historicalInput ?? SHA256.HashData(asset));
        }

        writer.Flush();
        return Convert.ToHexStringLower(SHA256.HashData(manifest.ToArray()));
    }

    public static string ComputeGeometryHash(double halfSize, IEnumerable<ArenaBlock> blocks)
    {
        var orderedBlocks = blocks.OrderBy(block => block.X)
            .ThenBy(block => block.Z)
            .ThenBy(block => block.W)
            .ThenBy(block => block.D)
            .ThenBy(block => block.H)
            .ToArray();

        using var geometry = new MemoryStream();
        using var writer = new BinaryWriter(geometry, Encoding.UTF8, leaveOpen: true);
        writer.Write("prism-yard.geometry.v1");
        WriteCoordinate(writer, halfSize);
        writer.Write(orderedBlocks.Length);
        foreach (var block in orderedBlocks)
        {
            WriteCoordinate(writer, block.X);
            WriteCoordinate(writer, block.Z);
            WriteCoordinate(writer, block.W);
            WriteCoordinate(writer, block.D);
            WriteCoordinate(writer, block.H);
        }

        writer.Flush();
        return Convert.ToHexStringLower(SHA256.HashData(geometry.ToArray()));
    }

    private static void WriteCoordinate(BinaryWriter writer, double value)
    {
        if (!double.IsFinite(value))
        {
            throw new ArgumentOutOfRangeException(nameof(value), value, "Hashing arena geometry requires finite coordinates and dimensions.");
        }

        // BinaryWriter emits little-endian IEEE 754. Both signs of zero describe the same position.
        writer.Write(value == 0d ? 0d : value);
    }

    private static SortedSet<string> GetVisualAssetPaths(string webRoot, string worldKey, bool usesSharedMap)
    {
        var assetRoot = worldKey == "depot" ? "assets/depot" : $"assets/worlds/{worldKey}";
        // Missing optional inputs get a presence bit: fallback and complete publications have distinct revisions.
        var paths = new SortedSet<string>(StringComparer.Ordinal)
        {
            "arena.js",
            "depot-renderer.js",
            $"{assetRoot}/skyline.webp"
        };
        // Older depot publications predate the shared scene loader. Their revision stays reproducible.
        if (File.Exists(Path.Combine(webRoot, "world-renderer.js")))
        {
            paths.Add("world-renderer.js");
        }

        if (worldKey == "depot")
        {
            paths.Add("assets/depot/surfaces.webp");
            const string boarding = "assets/depot/boarding.json";
            if (File.Exists(Path.Combine(webRoot, boarding))) paths.Add(boarding);
        }
        else
        {
            paths.Add($"{assetRoot}/scene.js");
            paths.Add("assets/depot/geometry.js");
        }

        if (usesSharedMap)
        {
            // The authored maps ship with one shared indoor-scene renderer.
            paths.Add("assets/worlds/interior-scene.js");
        }

        // Only scenes that use the new landmarks depend on their shared drawings and camera positions.
        if (File.Exists(Path.Combine(webRoot, assetRoot, "scenic-detail.js")))
        {
            paths.Add("assets/worlds/scenic-detail-geometry.js");
            paths.Add("assets/worlds/arena-scenic-views.js");
        }
        else if (!ArchivedWorlds.Contains(worldKey))
        {
            var scenePath = Path.Combine(webRoot, assetRoot, "scene.js");
            if (File.Exists(scenePath) && File.ReadAllText(scenePath).Contains("../city-street-details.js", StringComparison.Ordinal))
            {
                paths.Add("assets/worlds/city-street-details.js");
                paths.Add("assets/worlds/city-scenic-views.js");
            }
        }

        var directory = Path.Combine(webRoot, assetRoot);
        // These workshops share Lisbon’s lettering. Older editions did not use it.
        if ((worldKey == "kiln-arcade" && File.Exists(Path.Combine(directory, "mosaic-workshop.js"))) ||
            (worldKey == "montreal" && File.Exists(Path.Combine(directory, "transom-studio.js"))))
        {
            paths.Add("assets/worlds/lisbon/painted-letters.js");
        }

        if (Directory.Exists(directory))
        {
            foreach (var file in Directory.EnumerateFiles(directory, "*", SearchOption.AllDirectories))
            {
                var extension = Path.GetExtension(file);
                // HTTP compression in a publish directory does not change the decoded scene.
                if (extension is ".js" or ".mjs" or ".webp" || (usesSharedMap && extension is not (".br" or ".gz")))
                {
                    paths.Add(Path.GetRelativePath(webRoot, file).Replace(Path.DirectorySeparatorChar, '/'));
                }
            }
        }

        return paths;
    }
}
