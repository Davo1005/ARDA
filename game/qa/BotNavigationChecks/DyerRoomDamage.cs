using PrismYard.Server;

internal static class DyerRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Terrace = new(
        "marrakesh", "mixedTerrace", 3,
        "Test all 128 opening directions in full Fitter and Wayfinder rooms. " +
        "Repeat A7 to C3 and C7 and A5 to C5 with nine model pairs and in Wayfinder duels. " +
        "Use 109 angles and four stance combinations. Reject transfers and any hit on these lines.",
        (shooter, target) => (shooter, target) is ("a7", "c3" or "c7") or ("a5", "c5"),
        IsolatePair: true, RequireNoInterceptions: true, RequireMixedPairSafe: true);

    internal static bool Write(string oldPublication, string newPublication, string output)
    {
        var world = new WorldCatalog(Path.Combine(newPublication, "wwwroot")).Get("marrakesh");
        CheckLanding(world);
        return OccupiedOpeningDamage.Write(oldPublication, newPublication, output, typeof(DyerRoomDamage), nameof(Capture), Terrace);
    }

    private static void CheckLanding(WorldDefinition world)
    {
        if (world.WalkSurfaces.Count(s => s.BlocksPulse) != 3)
            throw new InvalidDataException("Expected only the masonry terrace to be solid.");

        // At half height both slopes meet the ray exactly halfway along.
        // A horizontal sight over the crest and shots along the side paths stay open.
        foreach (var (z, dz, metres) in new[] { (-15, 1, 7d), (17, -1, 6d) })
        {
            var hit = world.TracePulse(8, 1.5, z, 0, dz, 0, 32);
            if (hit is null || Math.Abs(hit.Value.Distance - metres) > 1e-6 ||
                world.TracePulse(8, 3.1, z, 0, dz, 0, 32) != null)
                throw new InvalidDataException("Unexpected terrace slope contact.");
        }
        var landing = world.TracePulse(5, 1.5, 2, 1, 0, 0, 6);
        if (landing is null || Math.Abs(landing.Value.Distance - .6) > 1e-6 ||
            world.TracePulse(5, 3.1, 2, 1, 0, 0, 6) != null ||
            world.TracePulse(5, 1.5, -15, 0, 1, 0, 32) != null ||
            world.TracePulse(11, 1.5, -15, 0, 1, 0, 32) != null)
            throw new InvalidDataException("Unexpected landing or side-lane contact.");
    }

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Terrace);
}
