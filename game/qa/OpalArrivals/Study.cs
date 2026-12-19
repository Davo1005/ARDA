internal static partial class OpeningRaces
{
    private const string StudyKey = "opal-viaduct", StudyName = "Opal Viaduct", StudyFile = "opal";
    private static bool FocusPair(int cyan, int amber) => cyan == 8 && amber == 1;
    private const double FocusScreenX = -.375, FocusScreenZ = -27.625;
    private static Task WriteSignedReturns(string publication, string output) =>
        OpalReturn.Write(publication, output);
}
