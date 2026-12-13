namespace PrismYard.Server;

internal sealed record ZoneDefinition(double X, double Z, double Radius)
{
    public bool Contains(double x, double z)
    {
        var dx = x - X;
        var dz = z - Z;
        return dx * dx + dz * dz <= Radius * Radius;
    }
}

internal static class ZoneCatalog
{
    private static readonly ZoneDefinition OpalBridge = new(0, 0, 3);
    private static readonly ZoneDefinition CinderReadingHall = new(-6, 4, 3);

    public static ZoneDefinition? ForWorld(string worldKey) => worldKey switch
    {
        "opal-viaduct" => OpalBridge,
        "cinder-library" => CinderReadingHall,
        _ => null
    };
}
