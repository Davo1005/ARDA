internal static partial class OpeningRaces
{
    private const string StudyKey = "opal-viaduct", StudyName = "Opal Viaduct", StudyFile = "opal";
    private const int FocusAmber = 1;
    private static bool FocusCyan(int seat) => seat is 8;
    private const double FocusScreenX = -.375, FocusScreenZ = -27.625;
    private static Task WriteSignedReturns(string publication, string output) =>
        OpalReturn.Write(publication, output);
}
