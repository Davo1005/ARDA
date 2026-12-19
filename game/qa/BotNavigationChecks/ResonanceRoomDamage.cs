internal static class ResonanceRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Radio = new(
        "rio-de-janeiro", "mixedRadio", 4,
        "Test all 128 opening directions in full Fitter and Wayfinder rooms. " +
        "Repeat C6 and C2 against A1 in both directions with nine model pairs and in Wayfinder duels. " +
        "Use 109 angles and four stance combinations. Compare every victim across builds.",
        (shooter, target) => (shooter, target) is ("a1", "c6" or "c2") or ("c6" or "c2", "a1"),
        IsolatePair: true);

    internal static bool Write(string before, string after, string output) =>
        OccupiedOpeningDamage.Write(before, after, output, typeof(ResonanceRoomDamage), nameof(Capture), Radio);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Radio);
}
