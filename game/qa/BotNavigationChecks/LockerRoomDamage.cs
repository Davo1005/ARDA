internal static class LockerRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Locker = new(
        "saffron-tideworks", "mixedLocker", 2,
        "Test all 128 opening directions in occupied Fitter and Wayfinder rooms. " +
        "For A4 with C3, repeat both directions with all nine model pairs " +
        "and an isolated Wayfinder duel. Sweep 109 angles in all four stance pairs. " +
        "Reject interceptions and damage on both guarded directions.",
        (shooter, target) => (shooter, target) is ("a4", "c3") or ("c3", "a4"),
        IsolatePair: true, RequireNoInterceptions: true, RequireMixedPairSafe: true);

    internal static bool Write(string oldPublication, string newPublication, string output) =>
        OccupiedOpeningDamage.Write(oldPublication, newPublication, output, typeof(LockerRoomDamage), nameof(Capture), Locker);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Locker);
}
