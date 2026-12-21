using System.Text.Json;
using System.Text.Json.Serialization;

namespace PrismYard.Server;

internal sealed record ClientCommand(string? Type, double? Forward, double? Strafe, double? Yaw, int? Slot = null,
    string? Command = null, long? Sequence = null, bool Crouch = false, bool Sprint = false)
{
    // Echoed from the last room snapshot. Older clients omit this field.
    public long? SeenTimeMs { get; init; }
    public int? SeenSpawn { get; init; }
    public int? SeenSlot { get; init; }
    public int? SeenEquip { get; init; }

    [JsonExtensionData]
    public Dictionary<string, JsonElement>? ExtraFields { get; init; }

    public bool TryGetMovement(out double forward, out double strafe, out double yaw)
    {
        forward = Forward ?? double.NaN;
        strafe = Strafe ?? double.NaN;
        yaw = Yaw ?? double.NaN;
        return Type == "input" && double.IsFinite(forward) && double.IsFinite(strafe) && double.IsFinite(yaw);
    }
}
