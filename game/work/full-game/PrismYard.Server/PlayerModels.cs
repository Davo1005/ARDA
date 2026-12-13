namespace PrismYard.Server;

internal static class PlayerModels
{
    public const string Default = "fitter";

    public static bool IsSupported(string? modelId) => modelId is Default or "signal" or "wayfinder";
}
