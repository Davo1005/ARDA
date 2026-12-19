internal static partial class OpeningRaces
{
    private const string StudyKey = "harbor", StudyName = "Breakwater", StudyFile = "breakwater";
    private static bool FocusPair(int cyan, int amber) => (cyan, amber) is (2,3) or (3,2);
    private const double FocusScreenX = 2.36, FocusScreenZ = 4.6;
    private static Task WriteSignedReturns(string publication, string output) =>
        BreakwaterReturn.Write(publication, output);
}
