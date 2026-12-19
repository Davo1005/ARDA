using System.Diagnostics;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.Loader;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class SaffronRoomDamage
{
    private const string WorldKey = "saffron-tideworks";
    private static readonly string[] Models = ["fitter", "signal", "wayfinder"];
    private static readonly string[] Teams = ["cyan", "amber"];
    private static readonly bool[] Stances = [false, true];
    private static readonly int[] Sweep = Enumerable.Range(-8, 17).ToArray();
    private static readonly ClientCommand Fire = new("pulse", null, null, null);
    private static readonly JsonSerializerOptions Format = new(JsonSerializerDefaults.Web) { WriteIndented = true, NewLine = "\n" };

    private sealed record Pose(string Shooter, string Target, string ShooterModel, string TargetModel, bool ShooterCrouched, bool TargetCrouched);
    private sealed record Hit(string Fixture, Pose Pose, int OffsetIndex, string Victim);
    private sealed record Centre(Pose Pose, double ShooterY, double TargetY, double Yaw, double Elevation,
        bool TorsoVisible, double? SolidMetres, string? Victim);
    private sealed record Edition(string Revision, string ServerSha256, int SweepShots, Hit[] Hits, Centre[] Centres);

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
        var oldHits = before.Hits.ToHashSet();
        var newHits = after.Hits.Where(h => !oldHits.Contains(h)).ToArray();
        var centreHits = after.Hits.Where(h => h.OffsetIndex == 0).ToArray();
        bool passed = newHits.Length == 0 && centreHits.Length == 0;
        var report = new {
            world = WorldKey, models = Models,
            method = "Focal fixture: fire once along the exact centre between cyan 7 and amber 6 in both directions, all nine shooter/target model pairings, all four stances, and fourteen standing fitters. Uniform fixture: three fully occupied 8v8 rosters (one per model), all 128 opposing seat directions, four shooter/target stance combinations, and 17 horizontal offsets per direction. Nonparticipants stand. Every aim fires an accepted default M4A4 shot at stationary spawn positions. The victim is the player whose health or armor fell.",
            offsetMetres = "Signed offset index times 0.054 metres; yaw is centre yaw plus atan2(offset, horizontal range). Focal yaw and elevation are in radians.",
            comparisonRule = "Reject any new damaging fixture/pose/offset/victim combination or any candidate centre shot that damages an occupant. Focal and uniform centre shots are independent fixtures.",
            limits = "Static starts and sampled aim angles. Uniform sweeps do not enumerate all mixed-model rosters or intervening stances.",
            before = Summary(before), after = Summary(after),
            comparison = new { passed, newlyDamagingSamples = newHits.Length, newDamage = Group(newHits),
                damagingCentreSamples = centreHits.Length, centreDamage = Group(centreHits) }
        };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output, JsonSerializer.Serialize(report, Format) + "\n");
        return passed;
    }

    private static object Group(IEnumerable<Hit> hits) => hits.GroupBy(h => new { h.Fixture, h.Pose, h.Victim })
        .Select(g => new { g.Key.Fixture, g.Key.Pose, g.Key.Victim, offsetIndices = g.Select(h => h.OffsetIndex) }).ToArray();

    private static object Summary(Edition edition) => new {
        edition.Revision, edition.ServerSha256, focalShots = edition.Centres.Length, edition.SweepShots,
        acceptedShots = edition.SweepShots + edition.Centres.Length, damagingShots = edition.Hits.Length,
        interceptions = edition.Hits.Count(h => h.Victim != h.Pose.Target),
        centreHitsByDirection = edition.Centres.GroupBy(c => c.Pose.Shooter)
            .ToDictionary(g => g.Key, g => g.Count(c => c.Victim != null)),
        uniformSweep = Models.Select(model => {
            var hits = edition.Hits.Where(h => h.Fixture == "uniform" && h.Pose.ShooterModel == model).ToArray();
            return new { model, shots = 128 * 4 * Sweep.Length, intendedHits = hits.Count(h => h.Victim == h.Pose.Target),
                interceptions = hits.Count(h => h.Victim != h.Pose.Target), centreHits = hits.Count(h => h.OffsetIndex == 0) };
        }),
        focal = edition.Centres, damage = Group(edition.Hits)
    };

    private static Edition Read(string publication)
    {
        var context = new AssemblyLoadContext("Saffron room replay", isCollectible: true);
        try
        {
            context.LoadFromAssemblyPath(Path.GetFullPath(Path.Combine(publication, "PrismYard.Server.dll")));
            var checker = context.LoadFromAssemblyPath(typeof(SaffronRoomDamage).Assembly.Location);
            var capture = checker.GetType(nameof(SaffronRoomDamage), true)!.GetMethod(nameof(Capture), BindingFlags.Static | BindingFlags.NonPublic)!;
            return JsonSerializer.Deserialize<Edition>((string)capture.Invoke(null, [publication])!)!;
        }
        finally { context.Unload(); }
    }

    private static string Capture(string publication)
    {
        static string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
        var sha = Hash(typeof(GameRoom).Assembly.Location);
        if (sha != Hash(Path.Combine(publication, "PrismYard.Server.dll"))) throw new InvalidDataException("Wrong Saffron server loaded.");
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get(WorldKey);
        var mesh = BotNavigationMesh.Load(world).GetAwaiter().GetResult();
        var hits = new List<Hit>();
        var centres = new List<Centre>();
        int sweepShots = 0;
        foreach (var team in Teams)
        for (int source = 0; source < 8; source++)
        for (int target = 0; target < 8; target++)
        foreach (string shooterModel in Models)
        {
            string shooter = Label(team, source);
            string aimSeat = Label(team == "cyan" ? "amber" : "cyan", target);
            bool focal = (shooter, aimSeat) is ("c7", "a6") or ("a6", "c7");
            foreach (bool sc in Stances)
            foreach (bool tc in Stances)
            {
                var uniform = new Pose(shooter, aimSeat, shooterModel, shooterModel, sc, tc);
                Run(uniform, false);
                if (focal)
                    foreach (string model in Models)
                        Run(uniform with { TargetModel = model }, true);
            }
        }
        if (centres.Count != 72 || sweepShots != 3 * 128 * 4 * 17) throw new InvalidDataException("Incomplete Saffron fixture.");
        return JsonSerializer.Serialize(new Edition(world.MapRevision, sha, sweepShots, hits.ToArray(), centres.ToArray()));

        void Run(Pose pose, bool centreOnly)
        {
            var room = new GameRoom("saffron-centre", world, 8);
            var clock = RoomClock(room);
            clock.Reset();
            var players = new Player[16];
            for (int i = 0; i < players.Length; i++)
            {
                string expected = Label(Teams[i % 2], i / 2);
                string model = pose.ShooterModel;
                if (centreOnly)
                    model = expected == pose.Shooter ? pose.ShooterModel : expected == pose.Target ? pose.TargetModel : "fitter";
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
            foreach (int offset in centreOnly ? [0] : Sweep)
            {
                source.SetMovementInput(0, 0, yaw + Math.Atan2(offset * .054, range), pose.ShooterCrouched, false);
                // Advance the real magazine cadence without integrating movement or recoil at spawn.
                ClockTicks(clock) = (offset + 9L) * Stopwatch.Frequency / 2;
                LastMove(room) = clock.Elapsed;
                source.Loadout.RestoreOnSpawn();
                int sequence = source.Loadout.PulseSequence;
                room.Apply(source, Fire);
                if (source.Loadout.PulseSequence != sequence + 1) throw new InvalidDataException($"Rejected Saffron shot: {pose}, offset {offset}.");
                string? victim = null;
                for (int i = 0; i < players.Length; i++)
                {
                    var player = players[i];
                    if (player.X != starts[i].X || player.Z != starts[i].Z) throw new InvalidDataException("Opening shot moved a player.");
                    if (player.Loadout.Hp < Loadout.FullHealth || player.Loadout.Armor < Loadout.FullArmor)
                    {
                        if (victim != null || player.Team == source.Team) throw new InvalidDataException("Unexpected M4A4 damage.");
                        victim = Label(player.Team, player.Slot);
                        hits.Add(new Hit(centreOnly ? "focal" : "uniform", pose, offset, victim));
                        player.Loadout.RestoreOnSpawn();
                    }
                    while (player.Outbox.TryRead(out _)) { }
                }
                if (centreOnly)
                {
                    double slope = (target.TorsoY - source.TorsoY) / range;
                    if (!Arena.TryTargetDistance(source, target, dx / range, dz / range, out double entry, out _))
                        throw new InvalidDataException("Centre yaw missed the target cylinder.");
                    var solid = world.TracePulse(source.X, source.TorsoY, source.Z, dx / range, dz / range, slope, entry);
                    var visible = mesh.Visible(BotPoint.At(source), BotPoint.At(target), source.TorsoY, target.TorsoY);
                    centres.Add(new Centre(pose, source.TorsoY, target.TorsoY, yaw, Math.Atan(slope), visible, solid?.Distance, victim));
                }
                else sweepShots++;
            }
        }
    }

    private static string Label(string team, int slot) => $"{team[0]}{slot + 1}";
}
