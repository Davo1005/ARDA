internal static class GlazeRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Test = new(
        "seoul", "mixedHall", 3,
        "Uniform Wayfinders and uniform Fitters each fire 109 angles at all 128 directed pairs in four stance combinations. " +
        "At C1 to A6, C5 to A6 and A6 to C5, test all nine ordered model pairs with standing Wayfinder bystanders. " +
        "Repeat each of these three lines with uniform Wayfinders and only the intervening seat absent.",
        (shooter, target) => (shooter, target) is ("c1" or "c5", "a6") or ("a6", "c5"),
        (shooter, _) => shooter == "a6" ? "c1" : "a2");

    internal static bool Write(string oldPublication, string newPublication, string output) =>
        OccupiedOpeningDamage.Write(oldPublication, newPublication, output, typeof(GlazeRoomDamage), nameof(Capture), Test);

    // RoomDamageReplay invokes this method inside each publication’s assembly context.
    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Test);
}
