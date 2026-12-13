namespace PrismYard.Server;

internal sealed record CompletedRound(int Round, int CyanScore, int AmberScore, string? Winner);

internal sealed class RoundHistory
{
    private const int Capacity = 5;
    private readonly List<CompletedRound> completedRounds = new(Capacity);

    public RoundHistory()
    {
        Entries = completedRounds.AsReadOnly();
    }

    public IReadOnlyCollection<CompletedRound> Entries { get; }

    public void Record(int round, int cyanScore, int amberScore, string? winner)
    {
        if (completedRounds.Count > 0 && round <= completedRounds[^1].Round)
        {
            return;
        }

        if (completedRounds.Count == Capacity)
        {
            completedRounds.RemoveAt(0);
        }

        completedRounds.Add(new CompletedRound(round, cyanScore, amberScore, winner));
    }

    public void Reset()
    {
        completedRounds.Clear();
    }
}
