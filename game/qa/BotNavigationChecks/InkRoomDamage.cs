internal static class InkRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Press = new(
        "melbourne", "mixedStreet", 1,
        "Test all 128 opening directions in occupied Fitter and Wayfinder rooms. " +
        "For A6 aiming at C6 repeat all nine model pairs with Wayfinder bystanders " +
        "and an isolated Wayfinder duel. Sweep 109 angles in all four stance pairs. " +
        "Reject interceptions and any A6 to C6 damage in the new publication.",
        (shooter, target) => shooter == "a6" && target == "c6",
        IsolatePair: true, RequireNoInterceptions: true, RequireMixedPairSafe: true);

    internal static bool Write(string oldPublication, string newPublication, string output) =>
        OccupiedOpeningDamage.Write(oldPublication, newPublication, output, typeof(InkRoomDamage), nameof(Capture), Press);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Press);
}
