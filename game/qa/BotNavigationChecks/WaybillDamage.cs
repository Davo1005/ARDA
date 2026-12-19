using System.Text.Json;
using PrismYard.Server;

// The station line runs through two other seats. Track the person actually
// injured for every shot, including shots made through a friendly silhouette.
internal static class WaybillDamage
{
    private static readonly double[] Offsets = Enumerable.Range(-45, 91).Select(i => i / 100d)
        .Concat(Enumerable.Range(-8, 17).Select(i => i * .054))
        .Concat([-.44999, .44999]).Distinct().Order().ToArray();
    private static readonly bool[] Stances = [false, true];
    private static readonly string[] Models = ["wayfinder", "fitter", "signal"];
    private sealed record Fixture(string Condition, string Shooter, string Aim, string ShooterModel,
        string AimModel, string A3Model, bool ShooterLow, bool AimLow);
    private sealed record Hit(Fixture Pose, int Index, string Victim);
    private sealed record Run(string Revision, string Server, Dictionary<string,int> Shots, List<Hit> Damage);

    public static bool Write(string previous, string current, string output, bool retained = false)
    {
        var before = RoomDamageReplay.Read<Run>(previous, typeof(WaybillDamage), nameof(Capture));
        var after = RoomDamageReplay.Read<Run>(current, typeof(WaybillDamage), nameof(Capture));
        var additions = after.Damage.Except(before.Damage).ToArray();
        var removed = before.Damage.Except(after.Damage).ToArray();
        bool gateClosed = !after.Damage.Any(h => h.Pose.Shooter == "c8" && h.Victim == "a3");
        bool BoardHit(Hit h) => h.Pose.Condition == "occupied" && h.Victim == "a3" &&
            h.Pose.Shooter is "c1" or "c5" && Offsets[h.Index] == .054;
        // The original fixture measures the two extensions against unbound cover.
        // Later artwork must preserve every victim, including the known centre hits.
        bool expected = retained
            ? before.Damage.SequenceEqual(after.Damage) && !after.Damage.Any(BoardHit)
            : before.Damage.Any(h => h.Pose.Shooter == "c8" && h.Victim == "a3") &&
              new[] { "c1", "c5" }.All(shooter => removed.Any(h => h.Pose.Shooter == shooter && BoardHit(h)));
        bool passed = additions.Length == 0 && before.Shots.SequenceEqual(after.Shots) && gateClosed && expected;
        var report = new {
            method = "Fire the M4A4 in a stopped room at centre yaw + atan2(offset, range). Test all opposing pairs in two uniform rosters, then C1 and C5 aiming at A7 with mixed models. Other seats are standing Wayfinders. noA3 repeats the absent seat for each of its three model assignments.",
            criterion = retained
                ? "Require the same accepted shots and recipients with both bindings intact. Preserve the C8 gate and the occupied +54 mm closures."
                : "Require fewer occupied A3 hits at +54 mm from each shooter, closure of C8 to A3 and no new damage or transfers. Count all residual centre hits separately.",
            offsetsMetres = Offsets, before = Summary(before), after = Summary(after),
            removed = removed.Length, newlyDamaging = additions.Length, failures = additions.Take(12), passed
        };
        File.WriteAllText(output, JsonSerializer.Serialize(report,
            new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true, NewLine = "\n" }) + "\n");
        return passed;
    }

    private static object Summary(Run run) => new {
        run.Revision, run.Server, run.Shots, accepted = run.Shots.Values.Sum(), damaging = run.Damage.Count,
        centre = run.Damage.Count(h => Offsets[h.Index] == 0),
        samples = run.Damage.GroupBy(h => new { h.Pose.Condition, h.Pose.Shooter, h.Pose.Aim, h.Victim })
            .Select(g => new { g.Key, offsets = g.GroupBy(h => h.Index).OrderBy(k => k.Key)
                .Select(k => new { metres = Offsets[k.Key], count = k.Count() }) })
    };

    private static string Capture(string publication)
    {
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("yerevan");
        var run = new Run(world.MapRevision, RoomDamageReplay.ServerHash(publication), [], []);
        foreach (var team in new[] { "c", "a" })
        for (int s = 1; s <= 8; ++s)
        for (int t = 1; t <= 8; ++t)
        foreach (var model in new[] { "wayfinder", "fitter" })
        foreach (bool low in Stances)
        foreach (bool targetLow in Stances)
            Fire(new("uniform", team + s, (team == "c" ? "a" : "c") + t, model, model, model, low, targetLow));

        foreach (var seat in new[] { "c1", "c5" })
        foreach (var shooter in Models)
        foreach (var target in Models)
        foreach (var blocker in Models)
        foreach (bool low in Stances)
        foreach (bool targetLow in Stances)
        foreach (var test in new[] { "occupied", "A3crouch", "noA3", "noC1", "C1crouch" })
        {
            if (seat == "c1" && test is "noC1" or "C1crouch") continue;
            Fire(new(test, seat, "a7", shooter, target, blocker, low, targetLow));
        }
        return JsonSerializer.Serialize(run);

        void Fire(Fixture f)
        {
            var room = new StationaryDamageRoom(world, seat =>
                f.Condition == "uniform" || seat == f.Shooter ? f.ShooterModel :
                seat == f.Aim ? f.AimModel : seat == "a3" ? f.A3Model : "wayfinder");
            var p = room[f.Shooter];
            var t = room[f.Aim];
            t.SetMovementInput(0, 0, t.Yaw, f.AimLow, false);
            if (f.Condition == "noC1") room.OmitBeforeFirstShot("c1");
            if (f.Condition == "noA3") room.OmitBeforeFirstShot("a3");
            if (f.Condition is "A3crouch" or "C1crouch")
            {
                var other = room[f.Condition == "A3crouch" ? "a3" : "c1"];
                other.SetMovementInput(0, 0, other.Yaw, true, false);
            }
            double dx = t.X - p.X, dz = t.Z - p.Z, range = double.Hypot(dx, dz), yaw = Math.Atan2(dx, dz);
            run.Shots[f.Condition] = run.Shots.GetValueOrDefault(f.Condition) + Offsets.Length;
            for (int i = 0; i < Offsets.Length; i++)
            {
                var victim = room.FireAt(p, yaw + Math.Atan2(Offsets[i], range), f.ShooterLow);
                if (victim != null) run.Damage.Add(new(f, i, victim));
            }
        }
    }
}
