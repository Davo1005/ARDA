internal static class QuayOpenings
{
    private static readonly OccupiedOpeningDamage.Scenario Quay = new(
        "cape-town", "mixedQuay", 128,
        "Use all 128 directions at occupied starts, four stance combinations and 109 aim samples. " +
        "Repeat with uniform Fitters, uniform Wayfinders, all nine ordered model pairs among standing " +
        "Wayfinder bystanders, and isolated Wayfinder pairs. Compare the recipient of every shot.",
        (_, _) => true, IsolatePair: true);

    // Run separately in each build so both the game code and the world
    // definition always come from the named publication.
    private static void Main(string[] args)
    {
        var capture = OccupiedOpeningDamage.Capture(Path.GetFullPath(args[0]), Quay);
        File.WriteAllText(args[1], capture);
    }
}
