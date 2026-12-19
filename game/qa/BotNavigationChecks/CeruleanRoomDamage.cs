internal static class CeruleanRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Lift = new(
        "lisbon", "mixedLift", 6,
        "Compare all 128 opening directions in full Fitter and Wayfinder rooms. " +
        "Repeat C8 against A3, A6 and A8 in both directions across nine model pairs and isolated Wayfinder duels. " +
        "Use 109 angles and four stance combinations. Compare the recipients in both publications.",
        (shooter, target) => (shooter, target) is ("c8", "a3" or "a6" or "a8") or ("a3" or "a6" or "a8", "c8"),
        IsolatePair: true);

    internal static bool Write(string before, string after, string output) =>
        OccupiedOpeningDamage.Write(before, after, output, typeof(CeruleanRoomDamage), nameof(Capture), Lift);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Lift);
}
