internal static class CinderRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Library = new(
        "cinder-library", "mixedBooks", 4,
        "Test all 128 opening directions in occupied Fitter and Wayfinder rooms. " +
        "For A6 with C7 and C8, repeat both directions with all nine model pairs " +
        "and an isolated Wayfinder duel. Sweep 109 angles in all four stance pairs. " +
        "Reject interceptions and damage on any of the four guarded directions.",
        (shooter, target) => (shooter == "a6" && target is "c7" or "c8") ||
                             (target == "a6" && shooter is "c7" or "c8"),
        IsolatePair: true, RequireNoInterceptions: true, RequireMixedPairSafe: true);

    internal static bool Write(string oldPublication, string newPublication, string output) =>
        OccupiedOpeningDamage.Write(oldPublication, newPublication, output, typeof(CinderRoomDamage), nameof(Capture), Library);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Library);
}
