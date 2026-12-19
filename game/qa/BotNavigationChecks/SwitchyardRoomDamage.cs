internal static class SwitchyardRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Test = new(
        "depot", "mixedCorners", 8,
        "All 16 spawn seats are occupied. Each uniform fixture tests 128 directed seat pairings, four shooter/aimed-player stance combinations and 109 actual M4A4 shots per pose. Use uniform Wayfinders for the new audit and uniform Fitters to reproduce the earlier recorded sweep. At the corners, cross cyan seats 4 and 5 with amber seats 4 and 5 in both directions. Test all nine ordered shooter/target model pairs there; the other 14 occupants are standing Wayfinders. Every fired shot records its actual damaged seat, including intervening players.",
        (shooter, target) => shooter[1] is '4' or '5' && target[1] is '4' or '5');

    internal static bool Write(string oldPublication, string newPublication, string output) =>
        OccupiedOpeningDamage.Write(oldPublication, newPublication, output, typeof(SwitchyardRoomDamage), nameof(Capture), Test);

    // RoomDamageReplay invokes this method inside each publication’s assembly context.
    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Test);
}
