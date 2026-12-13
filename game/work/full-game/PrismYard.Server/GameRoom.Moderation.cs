namespace PrismYard.Server;

internal sealed record AdminScores(int Cyan, int Amber);
internal sealed record RoomPreviewConfig(string World, string Mode, int TeamSize);
internal sealed record RoomAccessSnapshot(string AccessMode, int ActiveCount, int HeldCount, RoomPreviewConfig RoomConfig);
internal record AdminRoomSummary(string Room, string World, int TeamSize, int Capacity, int ActiveCount, int HeldCount,
    string Phase, int Round, AdminScores Scores, string AccessMode, string RoundId)
{
    public int Population => ActiveCount + HeldCount;
}
internal sealed record AdminRoomSnapshot(string Room, string World, int TeamSize, int Capacity, int ActiveCount, int HeldCount,
    string Phase, int Round, AdminScores Scores, string AccessMode, string RoundId, AdminMember[] Players)
    : AdminRoomSummary(Room, World, TeamSize, Capacity, ActiveCount, HeldCount, Phase, Round, Scores, AccessMode, RoundId);
internal sealed record AdminMember(string Id, string? ProfileId, string Name, string Team, string ModelId,
    bool IsBot, double X, double Z, double Yaw);
internal sealed class ProfileBannedException() : Exception("This profile is banned from game rooms.");
internal sealed class VerificationRequiredException() : Exception("Verified players only.");
internal sealed class GameSeatException(string message) : Exception(message);
internal sealed record GameSignal(string ProfileId, string Room, int Round, string RoundId, string Rule, string Reason,
    DateTimeOffset Utc, string PlayerId);
internal sealed record ReportRoomContext(string Room, int Round, string RoundId, string ReporterProfileId, string TargetProfileId);

internal sealed partial class GameRoom
{
    private readonly Dictionary<Player, TaskCompletionSource> moderationCloses = [];
    private string roundId = Guid.NewGuid().ToString("N");

    internal RoomAccessSnapshot AccessSnapshot()
    {
        lock (gate) return new(AccessMode, players.Count, returns.HeldCount, new(world.Key, GameMode, teamSize));
    }

    internal ReportRoomContext? FindReportContext(string reporterProfileId, string targetPlayerId)
    {
        lock (gate)
        {
            if (!players.Any(member => member.AccountId == reporterProfileId && !IsConsoleBot(member) && !member.Outbox.Completion.IsCompleted))
                return null;
            var target = players.Find(member => member.Id == targetPlayerId);
            if (target?.AccountId is not { Length: > 0 } targetId || IsConsoleBot(target) || target.Outbox.Completion.IsCompleted)
                return null;
            return new(code, series.Round, roundId, reporterProfileId, targetId);
        }
    }

    internal AdminRoomSummary AdminSummary()
    {
        lock (gate)
        {
            return new(code, world.Key, teamSize, capacity, players.Count, returns.HeldCount, phase, series.Round, new(cyanScore, amberScore), AccessMode, roundId);
        }
    }

    internal AdminRoomSnapshot AdminView()
    {
        lock (gate)
        {
            var roster = players.Select(member => new AdminMember(member.Id, member.AccountId, member.Name,
                member.Team, member.Model, IsConsoleBot(member), member.X, member.Z, member.Yaw)).ToArray();
            return new(code, world.Key, teamSize, capacity, players.Count, returns.HeldCount, phase, series.Round, new(cyanScore, amberScore), AccessMode, roundId, roster);
        }
    }

    internal (int Removed, bool Empty) DisconnectAccount(string profileId)
    {
        lock (gate)
        {
            SweepReturns();
            var heldBefore = returns.HeldCount;
            returns.ForgetProfile(profileId);
            if (returns.HeldCount < heldBefore)
            {
                foreach (var seat in seatValidity.Keys.Where(seat => seat.AccountId == profileId && !players.Contains(seat)).ToArray())
                    seatValidity.Remove(seat);
                if (returns.HeldCount == 0) RemoveUnattendedBots();
                if (phase == "playing") ResetSeries();
                BroadcastState();
            }
            var matches = players.Where(member => !IsConsoleBot(member) && member.AccountId == profileId).ToArray();
            foreach (var member in matches)
            {
                if (moderationCloses.TryGetValue(member, out var end)) end.TrySetResult();
                Leave(member);
            }
            return (matches.Length, players.Count == 0 && returns.HeldCount == 0);
        }
    }
}
