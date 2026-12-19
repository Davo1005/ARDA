internal static class ReedlineRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Garden = new(
        "reedline-conservatory", "mixedGarden", 4,
        "Test all 128 opening directions in occupied Fitter and Wayfinder rooms. " +
        "For C4 with A8 and A7 with C6, repeat both directions with all nine model pairs " +
        "and an isolated Wayfinder duel. Sweep 109 angles in all four stance pairs. " +
        "Reject interceptions and damage on the four guarded directions.",
        (shooter, target) => (shooter, target) is ("c4", "a8") or ("a8", "c4") or
                                                 ("a7", "c6") or ("c6", "a7"),
        IsolatePair: true, RequireNoInterceptions: true, RequireMixedPairSafe: true);

    internal static bool Write(string oldPublication, string newPublication, string output) =>
        OccupiedOpeningDamage.Write(oldPublication, newPublication, output, typeof(ReedlineRoomDamage), nameof(Capture), Garden);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Garden);
}
