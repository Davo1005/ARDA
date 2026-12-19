internal static class RainRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Garden = new(
        "rain-gardens", "mixedIrrigation", 1,
        "Test each of the 128 opposing seat directions in uniform Fitter and Wayfinder rooms. " +
        "For C4 aiming at A6, cross all nine model pairs with Wayfinder bystanders, then repeat the " +
        "Wayfinder control with only A3 removed and with all fourteen other players removed. " +
        "Use all four shooter and target stance combinations and 109 angles in every fixture. " +
        "Reject any remaining interception in any fixture.",
        (shooter, target) => shooter == "c4" && target == "a6",
        OmittedSeat: (_, _) => "a3", IsolatePair: true, RequireNoInterceptions: true);

    internal static bool Write(string oldPublication, string newPublication, string output) =>
        OccupiedOpeningDamage.Write(oldPublication, newPublication, output, typeof(RainRoomDamage), nameof(Capture), Garden);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Garden);
}
