namespace PrismYard.Server;

internal sealed class MatchSeries
{
    public const int Target = 2;
    private bool roundRecorded;

    public int Round { get; private set; } = 1;
    public int CyanWins { get; private set; }
    public int AmberWins { get; private set; }
    public string? Winner => CyanWins == Target ? "cyan" : AmberWins == Target ? "amber" : null;

    public void RecordRound(string? winningTeam)
    {
        if (roundRecorded)
        {
            return;
        }

        switch (winningTeam)
        {
            case "cyan":
                CyanWins++;
                break;
            case "amber":
                AmberWins++;
                break;
            case null:
                break;
            default:
                throw new ArgumentOutOfRangeException(nameof(winningTeam), winningTeam, "Recording a round requires cyan, amber, or null for a draw.");
        }

        roundRecorded = true;
    }

    public void NextRound()
    {
        if (!roundRecorded)
        {
            return;
        }

        if (Winner is not null)
        {
            Reset();
            return;
        }

        Round++;
        roundRecorded = false;
    }

    public void Reset()
    {
        Round = 1;
        CyanWins = 0;
        AmberWins = 0;
        roundRecorded = false;
    }
}
