internal static class SaltRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Archive = new(
        "salt-archive", "mixedDrawer", 3,
        "Test all 128 opening directions in occupied Fitter and Wayfinder rooms. " +
        "For C5 to A8 and both directions between C8 and A8, repeat all nine model pairs " +
        "with bystanders and an isolated Wayfinder duel. Sweep 109 angles in all four stance pairs. " +
        "Reject interceptions and any of these three openings in the new publication.",
        (shooter, target) => (shooter is "c8" or "c5" && target == "a8") ||
                             (shooter == "a8" && target == "c8"),
        IsolatePair: true, RequireNoInterceptions: true, RequireMixedPairSafe: true);

    internal static bool Write(string oldPublication, string newPublication, string output) =>
        OccupiedOpeningDamage.Write(oldPublication, newPublication, output, typeof(SaltRoomDamage), nameof(Capture), Archive);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Archive);
}
