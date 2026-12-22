using PrismYard.Server.Economy;
using PrismYard.Server.Identity;
using System.Diagnostics;

namespace PrismYard.Server;

internal sealed class RoomDirectory(Func<EconomyState> readEconomyState, Func<string, bool>? isBanned = null,
    Action<string, string, int, string, string, string, DateTimeOffset?, string>? recordSignal = null,
    RankedService? rankedService = null, Action<string, string, IReadOnlyCollection<string>>? matchCompleted = null) : BackgroundService
{
    private sealed record QueueGroup(string Platform, string Mode, string World, int TeamSize, string Access);
    private sealed record Entry(GameRoom Room, QueueGroup? Group);
    private readonly Dictionary<string, Entry> rooms = new(StringComparer.OrdinalIgnoreCase);
    private sealed record BoundSeat(GameRoom Room, VerifiedPlaySession Session, long? HeldSince = null);
    private readonly Dictionary<Player, BoundSeat> boundSeats = [];
    private readonly Lock gate = new();

    public AdminRoomSummary[] AdminRooms()
    {
        lock (gate)
        {
            return rooms.Values.Select(entry => entry.Room.AdminSummary()).OrderBy(summary => summary.Room, StringComparer.Ordinal).ToArray();
        }
    }

    public AdminRoomSnapshot? AdminView(string room)
    {
        lock (gate)
        {
            return rooms.GetValueOrDefault(room)?.Room.AdminView();
        }
    }

    public bool IsAccountBanned(string profileId) => isBanned?.Invoke(profileId) == true;

    public string? RoomAccess(string room) => RoomAccessInfo(room)?.AccessMode;

    public RoomAccessSnapshot? RoomAccessInfo(string room, string platform = MatchPlatforms.Web)
    {
        lock (gate)
        {
            var game = rooms.GetValueOrDefault(room)?.Room;
            return game?.Platform == platform ? game.AccessSnapshot() : null;
        }
    }

    public ReportRoomContext? FindReportContext(string roomCode, string reporterProfileId, string targetPlayerId)
    {
        lock (gate)
        {
            return rooms.GetValueOrDefault(roomCode)?.Room.FindReportContext(reporterProfileId, targetPlayerId);
        }
    }

    public int DisconnectAccount(string profileId)
    {
        lock (gate)
        {
            // A newer unban may already have committed before the older ban request reaches the directory.
            if (string.IsNullOrEmpty(profileId) || !IsAccountBanned(profileId)) return 0;
            RoomReconnect.ForgetExpiredForProfile(profileId);
            var removed = 0;
            foreach (var (code, entry) in rooms.ToArray())
            {
                var result = entry.Room.DisconnectAccount(profileId);
                removed += result.Removed;
                if (result.Empty) rooms.Remove(code);
            }
            return removed;
        }
    }

    internal void RecordSignal(GameSignal signal) =>
        recordSignal?.Invoke(signal.ProfileId, signal.Room, signal.Round, signal.RoundId, signal.Rule, signal.Reason, signal.Utc, signal.PlayerId);

    public (string ProfileId, string Team)? FindActiveMember(string roomCode, string playerId, string? requiredProfileId = null)
    {
        lock (gate)
        {
            return rooms.GetValueOrDefault(roomCode)?.Room.FindActiveMember(playerId, requiredProfileId);
        }
    }

    public (GameRoom Room, Player? Player) Join(string? code, string name, WorldDefinition world, int teamSize,
        string modelId, VerifiedPlaySession? playSession, TaskCompletionSource? moderationClose = null,
        string accessMode = "open", string? returnProof = null, string? preferredTeam = null,
        string mode = GameRoom.ClassicMode, string platform = MatchPlatforms.Web)
    {
        lock (gate)
        {
            if (playSession?.IsActive() != true) throw new VerificationRequiredException();
            var accountId = playSession.ProfileId;
            // Check the committed ban and publish the member under the same lock used by DisconnectAccount.
            if (IsAccountBanned(accountId)) throw new ProfileBannedException();
            foreach (var (heldPlayer, binding) in boundSeats.Where(pair => pair.Value.Session.ProfileId == accountId
                && pair.Value.HeldSince.HasValue).ToArray())
            {
                if (!binding.Session.IsActive()) ReleaseSession(heldPlayer, binding);
            }
            var existing = code is null ? null : rooms.GetValueOrDefault(code)?.Room;
            if (existing is not null && existing.Platform != platform)
                throw new GameSeatException("This room belongs to a different platform.");
            if (existing is null && mode == "ranked")
            {
                teamSize = RankedRules.TeamSize;
                accessMode = "verified";
            }
            var deviceSkins = DeviceSkinBindings.ReadSkins(readEconomyState()).GetValueOrDefault(accountId);
            Player? TakeSeat(GameRoom room)
            {
                var member = room.TryJoin(name, modelId, accountId, deviceSkins, moderationClose, returnProof, preferredTeam,
                    playSession.IsActive);
                if (member is not null) boundSeats[member] = new(room, playSession);
                return member;
            }
            if (existing is not null) return (existing, TakeSeat(existing));

            QueueGroup? group = null;
            if (code is null)
            {
                if (returnProof is not null) throw new GameSeatException("Return using the original room.");
                group = new(platform, mode, world.Key, teamSize, accessMode);
                foreach (var entry in rooms.Values)
                {
                    if (entry.Group != group) continue;
                    var seats = entry.Room.AccessSnapshot();
                    if (seats.ActiveCount + seats.HeldCount >= 2 * teamSize) continue;
                    if (TakeSeat(entry.Room) is { } member) return (entry.Room, member);
                }
                do { code = "Q-" + Guid.NewGuid().ToString("N")[..12].ToUpperInvariant(); }
                while (rooms.ContainsKey(code));
            }
            var room = new GameRoom(code, world, teamSize, accessMode, mode, platform: platform)
            {
                RankedRatings = rankedService,
                MatchCompleted = matchCompleted
            };
            var player = TakeSeat(room);
            if (player is not null) rooms.Add(code, new(room, group));
            return (room, player);
        }
    }

    public void RefreshEquippedSkins()
    {
        lock (gate)
        {
            if (rooms.Count == 0)
            {
                return;
            }
            // Joins and refreshes see committed snapshots in the same order, even after concurrent purchases.
            var skins = DeviceSkinBindings.ReadSkins(readEconomyState());
            foreach (var entry in rooms.Values)
            {
                entry.Room.RefreshEquippedSkins(skins);
            }
        }
    }

    public void Leave(string code, GameRoom room, Player player, VerifiedPlaySession session, bool unexpected = false)
    {
        lock (gate)
        {
            if (!boundSeats.TryGetValue(player, out var binding) || binding.Session != session) return;
            if (!session.IsActive())
            {
                ReleaseSession(player, binding);
                return;
            }
            if (unexpected && room.HoldUnexpected(player))
            {
                boundSeats[player] = binding with { HeldSince = Stopwatch.GetTimestamp() };
                return;
            }
            boundSeats.Remove(player);
            if (room.Leave(player) && rooms.GetValueOrDefault(code)?.Room == room)
            {
                rooms.Remove(code);
            }
        }
    }

    internal void ReleaseSession(Player player, VerifiedPlaySession session)
    {
        lock (gate)
        {
            if (boundSeats.TryGetValue(player, out var binding) && binding.Session == session) ReleaseSession(player, binding);
        }
    }

    public int RevokeSession(string profileId, string sessionId)
    {
        lock (gate)
        {
            var matches = boundSeats.Where(pair => pair.Value.Session.Matches(profileId, sessionId)).ToArray();
            foreach (var (player, binding) in matches)
            {
                binding.Session.Revoke();
                ReleaseSession(player, binding);
            }
            return matches.Length;
        }
    }

    internal bool ApplyCommand(GameRoom room, Player player, VerifiedPlaySession session, ClientCommand command, FairPlayGuard guard)
    {
        // Re-check persistent authority after rate admission, including commands queued before logout.
        if (!session.IsActive())
        {
            ReleaseSession(player, session);
            return false;
        }
        GameSignal? signal;
        lock (gate)
        {
            if (!boundSeats.TryGetValue(player, out var binding) || binding.Room != room
                || binding.Session != session || binding.HeldSince.HasValue || session.Revoked.IsCompleted) return false;
            signal = room.Apply(player, command, guard);
        }
        if (signal is not null) RecordSignal(signal);
        return true;
    }

    private void ReleaseSession(Player player, BoundSeat binding)
    {
        boundSeats.Remove(player);
        var empty = binding.Room.RevokeGameplaySeat(player);
        if (empty && rooms.GetValueOrDefault(binding.Room.Code)?.Room == binding.Room) rooms.Remove(binding.Room.Code);
    }

    private void CheckSessions()
    {
        KeyValuePair<Player, BoundSeat>[] snapshot;
        lock (gate) snapshot = boundSeats.ToArray();
        var sweep = new VerifiedPlaySession.Sweep();
        foreach (var (player, binding) in snapshot)
        {
            var expiredHold = binding.HeldSince is long since && Stopwatch.GetElapsedTime(since) >= TimeSpan.FromSeconds(RoomReconnect.WindowSeconds);
            if (!expiredHold && binding.Session.IsActive(sweep)) continue;
            lock (gate)
            {
                if (boundSeats.GetValueOrDefault(player) != binding) continue;
                if (expiredHold) boundSeats.Remove(player);
                else ReleaseSession(player, binding);
            }
        }
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromMilliseconds(50));
        var lastSessionCheck = Stopwatch.GetTimestamp();
        while (await timer.WaitForNextTickAsync(stoppingToken))
        {
            if (Stopwatch.GetElapsedTime(lastSessionCheck) >= TimeSpan.FromSeconds(1))
            {
                CheckSessions();
                lastSessionCheck = Stopwatch.GetTimestamp();
            }
            KeyValuePair<string, GameRoom>[] activeRooms;
            lock (gate)
            {
                activeRooms = rooms.Select(pair => KeyValuePair.Create(pair.Key, pair.Value.Room)).ToArray();
            }

            foreach (var (code, room) in activeRooms)
            {
                room.Tick();
                if (room.SweepReturns())
                {
                    lock (gate)
                    {
                        if (rooms.GetValueOrDefault(code)?.Room == room && room.SweepReturns()) rooms.Remove(code);
                    }
                }
            }
        }
    }
}
