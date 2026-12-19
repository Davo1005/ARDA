using System.Diagnostics;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.Loader;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class KestrelRoomDamage
{
    private const string WorldKey = "kestrel-cableway";
    private static readonly ClientCommand Fire = new("pulse", null, null, null);
    private static readonly JsonSerializerOptions Format = new(JsonSerializerDefaults.Web) { WriteIndented = true, NewLine = "\n" };

    private sealed record Aim(string Sweep, double Metres);
    private sealed record Hit(string Shooter, string AimSeat, string Victim, bool ShooterCrouched, bool AimSeatCrouched, int AimIndex);
    private sealed record Edition(string MapRevision, string ServerSha256, int AcceptedShots, Hit[] Hits);
    private static readonly Aim[] Aims = [
        .. Enumerable.Range(-8, 17).Select(n => new Aim("legacy", n * .054)),
        .. Enumerable.Range(-45, 91).Where(n => n != 0).Select(n => new Aim("chord", n / 100.0)),
        new("chord", -.44999), new("chord", .44999)
    ];

    // Fire independently at the published spawn positions. Advance weapon cadence
    // between samples while keeping the physics interval zero and restoring health.
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "clock")]
    private static extern ref Stopwatch RoomClock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "lastMove")]
    private static extern ref TimeSpan LastMove(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "_elapsed")]
    private static extern ref long StopwatchTicks(Stopwatch stopwatch);

    internal static bool Write(string beforePath, string afterPath, string output)
    {
        var before = Read(beforePath);
        var after = Read(afterPath);
        var oldHits = before.Hits.ToHashSet();
        var changes = after.Hits.Where(hit => !oldHits.Contains(hit)).ToArray();
        var paired = before.Hits.Select(Pair).ToHashSet();
        var newPairs = after.Hits.Select(Pair).Except(paired).Order().ToArray();
        var newVictims = after.Hits.Select(h => h.Victim).Except(before.Hits.Select(h => h.Victim)).Order().ToArray();
        var report = new {
            world = WorldKey,
            method = "All eight seats on both teams are occupied by stationary fitters. Fire the default M4A4 in both directions for every opposing seat pairing and four shooter/aim-seat stance combinations. Other occupants stand. Every shot is applied to the complete roster, including aims whose intended target is blocked. Record the seat taking actual armor or health loss. Between samples restore loadouts and advance weapon time with zero movement.",
            aims = Aims, angle = "Legacy aim uses atan2(offset, centre range); chord aim uses asin(offset / centre range). Aim indices start at zero. Seat numbers start at one.",
            limits = "Finite horizontal angles at fixed starts. This does not test moving players, other models or changing the stances of intervening occupants.",
            before = Summary(before), after = Summary(after),
            comparison = new { newVictims, newShooterVictimPairs = newPairs, newlyDamagingSamples = changes.Length, newDamage = Group(changes),
                passed = changes.Length == 0 }
        };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output, JsonSerializer.Serialize(report, Format) + "\n");
        return changes.Length == 0;
    }

    private static string Pair(Hit hit) => $"{hit.Shooter}>{hit.Victim}";

    private static object Summary(Edition edition) => new {
        edition.MapRevision, edition.ServerSha256, edition.AcceptedShots, damagingShots = edition.Hits.Length,
        interveningHits = edition.Hits.Count(h => h.Victim != h.AimSeat),
        legacyAllSeats = new {
            accepted = 128 * 4 * 17,
            intendedHits = edition.Hits.Count(h => h.AimIndex < 17 && h.Victim == h.AimSeat),
            interveningHits = edition.Hits.Count(h => h.AimIndex < 17 && h.Victim != h.AimSeat)
        },
        amberIntoFirstTwoCyanSeats = from shooter in new[] { "a1", "a3", "a5", "a7" }
            from victim in new[] { "c1", "c2" }
            select new { shooter, victim, actualHits = edition.Hits.Count(h => h.Shooter == shooter && h.Victim == victim) },
        originalLeadShots = 2 * 4 * 17,
        originalLeadDamage = edition.Hits.Count(h => h.AimIndex < 17 && h.Shooter[1] == '1' && h.AimSeat[1] == '1' && h.Victim == h.AimSeat),
        byShooterAndVictim = edition.Hits.GroupBy(Pair).OrderBy(g => g.Key).ToDictionary(g => g.Key, g => g.Count()),
        damage = Group(edition.Hits)
    };

    private static object Group(IEnumerable<Hit> hits) => hits.GroupBy(h => new { h.Shooter, h.AimSeat, h.Victim, h.ShooterCrouched, h.AimSeatCrouched })
        .Select(g => new { g.Key.Shooter, g.Key.AimSeat, g.Key.Victim, g.Key.ShooterCrouched, g.Key.AimSeatCrouched, aimIndices = g.Select(h => h.AimIndex) }).ToArray();

    private static Edition Read(string publication)
    {
        var context = new AssemblyLoadContext("Kestrel room replay", isCollectible: true);
        try
        {
            context.LoadFromAssemblyPath(Path.GetFullPath(Path.Combine(publication, "PrismYard.Server.dll")));
            var checker = context.LoadFromAssemblyPath(typeof(KestrelRoomDamage).Assembly.Location);
            var method = checker.GetType(nameof(KestrelRoomDamage), true)!.GetMethod(nameof(Capture), BindingFlags.NonPublic | BindingFlags.Static)!;
            return JsonSerializer.Deserialize<Edition>((string)method.Invoke(null, [publication])!)!;
        }
        finally { context.Unload(); }
    }

    private static string Capture(string publication)
    {
        static string Hash(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));
        var server = Hash(typeof(GameRoom).Assembly.Location);
        if (server != Hash(Path.Combine(publication, "PrismYard.Server.dll")))
            throw new InvalidDataException("The room did not load the selected publication's server.");
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get(WorldKey);
        var hits = new List<Hit>();
        int shots = 0;
        foreach (string team in new[] { "cyan", "amber" })
        for (int source = 0; source < 8; source++)
        for (int target = 0; target < 8; target++)
        foreach (bool sourceCrouched in new[] { false, true })
        foreach (bool targetCrouched in new[] { false, true })
        {
            var room = new GameRoom("kestrel-boarding", world, 8);
            var clock = RoomClock(room);
            clock.Reset();
            var players = Enumerable.Range(0, 16).Select(i => room.TryJoin($"Seat {i + 1}", "fitter")!).ToArray();
            var positions = players.Select(p => world.Spawn(p.Team, p.Slot)).ToArray();
            var shooter = players.Single(p => p.Team == team && p.Slot == source);
            var aimSeat = players.Single(p => p.Team != team && p.Slot == target);
            aimSeat.SetMovementInput(0, 0, aimSeat.Yaw, targetCrouched, false);
            double dx = aimSeat.X - shooter.X, dz = aimSeat.Z - shooter.Z;
            double centre = Math.Atan2(dx, dz), range = double.Hypot(dx, dz);

            for (int i = 0; i < Aims.Length; i++)
            {
                var aim = Aims[i];
                double angle = aim.Sweep == "legacy" ? Math.Atan2(aim.Metres, range) : Math.Asin(aim.Metres / range);
                shooter.SetMovementInput(0, 0, centre + angle, sourceCrouched, false);
                StopwatchTicks(clock) = (i + 1L) * Stopwatch.Frequency / 2;
                LastMove(room) = clock.Elapsed;
                shooter.Loadout.RestoreOnSpawn();
                int sequence = shooter.Loadout.PulseSequence;
                room.Apply(shooter, Fire);
                if (shooter.Loadout.PulseSequence != sequence + 1)
                    throw new InvalidDataException($"Shot rejected from {Seat(shooter)} to {Seat(aimSeat)} at sample {i}.");
                shots++;
                int damaged = 0;
                for (int k = 0; k < players.Length; k++)
                {
                    var p = players[k];
                    if (p.X != positions[k].X || p.Z != positions[k].Z)
                        throw new InvalidDataException($"Seat {Seat(p)} moved during an opening shot.");
                    if (p.Loadout.Hp < Loadout.FullHealth || p.Loadout.Armor < Loadout.FullArmor)
                    {
                        if (p.Team == team || ++damaged > 1) throw new InvalidDataException("Unexpected M4A4 damage.");
                        hits.Add(new Hit(Seat(shooter), Seat(aimSeat), Seat(p), sourceCrouched, targetCrouched, i));
                        p.Loadout.RestoreOnSpawn();
                    }
                    while (p.Outbox.TryRead(out _)) { }
                }
            }
        }
        return JsonSerializer.Serialize(new Edition(world.MapRevision, server, shots, hits.ToArray()));
    }

    private static string Seat(Player p) => $"{p.Team[0]}{p.Slot + 1}";
}
