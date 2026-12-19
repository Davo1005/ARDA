internal static partial class OpeningRaces
{
    private const string StudyKey = "rio-de-janeiro", StudyName = "Resonance", StudyFile = "resonance";
    private static bool FocusPair(int cyan, int amber) => (cyan, amber) is (6,1) or (2,1);
    private const double FocusScreenX = -3, FocusScreenZ = -11;
    private static Task WriteSignedReturns(string publication, string output) =>
        ResonanceReturn.Write(publication, output);
}
