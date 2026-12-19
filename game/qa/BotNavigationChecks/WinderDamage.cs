internal static class WinderDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Market = new(
        "tokyo", "mixedMarket", 6,
        "Fire 109 angles for each stance pair and all 128 occupied directions with Wayfinder and Fitter. " +
        "Repeat both directions between A8/C8, A1/C8 and A2/C2 with all nine model pairs and in isolated duels.",
        (shooter, target) => (shooter, target) is
            ("a8" or "a1", "c8") or ("c8", "a8" or "a1") or ("a2", "c2") or ("c2", "a2"),
        IsolatePair: true, RequireNoInterceptions: true);

    internal static bool Write(string baseline, string candidate, string output) =>
        OccupiedOpeningDamage.Write(baseline, candidate, output, typeof(WinderDamage), nameof(Capture), Market);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Market);
}
