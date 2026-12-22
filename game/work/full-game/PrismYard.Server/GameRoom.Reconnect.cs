using System.Text.Json;

namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private readonly RoomReconnect returns = new(code, platform: platform);

    internal bool TryGetExpiredTeam(string? accountId, string proof, out string team)
    {
        lock (gate) return returns.TryGetExpiredTeam(accountId, proof, out team);
    }

    private void SendSeatWelcome(Player player, bool returned)
    {
        player.Enqueue(JsonSerializer.SerializeToUtf8Bytes(new
        {
            type = "welcome", id = player.Id, room = code, team = player.Team, roomConfig,
            mapId = world.MapId, mapRevision = world.MapRevision,
            returnProof = returns.Issue(player), returnWindowSeconds = RoomReconnect.WindowSeconds, returned
        }));
    }

    internal bool HoldUnexpected(Player player)
    {
        lock (gate)
        {
            if (!players.Contains(player)) return false;
            AdvanceGame();
            if (!players.Contains(player) || !returns.Hold(player, roundId)) return false;
            CancelDeviceEffects(player);
            player.Loadout.ActiveMagazine?.CancelReload();
            players.Remove(player);
            moderationCloses.Remove(player);
            player.SuspendMovement(clock.Elapsed);
            player.Complete();
            BroadcastState();
            return true;
        }
    }

    internal Player? TryReturnSeat(string? accountId, string proof, IReadOnlyDictionary<int, string>? skins,
        TaskCompletionSource? moderationClose, Func<bool>? isSessionActive = null)
    {
        lock (gate)
        {
            if (players.Count >= capacity) return null;
            var player = returns.Consume(accountId, proof, out var roundAtHold);
            if (player is null || players.Any(active => active.Team == player.Team && active.Slot == player.Slot))
                return null;
            if (isSessionActive is not null) seatValidity[player] = isSessionActive;
            AdvanceGame();
            if (isSessionActive?.Invoke() == false)
            {
                RevokeGameplaySeat(player);
                throw new VerificationRequiredException();
            }
            player.ReopenOutbox();
            player.SetDeviceSkins(skins);
            players.Add(player);
            if (moderationClose is not null) moderationCloses.Add(player, moderationClose);
            SendSeatWelcome(player, returned: true);
            if (phase == "waiting" && players.Count == capacity)
                ResetSeries();
            else if (roundAtHold != roundId)
            {
                player.Respawn(world);
                if (GameMode == GunGameMode) player.Loadout.Equip(GunGameSlots[0]);
            }
            player.ResumeAfterHold(clock.Elapsed);
            BroadcastState();
            return player;
        }
    }

    internal bool SweepReturns()
    {
        lock (gate)
        {
            if (returns.Expire())
            {
                foreach (var seat in seatValidity.Keys.Where(seat => !players.Contains(seat)
                    && !returns.HasProfile(seat.AccountId)).ToArray())
                    seatValidity.Remove(seat);
                if (returns.HeldCount == 0) RemoveUnattendedBots();
                if (players.Count + returns.HeldCount < capacity && phase == "playing") ResetSeries();
                BroadcastState();
            }
            return players.Count == 0 && returns.HeldCount == 0;
        }
    }
}
