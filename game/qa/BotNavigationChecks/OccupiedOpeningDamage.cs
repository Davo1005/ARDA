using System.Text.Json;
using PrismYard.Server;

internal static class OccupiedOpeningDamage
{
    internal sealed record Scenario(string World, string MixedFixture, int DirectedPairs,
        string Description, Func<string, string, bool> MixedPair,
        Func<string, string, string?>? OmittedSeat = null, bool IsolatePair = false,
        bool RequireNoInterceptions = false, bool RequireMixedPairSafe = false);
    private static readonly string[] Models = ["fitter", "signal", "wayfinder"];
    private static readonly string[] Teams = ["cyan", "amber"];
    private static readonly bool[] Stances = [false, true];

    private sealed record Aim(string Sweep, double Metres);
    private static readonly Aim[] Aims = [
        .. Enumerable.Range(-8, 17).Select(i => new Aim("legacy", i * .054)),
        .. Enumerable.Range(-45, 91).Where(i => i != 0).Select(i => new Aim("chord", i / 100.0)),
        new("chord", -.44999), new("chord", .44999)
    ];

    private static readonly JsonSerializerOptions Format = new(JsonSerializerDefaults.Web) { WriteIndented = true, NewLine = "\n" };
    private sealed record Pose(string Shooter, string Target, string ShooterModel, string TargetModel, bool ShooterCrouched, bool TargetCrouched);
    private sealed record Hit(string Fixture, Pose Pose, int AimIndex, string Victim);
    private sealed record Edition(string MapRevision, string ServerSha256, Dictionary<string,int> Shots, Hit[] Hits);

    internal static bool Write(string oldPublication, string newPublication, string output,
        Type owner, string captureMethod, Scenario scenario)
    {
        var before = RoomDamageReplay.Read<Edition>(oldPublication, owner, captureMethod);
        var after = RoomDamageReplay.Read<Edition>(newPublication, owner, captureMethod);
        var differences = after.Hits.Except(before.Hits).ToArray();
        bool passed = differences.Length == 0 &&
            (!scenario.RequireMixedPairSafe || !after.Hits.Any(h => scenario.MixedPair(h.Pose.Shooter, h.Pose.Target))) &&
            (!scenario.RequireNoInterceptions || after.Hits.All(h => h.Pose.Target == h.Victim));
        var report = new {
            world = scenario.World, aims = Aims,
            method = scenario.Description,
            angle = "Legacy yaw is centre plus atan2(offset, range); chord yaw is centre plus asin(offset / range). Aim indices are zero-based; seats are one-based.",
            comparisonRule = "Reject a newly damaging fixture, pose, aim and victim combination, including an existing angle that switches victim. " +
                (scenario.RequireNoInterceptions ? "Every hit must reach the intended target." : "Residual earlier hits are reported."),
            limits = "Static occupied starts, finite aim angles, and standing bystanders. This does not simulate movement or every other player's stance.",
            before = Summary(before, scenario), after = Summary(after, scenario),
            comparison = new { passed, newlyDamagingSamples = differences.Length, newDamage = Group(differences) }
        };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output, JsonSerializer.Serialize(report, Format) + "\n");
        return passed;
    }

    private static object Group(IEnumerable<Hit> hits) => hits.GroupBy(h => new { h.Fixture, h.Pose, h.Victim })
        .Select(g => new { g.Key.Fixture, g.Key.Pose, g.Key.Victim, aimIndices = g.Select(h => h.AimIndex) }).ToArray();

    private static object Summary(Edition edition, Scenario scenario) => new {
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
        cornerNearCentre = Group(edition.Hits.Where(h => h.Fixture == scenario.MixedFixture && Math.Abs(Aims[h.AimIndex].Metres) <= .01)),
        damage = Group(edition.Hits)
    };

    internal static string Capture(string publication, Scenario scenario)
    {
        var sha = RoomDamageReplay.ServerHash(publication);
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get(scenario.World);

        var hits = new List<Hit>();
        var shots = new Dictionary<string,int> { ["uniformWayfinder"] = 0, ["uniformFitter"] = 0, [scenario.MixedFixture] = 0 };
        if (scenario.OmittedSeat != null) shots["withoutIntervening"] = 0;
        if (scenario.IsolatePair) shots["isolatedPair"] = 0;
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
            if (!scenario.MixedPair(shooter, aimSeat)) continue;
            string? omitted = scenario.OmittedSeat?.Invoke(shooter, aimSeat);
            if (omitted != null)
                Run("withoutIntervening", new Pose(shooter, aimSeat, "wayfinder", "wayfinder", sc, tc), "wayfinder", omitted);
            if (scenario.IsolatePair)
                Run("isolatedPair", new Pose(shooter, aimSeat, "wayfinder", "wayfinder", sc, tc), "wayfinder", isolate: true);
            foreach (string shooterModel in Models)
            foreach (string targetModel in Models)
                Run(scenario.MixedFixture, new Pose(shooter, aimSeat, shooterModel, targetModel, sc, tc), "wayfinder");
        }
        int aimedShots = scenario.DirectedPairs * Stances.Length * Stances.Length * Aims.Length;
        if (shots["uniformWayfinder"] != 55808 || shots["uniformFitter"] != 55808 ||
            shots[scenario.MixedFixture] != aimedShots * Models.Length * Models.Length ||
            (scenario.OmittedSeat != null && shots["withoutIntervening"] != aimedShots) ||
            (scenario.IsolatePair && shots["isolatedPair"] != aimedShots))
            throw new InvalidDataException($"Incomplete occupied-room fixture for {scenario.World}.");
        return JsonSerializer.Serialize(new Edition(world.MapRevision, sha, shots, hits.ToArray()));

        void Run(string fixture, Pose pose, string bystanderModel, string? omitted = null, bool isolate = false)
        {
            var room = new StationaryDamageRoom(world, seat =>
                seat == pose.Shooter ? pose.ShooterModel : seat == pose.Target ? pose.TargetModel : bystanderModel);
            if (omitted != null) room.OmitBeforeFirstShot(omitted);
            if (isolate)
            {
                // Retain both original slots and spawn points, even when the first seats are empty.
                foreach (string side in Teams)
                for (int slot = 0; slot < 8; slot++)
                {
                    string seat = Label(side, slot);
                    if (seat != pose.Shooter && seat != pose.Target) room.OmitBeforeFirstShot(seat);
                }
            }
            var source = room[pose.Shooter];
            var target = room[pose.Target];
            target.SetMovementInput(0, 0, target.Yaw, pose.TargetCrouched, false);
            double dx = target.X - source.X, dz = target.Z - source.Z;
            double range = double.Hypot(dx, dz), yaw = Math.Atan2(dx, dz);
            for (int iAim = 0; iAim < Aims.Length; iAim++)
            {
                var aim = Aims[iAim];
                double angle = aim.Sweep == "legacy" ? Math.Atan2(aim.Metres, range) : Math.Asin(aim.Metres / range);
                var victim = room.FireAt(source, yaw + angle, pose.ShooterCrouched);
                if (victim != null) hits.Add(new Hit(fixture, pose, iAim, victim));
                shots[fixture]++;
            }
        }
    }

    private static string Label(string team, int slot) => $"{team[0]}{slot + 1}";
}
