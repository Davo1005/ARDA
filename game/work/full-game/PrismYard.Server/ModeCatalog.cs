namespace PrismYard.Server;

internal static class MatchPlatforms
{
    // The deployed browser entry determines this value for matchmaking and rating writes.
    internal const string Web = "web";
}

internal sealed record PlayMode(string Key, string Name);

internal static class ModeCatalog
{
    internal static IReadOnlyList<PlayMode> Modes { get; } = Array.AsReadOnly<PlayMode>(
    [
        new("casual", "Casual Team PvP"),
        new("ranked", "Ranked 5v5"),
        new("zone-control", "Zone Control"),
        new("relay-run", "Relay Run"),
        new("gun-game", "Gun Game")
    ]);

    internal static bool Supports(string mode) => mode == "classic" || Modes.Any(choice => choice.Key == mode);
}
