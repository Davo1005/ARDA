namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    internal RankedService? RankedRatings { private get; init; }
    private string? rankedStartId;
    private RankedResult? rankedResult;

    private void ValidateRankedJoin(string? profileId)
    {
        if (Platform != MatchPlatforms.Web || string.IsNullOrWhiteSpace(profileId))
            throw new GameSeatException("Ranked 5v5 requires a signed-in web player.");
        if (RankedRatings is null)
            throw new GameSeatException("The ranked service is unavailable.");
        if (players.Any(player => player.AccountId == profileId))
            throw new GameSeatException("This profile already has a ranked seat in this room.");
    }

    private void BeginRankedMatch(string id)
    {
        if (rankedStartId == id) return;
        if (players.Any(player => IsConsoleBot(player) || string.IsNullOrWhiteSpace(player.AccountId)))
            throw new InvalidOperationException("Starting ranked requires ten signed-in human players.");
        var originalRoster = players.Select(player => new RankedMember(player.AccountId!, player.Team)).ToArray();
        RankedRatings!.BeginMatch(Platform, id, originalRoster);
        rankedStartId = id;
        rankedResult = null;
    }

    private void FinishRankedMatch(string id, string? winningTeam)
    {
        if (rankedStartId != id)
            throw new InvalidOperationException("The ranked final does not match the original starting roster.");
        rankedResult = RankedRatings!.CompleteMatch(Platform, id, winningTeam);
        if (MatchCompleted is { } deliver)
        {
            try { RankedRatings.DeliverPass(Platform, id, deliver); }
            catch (IOException) { /* The durable worker retries after an unavailable store recovers. */ }
        }
    }

    // Public state contains match progress. Each player reads their own persisted result via /api/ranked/me.
    private object? SnapshotRankedMatch()
    {
        if (GameMode != "ranked") return null;
        var started = rankedStartId == matchId;
        var finished = started && rankedResult?.MatchId == matchId;
        return new
        {
            status = finished ? "finished" : started ? "playing" : "waiting",
            matchId = started ? matchId : null,
            readyPlayers = players.Count,
            requiredPlayers = 2 * RankedRules.TeamSize,
            winner = finished ? rankedResult!.Winner : null
        };
    }
}
