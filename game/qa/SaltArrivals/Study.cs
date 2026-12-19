internal static partial class OpeningRaces
{
    private const string StudyKey = "salt-archive", StudyName = "Salt Archive", StudyFile = "salt";
    private const int FocusAmber = 2;
    private static bool FocusCyan(int seat) => seat is 4 or 7;
    private const double FocusScreenX = 22, FocusScreenZ = 2.25;
    private static Task WriteSignedReturns(string publication, string output) =>
        SaltReturn.Write(publication, output);
}
