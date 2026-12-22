using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Claims;
using System.Text.Json;
using PrismYard.Server;
using PrismYard.Server.Identity;

// Time the actual directory sweep without a background loop, HTTP, bots,
// a real player database or a change to the production clock.
internal static class SeatProfile
{
    [UnsafeAccessor(UnsafeAccessorKind.Method, Name = "CheckSessions")]
    private static extern void Sweep(RoomDirectory directory);

    private static void Require(bool value)
    {
        if (!value) throw new InvalidDataException("Unexpected session or seat count");
    }

    public static void Run(WorldDefinition world, string server, string output)
    {
        const string variable = "ECONOMY_DB_PATH";
        string? previous = Environment.GetEnvironmentVariable(variable);
        var temp = Directory.CreateTempSubdirectory("arda-seats-");
        try
        {
            Environment.SetEnvironmentVariable(variable, Path.Combine(temp.FullName, "fixture.sqlite3"));
            var rows = new List<object>();
            var store = new IdentityStore();
            var identity = new PlayerIdentity(store);
            const int seats = 16;
            string Profile(int i) => $"player-{i}";
            string Session(int i) => $"fixture-{i}";
            var principals = Enumerable.Range(0, seats).Select(i => new ClaimsPrincipal(new ClaimsIdentity(
                new[] { new Claim(ClaimTypes.NameIdentifier, Profile(i)), new Claim(ClaimTypes.Sid, Session(i)) },
                PlayerIdentity.Scheme))).ToArray();

            foreach (bool hold in new[] { false, true })
            {
                store.Change(ledger =>
                {
                    ledger.Users.Clear();
                    for (int i = 0; i < seats; i++)
                    {
                        var member = new PlayerAccount($"seat{i}@example.invalid", "", Profile(i));
                        member.Sessions.Add(Session(i), DateTimeOffset.UtcNow.AddMinutes(2));
                        ledger.Users.Add(member);
                    }
                    return true;
                });
                using var directory = new RoomDirectory(() => new());
                var bindings = new List<(int Index, VerifiedPlaySession Session)>();
                void Population(int active, int held)
                {
                    var rooms = directory.AdminRooms();
                    Require(rooms.Sum(r => r.ActiveCount) == active && rooms.Sum(r => r.HeldCount) == held);
                }

                var start = Stopwatch.GetTimestamp();
                for (int round = 0; round <= 10; round++)
                {
                    string code = $"SEATS-{round}";
                    var joined = new List<(GameRoom Room, Player Member, VerifiedPlaySession Session)>();
                    for (int i = 0; i < seats; i++)
                    {
                        var session = identity.PlaySession(principals[i])!;
                        var (room, player) = directory.Join(code, $"Seat{i}", world, 8, PlayerModels.Default,
                                                           session, mode: "casual");
                        Require(player != null);
                        bindings.Add((i, session));
                        joined.Add((room, player!, session));
                    }
                    int held = hold ? seats * round : 0;
                    Population(seats, held);
                    if (round is 0 or 5 or 10)
                    {
                        Sweep(directory);
                        var microseconds = new List<long>();
                        for (int i = 0; i < 11; i++)
                        {
                            long before = Stopwatch.GetTimestamp();
                            Sweep(directory);
                            microseconds.Add((long)Stopwatch.GetElapsedTime(before).TotalMicroseconds);
                        }
                        Population(seats, held);
                        rows.Add(new {hold, round, active = seats, held, microseconds});
                        Console.WriteLine($"{held} held, {seats} active, median {microseconds.Order().ElementAt(5)} us");
                    }
                    if (round < 10)
                        foreach (var entry in joined)
                            directory.Leave(code, entry.Room, entry.Member, entry.Session, hold);
                }

                // One logout, one expiry in storage and one erased session.
                // Check every affected binding and retain the 13 other players.
                int copies = hold ? 11 : 1;
                Require(directory.RevokeSession(Profile(0), Session(0)) == copies);
                Population(15, 15 * (copies - 1));
                store.Change(ledger =>
                {
                    ledger.Users[1].Sessions[Session(1)] = DateTimeOffset.UtcNow.AddSeconds(-1);
                    Require(ledger.Users[2].Sessions.Remove(Session(2)));
                    return true;
                });
                Sweep(directory);
                Population(13, 13 * (copies - 1));
                var relevant = hold ? bindings : bindings.TakeLast(seats);
                Require(relevant.All(b => b.Session.Revoked.IsCompleted == (b.Index < 3)));
                Require(Stopwatch.GetElapsedTime(start).TotalSeconds < RoomReconnect.WindowSeconds);
            }
            using var file = File.Open(output, FileMode.CreateNew);
            JsonSerializer.Serialize(file, new {server, window = RoomReconnect.WindowSeconds, rows, retainedPerRoom = 13});
        }
        finally
        {
            Environment.SetEnvironmentVariable(variable, previous);
            temp.Delete(true);
        }
    }
}
