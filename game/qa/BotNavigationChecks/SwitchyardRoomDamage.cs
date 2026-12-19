using System.Diagnostics;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.Loader;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class SwitchyardRoomDamage
{
    private const string WorldKey = "depot";
    private static readonly string[] Models = ["fitter", "signal", "wayfinder"];
    private static readonly string[] Teams = ["cyan", "amber"];
    private static readonly bool[] Stances = [false, true];

    private sealed record Aim(string Sweep, double Metres);
    private static readonly Aim[] Aims = [
        .. Enumerable.Range(-8, 17).Select(i => new Aim("legacy", i * .054)),
        .. Enumerable.Range(-45, 91).Where(i => i != 0).Select(i => new Aim("chord", i / 100.0)),
        new("chord", -.44999), new("chord", .44999)
    ];

    private static readonly ClientCommand Fire = new("pulse", null, null, null);
    private static readonly JsonSerializerOptions Format = new(JsonSerializerDefaults.Web) { WriteIndented = true, NewLine = "\n" };
    private sealed record Pose(string Shooter, string Target, string ShooterModel, string TargetModel, bool ShooterCrouched, bool TargetCrouched);
    private sealed record Hit(string Fixture, Pose Pose, int AimIndex, string Victim);
    private sealed record Edition(string MapRevision, string ServerSha256, Dictionary<string,int> Shots, Hit[] Hits);

    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "clock")]
    private static extern ref Stopwatch RoomClock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "lastMove")]
    private static extern ref TimeSpan LastMove(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "_elapsed")]
    private static extern ref long ClockTicks(Stopwatch clock);


    internal static bool Write(string oldPublication, string newPublication, string output)
    {
        var before = Read(oldPublication);
        var after = Read(newPublication);
        var differences = after.Hits.Except(before.Hits).ToArray();
        bool passed = differences.Length == 0;
        var report = new {
            world = WorldKey, aims = Aims,
            method = "All 16 spawn seats are occupied. Each uniform fixture tests 128 directed seat pairings, four shooter/aimed-player stance combinations and 109 actual M4A4 shots per pose. Use uniform Wayfinders for the new audit and uniform Fitters to reproduce the earlier recorded sweep. At the corners, cross cyan seats 4 and 5 with amber seats 4 and 5 in both directions. Test all nine ordered shooter/target model pairs there; the other 14 occupants are standing Wayfinders. Every fired shot records its actual damaged seat, including intervening players.",
            angle = "Legacy yaw is centre plus atan2(offset, range); chord yaw is centre plus asin(offset / range). Aim indices are zero-based; seats are one-based.",
            comparisonRule = "Reject a newly damaging fixture, pose, aim and victim combination, including an existing angle that switches victim. Residual earlier hits are reported.",
            limits = "Static occupied starts, finite aim angles, and standing bystanders. This does not simulate movement or every other player's stance.",
            before = Summary(before), after = Summary(after),
            comparison = new { passed, newlyDamagingSamples = differences.Length, newDamage = Group(differences) }
        };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output, JsonSerializer.Serialize(report, Format) + "\n");
        return passed;
    }

    private static object Group(IEnumerable<Hit> hits) => hits.GroupBy(h => new { h.Fixture, h.Pose, h.Victim })
        .Select(g => new { g.Key.Fixture, g.Key.Pose, g.Key.Victim, aimIndices = g.Select(h => h.AimIndex) }).ToArray();

    private static object Summary(Edition edition) => new {
        edition.MapRevision, edition.ServerSha256, acceptedShots = edition.Shots.Values.Sum(),
        fixtures = edition.Shots.Select(entry => {
            var hits = edition.Hits.Where(h => h.Fixture == entry.Key).ToArray();
            return new { fixture = entry.Key, acceptedShots = entry.Value, damagingShots = hits.Length,
                intendedHits = hits.Count(h => h.Victim == h.Pose.Target), interveningHits = hits.Count(h => h.Victim != h.Pose.Target),
                byShooterAndVictim = hits.GroupBy(h => $"{h.Pose.Shooter}>{h.Victim}").OrderBy(g => g.Key).ToDictionary(g => g.Key,g => g.Count()),
                amber6IntoCyan = new[] { "c1", "c3" }.Select(victim => new { victim,
                    aimedAtVictim = hits.Count(h => h.Pose.Shooter == "a6" && h.Pose.Target == victim && h.Victim == victim),
                    intercepts = hits.Count(h => h.Pose.Shooter == "a6" && h.Pose.Target != victim && h.Victim == victim) }) };
        }),
        cornerNearCentre = Group(edition.Hits.Where(h => h.Fixture == "mixedCorners" && Math.Abs(Aims[h.AimIndex].Metres) <= .01)),
        damage = Group(edition.Hits)
    };

    private static Edition Read(string publication)
    {
        var context = new AssemblyLoadContext("Switchyard room replay", isCollectible: true);
        try
        {
            context.LoadFromAssemblyPath(Path.GetFullPath(Path.Combine(publication, "PrismYard.Server.dll")));
            var checker = context.LoadFromAssemblyPath(typeof(SwitchyardRoomDamage).Assembly.Location);
            var capture = checker.GetType(nameof(SwitchyardRoomDamage), true)!.GetMethod(nameof(Capture), BindingFlags.Static | BindingFlags.NonPublic)!;
            return JsonSerializer.Deserialize<Edition>((string)capture.Invoke(null, [publication])!)!;
        }
        finally { context.Unload(); }
    }

    private static string Capture(string publication)
    {
        static string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
        var sha = Hash(typeof(GameRoom).Assembly.Location);
        if (sha != Hash(Path.Combine(publication, "PrismYard.Server.dll"))) throw new InvalidDataException("Wrong Switchyard server loaded.");
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get(WorldKey);

        var hits = new List<Hit>();
        var shots = new Dictionary<string,int> { ["uniformWayfinder"] = 0, ["uniformFitter"] = 0, ["mixedCorners"] = 0 };
        foreach (var team in Teams)
        for (int source = 0; source < 8; source++)
        for (int target = 0; target < 8; target++)
        foreach (bool sc in Stances)
        foreach (bool tc in Stances)
        {
            string shooter = Label(team, source);
            string aimSeat = Label(team == "cyan" ? "amber" : "cyan", target);
            Run("uniformWayfinder", new Pose(shooter, aimSeat, "wayfinder", "wayfinder", sc, tc), "wayfinder");
            Run("uniformFitter", new Pose(shooter, aimSeat, "fitter", "fitter", sc, tc), "fitter");
            if (source is 3 or 4 && target is 3 or 4)
                foreach (string shooterModel in Models)
                    foreach (string targetModel in Models)
                        Run("mixedCorners", new Pose(shooter, aimSeat, shooterModel, targetModel, sc, tc), "wayfinder");
        }
        if (shots["uniformWayfinder"] != 55808 || shots["uniformFitter"] != 55808 || shots["mixedCorners"] != 31392)
            throw new InvalidDataException("Incomplete Switchyard fixture.");
        return JsonSerializer.Serialize(new Edition(world.MapRevision, sha, shots, hits.ToArray()));

        void Run(string fixture, Pose pose, string bystanderModel)
        {
            var room = new GameRoom("switchyard-corner", world, 8);
            var clock = RoomClock(room);
            clock.Reset();
            var players = new Player[16];
            for (int i = 0; i < players.Length; i++)
            {
                string expected = Label(Teams[i % 2], i / 2);
                string model = expected == pose.Shooter ? pose.ShooterModel : expected == pose.Target ? pose.TargetModel : bystanderModel;
                var player = room.TryJoin($"Seat {i + 1}", model)!;
                if (Label(player.Team, player.Slot) != expected || player.Model != model)
                    throw new InvalidDataException("Unexpected seat assignment or model.");
                players[i] = player;
            }
            var source = players.Single(p => Label(p.Team, p.Slot) == pose.Shooter);
            var target = players.Single(p => Label(p.Team, p.Slot) == pose.Target);
            var starts = players.Select(p => world.Spawn(p.Team, p.Slot)).ToArray();
            target.SetMovementInput(0, 0, target.Yaw, pose.TargetCrouched, false);
            double dx = target.X - source.X, dz = target.Z - source.Z;
            double range = double.Hypot(dx, dz), yaw = Math.Atan2(dx, dz);
            for (int iAim = 0; iAim < Aims.Length; iAim++)
            {
                var aim = Aims[iAim];
                double angle = aim.Sweep == "legacy" ? Math.Atan2(aim.Metres, range) : Math.Asin(aim.Metres / range);
                source.SetMovementInput(0, 0, yaw + angle, pose.ShooterCrouched, false);
                // Advance the real magazine cadence without integrating movement or recoil at spawn.
                ClockTicks(clock) = (iAim + 1L) * Stopwatch.Frequency / 2;
                LastMove(room) = clock.Elapsed;
                source.Loadout.RestoreOnSpawn();
                int sequence = source.Loadout.PulseSequence;
                room.Apply(source, Fire);
                if (source.Loadout.PulseSequence != sequence + 1) throw new InvalidDataException($"Rejected Switchyard shot: {pose}, sample {iAim}.");
                string? victim = null;
                for (int i = 0; i < players.Length; i++)
                {
                    var player = players[i];
                    if (player.X != starts[i].X || player.Z != starts[i].Z) throw new InvalidDataException("Opening shot moved a player.");
                    if (player.Loadout.Hp < Loadout.FullHealth || player.Loadout.Armor < Loadout.FullArmor)
                    {
                        if (victim != null || player.Team == source.Team) throw new InvalidDataException("Unexpected M4A4 damage.");
                        victim = Label(player.Team, player.Slot);
                        hits.Add(new Hit(fixture, pose, iAim, victim));
                        player.Loadout.RestoreOnSpawn();
                    }
                    while (player.Outbox.TryRead(out _)) { }
                }
                shots[fixture]++;
            }
        }
    }

    private static string Label(string team, int slot) => $"{team[0]}{slot + 1}";
}
