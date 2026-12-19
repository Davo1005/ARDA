internal static partial class OpeningRaces
{
    private const string StudyKey = "marrakesh", StudyName = "Dyer’s Cut", StudyFile = "dyer";
    private static bool FocusPair(int cyan, int amber) => (cyan, amber) is (6,6) or (5,5);
    private const double FocusScreenX = -10.5, FocusScreenZ = -19;
    private static Task WriteSignedReturns(string publication, string output) =>
        DyerReturn.Write(publication, output);
}
