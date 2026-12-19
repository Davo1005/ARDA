using System.Text.Json;
using PrismYard.Server;

internal static class RosevaultRoomDamage
{
    private const string WorldKey = "yerevan";
    private static readonly string[] Models = ["fitter", "signal", "wayfinder"];
    private static readonly bool[] Stances = [false, true];
    private static readonly double[] Offsets = [
        .. Enumerable.Range(-8, 17).Select(i => .054 * i), -.01, .01, -.44999, .44999
    ];
    private static readonly JsonSerializerOptions Format = new(JsonSerializerDefaults.Web) { WriteIndented = true, NewLine = "\n" };

    private sealed record Pose(string Source, string Target, string SourceModel, string TargetModel,
        bool SourceCrouched, bool TargetCrouched, string InterceptorState, string? InterceptorModel);
    private sealed record Hit(Pose Pose, int AimIndex, string Victim);
    private sealed record Centre(Pose Pose, double Yaw, bool TargetReachable, bool? InterceptorReachable, string? ActualVictim);
    private sealed record Edition(string MapRevision, string ServerSha256, Dictionary<string,double[]> PositionsXZ,
        int UniformShots, Centre[] Intercepts, Hit[] Damage);

    internal static bool Write(string oldPublication, string newPublication, string output, bool westApproach = false)
    {
        var before = RoomDamageReplay.Read<Edition>(oldPublication, typeof(RosevaultRoomDamage), nameof(Capture));
        var after = RoomDamageReplay.Read<Edition>(newPublication, typeof(RosevaultRoomDamage), nameof(Capture));
        var additions = after.Damage.Except(before.Damage).ToArray();
        var centres = after.Damage.Where(h => Offsets[h.AimIndex] == 0).ToArray();
        var disallowed = centres.Where(h => !(westApproach && h.Pose.Source is ("c1" or "c5") &&
            h.Pose.Target == "a7" && h.Victim == "a3")).ToArray();
        var west = after.Damage.Where(IsWestApproach).ToArray();
        bool passed = additions.Length == 0 && disallowed.Length == 0 && (!westApproach || west.Length == 0);
        var report = new {
            world = WorldKey, models = Models, offsetsMetres = Offsets,
            method = "Fire every sampled default M4A4 shot and identify the actual seat losing armor or health. Uniform rosters cover all three models and all 128 opposing seat directions at 21 lateral offsets, crossing both stances for shooter and target. Others stand. Aim yaw = centre yaw + atan2(offset, centre range).",
            interceptorFixture = "At centre yaw from C1/C5 to A7, cross shooter, target and A3 model heights and both shooter/target stances. Thirteen other fitters stand at spawn. A3 stands, crouches, moves one native swept metre east while standing, or is removed from the started fixture. Absent has no model and is sampled once per shooter/target combination. TargetReachable and InterceptorReachable independently test each cylinder at the same actual yaw. ActualVictim comes from the room shot.",
            criterion = westApproach ? "west-approach" : "all-centres",
            comparisonRule = "Both criteria reject any newly damaging pose/offset/victim, including transfers. The default also rejects every remaining centre hit. --west-approach requires zero damage when aiming at or actually hitting A3 from C6, or C2/C6 from A3, at every sampled offset. Its only permitted centre outcomes are unchanged C1/C5 aim at A7 hitting A3.",
            limits = "Static starts, fixed bystander stances and finite angles. The absent fixture isolates recipient selection from the normal leave-and-restart lifecycle.",
            before = Summarize(before), after = Summarize(after),
            comparison = new { passed, newOrTransferredSamples = additions.Length, newDamage = Group(additions),
                remainingCentreHits = centres.Length, disallowedCentreHits = disallowed.Length,
                c1CentreInterceptions = centres.Count(h => h.Pose.Source == "c1" && h.Pose.Target == "a7" && h.Victim == "a3"),
                c5CentreInterceptions = centres.Count(h => h.Pose.Source == "c5" && h.Pose.Target == "a7" && h.Victim == "a3"),
                westHitsBefore = before.Damage.Count(IsWestApproach), westHitsAfter = west.Length,
                westResidual = Group(west), centreDamage = Group(centres) }
        };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output, JsonSerializer.Serialize(report, Format) + "\n");
        return passed;
    }

    private static bool IsWestApproach(Hit h) => h.Pose.Source switch {
        "c6" => h.Pose.Target == "a3" || h.Victim == "a3",
        "a3" => h.Pose.Target is "c2" or "c6" || h.Victim is "c2" or "c6",
        _ => false
    };

    private static object Group(IEnumerable<Hit> damage) => damage.GroupBy(h => new { h.Pose, h.Victim })
        .Select(g => new { g.Key.Pose, g.Key.Victim, aimIndices = g.Select(h => h.AimIndex) }).ToArray();

    private static object Summarize(Edition e) => new {
        e.MapRevision, e.ServerSha256, e.PositionsXZ, e.UniformShots, focalShots = e.Intercepts.Length,
        acceptedShots = e.UniformShots + e.Intercepts.Length,
        uniform = Models.Select(m => {
            var hits = e.Damage.Where(h => h.Pose.InterceptorState == "uniform" && h.Pose.SourceModel == m).ToArray();
            return new { model = m, shots = 128 * 4 * Offsets.Length,
                intendedHits = hits.Count(h => h.Victim == h.Pose.Target),
                intercepted = hits.Count(h => h.Victim != h.Pose.Target), centreHits = hits.Count(h => Offsets[h.AimIndex] == 0) };
        }),
        focalRecipients = e.Intercepts.GroupBy(c => new { c.Pose.Source, c.Pose.InterceptorState })
            .Select(g => new { g.Key.Source, g.Key.InterceptorState, outcomes = g.GroupBy(c => c.ActualVictim ?? "miss").ToDictionary(v => v.Key, v => v.Count()) }),
        centreTrials = e.Intercepts, damage = Group(e.Damage)
    };

    private static string Capture(string publication)
    {
        var sha = RoomDamageReplay.ServerHash(publication);
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get(WorldKey);
        var positions = new Dictionary<string,double[]>();
        foreach (string team in new[] { "cyan", "amber" })
        for (int slot = 0; slot < 8; slot++)
        {
            var s = world.Spawn(team, slot);
            positions.Add($"{team[0]}{slot + 1}", [s.X, s.Z]);
        }
        var damage = new List<Hit>();
        var centres = new List<Centre>();
        int uniformShots = 0;
        foreach (char sourceTeam in new[] { 'c', 'a' })
        for (int shooter = 1; shooter <= 8; shooter++)
        for (int target = 1; target <= 8; target++)
        foreach (string model in Models)
        foreach (bool sc in Stances)
        foreach (bool tc in Stances)
        {
            var pose = new Pose($"{sourceTeam}{shooter}", $"{(sourceTeam == 'c' ? 'a' : 'c')}{target}",
                model, model, sc, tc, "uniform", null);
            var room = new StationaryDamageRoom(world, _ => model);
            var actor = room[pose.Source];
            var other = room[pose.Target];
            other.SetMovementInput(0, 0, other.Yaw, tc, false);
            var dx = other.X - actor.X;
            var dz = other.Z - actor.Z;
            var yaw = Math.Atan2(dx, dz);
            var range = double.Hypot(dx, dz);
            for (int i = 0; i < Offsets.Length; i++)
            {
                var actual = room.FireAt(actor, yaw + Math.Atan2(Offsets[i], range), sc);
                if (actual != null) damage.Add(new(pose, i, actual));
                uniformShots++;
            }
        }

        foreach (string shooter in new[] { "c1", "c5" })
        foreach (string sm in Models)
        foreach (string tm in Models)
        foreach (bool sc in Stances)
        foreach (bool tc in Stances)
        {
            var pose = new Pose(shooter, "a7", sm, tm, sc, tc, "absent", null);
            Inspect(pose);
            foreach (string blocker in Models)
                foreach (var state in new[] { "standing", "crouched", "movedEast" })
                    Inspect(pose with { InterceptorState = state, InterceptorModel = blocker });
        }
        if (uniformShots != 3 * 128 * 4 * Offsets.Length || centres.Count != 720)
            throw new InvalidDataException("Incomplete Rosevault damage replay.");
        return JsonSerializer.Serialize(new Edition(world.MapRevision, sha, positions, uniformShots, centres.ToArray(), damage.ToArray()));

        void Inspect(Pose pose)
        {
            var room = new StationaryDamageRoom(world, seat => seat == pose.Source ? pose.SourceModel :
                seat == "a7" ? pose.TargetModel : seat == "a3" ? pose.InterceptorModel ?? "fitter" : "fitter");
            var actor = room[pose.Source];
            var target = room["a7"];
            var blocker = room["a3"];
            bool absent = pose.InterceptorState == "absent";
            if (absent) room.OmitBeforeFirstShot("a3");
            else if (pose.InterceptorState == "movedEast")
            {
                double x = blocker.X, z = blocker.Z;
                blocker.MoveByDevice(Math.PI / 2, 1.0, world);
                if (!blocker.Grounded || !world.CanOccupy(blocker.X, blocker.Z) ||
                    Math.Abs(blocker.X - (x + 1)) > 1e-7 || Math.Abs(blocker.Z - z) > 1e-7)
                    throw new InvalidDataException("A3 could not move one metre east.");
                positions["a3MovedEast"] = [blocker.X, blocker.Z];
            }
            blocker.SetMovementInput(0, 0, blocker.Yaw, pose.InterceptorState == "crouched", false);
            target.SetMovementInput(0, 0, target.Yaw, pose.TargetCrouched, false);
            double yaw = Math.Atan2(target.X - actor.X, target.Z - actor.Z);
            actor.SetMovementInput(0, 0, yaw, pose.SourceCrouched, false);
            bool reachable = world.PulseReaches(actor, target);
            bool? intercepted = absent ? null : world.PulseReaches(actor, blocker);
            var actual = room.FireAt(actor, yaw, pose.SourceCrouched);
            centres.Add(new(pose, yaw, reachable, intercepted, actual));
            if (actual != null) damage.Add(new(pose, Array.IndexOf(Offsets, 0.0), actual));
        }
    }
}
