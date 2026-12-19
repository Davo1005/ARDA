internal static partial class OpeningRaces
{
    private const string StudyKey = "salt-archive", StudyName = "Salt Archive", StudyFile = "salt";
    private static bool FocusPair(int cyan, int amber) => cyan is 4 or 7 && amber == 2;
    private const double FocusScreenX = 22, FocusScreenZ = 2.25;
    private static Task WriteSignedReturns(string publication, string output) =>
        SaltReturn.Write(publication, output);
}
