internal static class BreakwaterRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Dock = new(
        "harbor", "mixedQuay", 2,
        "Use both uniform rosters at 109 angles for 128 directed pairs in four stance combinations. " +
        "For C1 to A8 and C2 to A5, repeat with all nine ordered model pairs. Compare the same Wayfinders " +
        "with and without the other fourteen players, including the outer 0.44999 m chords.",
        (shooter, target) => (shooter, target) is ("c1", "a8") or ("c2", "a5"),
        IsolatePair: true);

    internal static bool Write(string oldPublication, string newPublication, string output) =>
        OccupiedOpeningDamage.Write(oldPublication, newPublication, output, typeof(BreakwaterRoomDamage), nameof(Capture), Dock);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Dock);
}
