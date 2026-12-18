using System.Text.Json;

namespace PrismYard.Server;

internal sealed record FrontlineLayout(ArenaBlock[] Cover, WalkSurface[] WalkSurfaces)
{
    private static readonly JsonSerializerOptions JsonOptions = new(JsonSerializerDefaults.Web)
    {
        RespectRequiredConstructorParameters = true
    };

    internal static IReadOnlyDictionary<string, FrontlineLayout> LoadAll(string webRoot)
    {
        var path = Path.Combine(webRoot, "assets", "frontlines.json");
        if (!File.Exists(path))
        {
            return new Dictionary<string, FrontlineLayout>();
        }
        using var stream = File.OpenRead(path);
        return JsonSerializer.Deserialize<Dictionary<string, FrontlineLayout>>(stream, JsonOptions)
            ?? throw new InvalidDataException($"Loading {path} returned an empty document.");
    }

    internal void Validate(string world, double halfSize)
    {
        if (Cover is null || WalkSurfaces is null)
        {
            throw new InvalidDataException($"Loading {world} requires both cover and walk surfaces.");
        }
        foreach (var block in Cover)
        {
            if (block is null || !(block.W > 0 && block.D > 0 && block.H > 0 && double.IsFinite(block.H)
                && Math.Abs(block.X) + block.W / 2 <= halfSize && Math.Abs(block.Z) + block.D / 2 <= halfSize))
            {
                throw new InvalidDataException($"Loading {world} found invalid cover geometry: {block}.");
            }
        }
    }
}
