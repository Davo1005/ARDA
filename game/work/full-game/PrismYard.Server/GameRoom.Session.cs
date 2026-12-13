namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private readonly Dictionary<Player, Func<bool>> seatValidity = [];

    // Ordinary movement ticks need no storage read. A point, XP, or final result checks
    // the real leases, including participants who still hold a seat during a disconnect.
    private bool CanAwardGameplay()
    {
        var invalidSeats = seatValidity.Where(pair => !pair.Value()).Select(pair => pair.Key).ToArray();
        foreach (var seat in invalidSeats) RevokeGameplaySeat(seat);
        return invalidSeats.Length == 0;
    }

    // RoomDirectory verifies the connection's immutable session binding before calling this.
    internal bool RevokeGameplaySeat(Player player)
    {
        lock (gate)
        {
            var heldBefore = returns.HeldCount;
            var wasActive = players.Remove(player);
            var tracked = seatValidity.Remove(player);
            returns.Forget(player);
            if (wasActive || tracked || returns.HeldCount < heldBefore)
            {
                // Normal Leave advances the simulation. Revocation must detach the seat first.
                CancelDeviceEffects(player);
                teamPings.Remove(player);
                moderationCloses.Remove(player);
                player.SetInput(0, 0, player.Yaw);
                player.Complete();
                if (returns.HeldCount == 0) RemoveUnattendedBots();
                if (phase == "playing") ResetSeries();
                BroadcastState();
            }
            return players.Count == 0 && returns.HeldCount == 0;
        }
    }
}
