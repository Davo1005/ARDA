namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private static readonly TimeSpan PingLifetime = TimeSpan.FromSeconds(4);
    private static readonly TimeSpan PingInterval = TimeSpan.FromSeconds(2);
    private readonly Dictionary<Player, TeamPing> teamPings = [];

    private sealed record TeamPing(Guid Id, double X, double Z, TimeSpan Placed);

    private void PlaceTeamPing(Player source)
    {
        var now = clock.Elapsed;
        if (teamPings.TryGetValue(source, out var previous) && now - previous.Placed < PingInterval) return;

        teamPings[source] = new(Guid.NewGuid(), source.X, source.Z, now);
        BroadcastState(recipientTeam: source.Team);
    }

    private void PruneTeamPings(TimeSpan now)
    {
        if (teamPings.Count == 0) return;
        foreach (var (source, ping) in teamPings)
        {
            if (now - ping.Placed >= PingLifetime || !players.Contains(source))
            {
                teamPings.Remove(source);
            }
        }
    }

    private object[] SnapshotTeamPings(string? team, TimeSpan now)
    {
        if (team is null) return [];
        return teamPings.Where(pair => pair.Key.Team == team && now < pair.Value.Placed + PingLifetime)
            .Select(pair => new
            {
                id = pair.Value.Id,
                sourceId = pair.Key.Id,
                x = pair.Value.X,
                z = pair.Value.Z,
                remainingMs = (int)Math.Ceiling((pair.Value.Placed + PingLifetime - now).TotalMilliseconds)
            }).ToArray();
    }
}
