internal static class GlazeRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Test = new(
        "seoul", "mixedHall", 3,
        "Uniform Wayfinders and uniform Fitters each fire 109 angles at all 128 directed pairs in four stance combinations. " +
        "At C1 to A6, C5 to A6 and A6 to C5, test all nine ordered model pairs with standing Wayfinder bystanders. " +
        "Repeat each of these three lines with uniform Wayfinders and only the intervening seat absent.",
        (shooter, target) => (shooter, target) is ("c1" or "c5", "a6") or ("a6", "c5"),
        (shooter, _) => shooter == "a6" ? "c1" : "a2");

    private static readonly OccupiedOpeningDamage.Scenario West = new(
        "seoul", "mixedWest", 4,
        "Test 109 angles on all 128 directed starts with uniform Wayfinders and Fitters in four stance combinations. " +
        "For A2 and A6 to C2, A5 to C3 and A7 to C1, repeat with all nine ordered model pairs. " +
        "Then keep just the two original Wayfinders to isolate the effect of cover from other players.",
        (shooter, target) => (shooter, target) is ("a2" or "a6", "c2") or ("a5", "c3") or ("a7", "c1"),
        IsolatePair: true);

    internal static bool WriteWest(string oldPublication, string newPublication, string output) =>
        OccupiedOpeningDamage.Write(oldPublication, newPublication, output, typeof(GlazeRoomDamage), nameof(CaptureWest), West);

    private static string CaptureWest(string publication) => OccupiedOpeningDamage.Capture(publication, West);

    internal static bool Write(string oldPublication, string newPublication, string output) =>
        OccupiedOpeningDamage.Write(oldPublication, newPublication, output, typeof(GlazeRoomDamage), nameof(Capture), Test);

    // RoomDamageReplay invokes this method inside each publication’s assembly context.
    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Test);
}
