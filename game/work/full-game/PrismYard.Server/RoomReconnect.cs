using System.Security.Cryptography;

namespace PrismYard.Server;

// A GameRoom owns one instance and calls it under its room lock, together with its roster changes.
internal sealed class RoomReconnect(string roomCode, TimeProvider? timeProvider = null, string platform = MatchPlatforms.Web)
{
    internal const int WindowSeconds = 30;
    private static readonly TimeSpan Window = TimeSpan.FromSeconds(WindowSeconds);
    private static readonly TimeSpan HistoryWindow = Window + TimeSpan.FromMinutes(5);
    private const int HistoryCapacity = 256;
    private sealed record ExpiredSeat(string Room, string Platform, string Account, string Team, byte[] Digest, long HeldSince, TimeProvider Clock);
    private static readonly Lock HistoryGate = new();
    private static readonly List<ExpiredSeat> History = [];
    private readonly TimeProvider time = timeProvider ?? TimeProvider.System;
    private readonly Dictionary<string, Seat> seats = new(StringComparer.Ordinal);

    private sealed record Seat(Player Player, byte[] ProofDigest)
    {
        public long? HeldSince { get; set; }
        public string? RoundAtHold { get; set; }
    }

    public int HeldCount => seats.Values.Count(seat => seat.HeldSince.HasValue && !Expired(seat));

    public bool HoldsSeat(string team, int slot) => seats.Values.Any(seat =>
        seat.HeldSince.HasValue && seat.Player.Team == team && seat.Player.Slot == slot && !Expired(seat));

    public bool HasProfile(string? id) => id is not null && seats.TryGetValue(id, out var seat) && !Expired(seat);

    public string? Issue(Player player)
    {
        if (player.AccountId is not { Length: > 0 } id) return null;
        if (HasProfile(id)) throw new InvalidOperationException("Issuing a return proof requires a free profile seat.");
        ForgetExpired(id);
        var proof = RandomNumberGenerator.GetBytes(32);
        seats[id] = new Seat(player, SHA256.HashData(proof));
        return Convert.ToHexStringLower(proof);
    }

    public bool Hold(Player player, string? roundId = null)
    {
        if (player.AccountId is not { } id || !seats.TryGetValue(id, out var seat)
            || seat.Player != player || seat.HeldSince.HasValue) return false;
        seat.HeldSince = time.GetTimestamp();
        seat.RoundAtHold = roundId;
        return true;
    }

    public Player? Consume(string? accountId, string proof, out string? roundAtHold)
    {
        roundAtHold = null;
        if (accountId is null || !seats.TryGetValue(accountId, out var seat) || !seat.HeldSince.HasValue
            || Expired(seat) || !Matches(proof, seat.ProofDigest)) return null;
        seats.Remove(accountId);
        roundAtHold = seat.RoundAtHold;
        return seat.Player;
    }

    public void Forget(Player player)
    {
        if (player.AccountId is { } id && seats.TryGetValue(id, out var seat) && seat.Player == player)
            ForgetProfile(id);
    }

    public void ForgetProfile(string accountId)
    {
        seats.Remove(accountId);
        ForgetExpired(accountId);
    }

    private void ForgetExpired(string accountId)
    {
        lock (HistoryGate) History.RemoveAll(item => item.Account == accountId && item.Room == roomCode && item.Platform == platform);
    }

    public static void ForgetExpiredForProfile(string accountId)
    {
        lock (HistoryGate) History.RemoveAll(item => item.Account == accountId);
    }

    public bool TryGetExpiredTeam(string? accountId, string proof, out string team)
    {
        team = "";
        if (accountId is null) return false;
        if (seats.TryGetValue(accountId, out var seat))
        {
            if (!Expired(seat) || time.GetElapsedTime(seat.HeldSince!.Value) >= HistoryWindow || !Matches(proof, seat.ProofDigest))
                return false;
            team = seat.Player.Team;
            return true;
        }
        lock (HistoryGate)
        {
            var item = History.Find(entry => entry.Account == accountId && entry.Room == roomCode && entry.Platform == platform);
            if (item is null || item.Clock.GetElapsedTime(item.HeldSince) >= HistoryWindow || !Matches(proof, item.Digest))
                return false;
            team = item.Team;
            return true;
        }
    }

    private static bool Matches(string proof, byte[] expected) => proof.Length == 64 && proof.All(char.IsAsciiHexDigit)
        && CryptographicOperations.FixedTimeEquals(SHA256.HashData(Convert.FromHexString(proof)), expected);

    public bool Expire()
    {
        var expired = seats.Where(pair => Expired(pair.Value)).Select(pair => pair.Key).ToArray();
        foreach (var id in expired)
        {
            var seat = seats[id];
            seats.Remove(id);
            var since = seat.HeldSince!.Value;
            if (time.GetElapsedTime(since) >= HistoryWindow) continue;
            lock (HistoryGate)
            {
                History.RemoveAll(item => item.Clock.GetElapsedTime(item.HeldSince) >= HistoryWindow
                    || (item.Account == id && item.Room == roomCode && item.Platform == platform));
                if (History.Count == HistoryCapacity) History.RemoveAt(0);
                History.Add(new(roomCode, platform, id, seat.Player.Team, seat.ProofDigest, since, time));
            }
        }
        return expired.Length != 0;
    }

    private bool Expired(Seat seat) => seat.HeldSince is long since && time.GetElapsedTime(since) >= Window;
}
