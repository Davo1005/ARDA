using System.Text.Json;
using PrismYard.Server;

internal static class BreakwaterAngles
{
    private static readonly (string Cyan, string Amber)[] Pairs =
        [("c1","a3"), ("c2","a3"), ("c3","a3"), ("c8","a3"), ("c7","a8")];

    public static void Main(string[] args)
    {
        if (args is not [var baseline, var candidate, var folder])
            throw new ArgumentException("Goldrim, Claylight, scratch directory");
        Directory.CreateDirectory(folder);
        if (!BreakwaterRoomDamage.Write(baseline, candidate, Path.Combine(folder, "coarse.json")))
            throw new InvalidDataException("New occupied-room damage.");
        foreach (var (tag, publication) in new[] { ("before", baseline), ("after", candidate) })
        {
            var data = RoomDamageReplay.Read<JsonElement>(publication, typeof(BreakwaterAngles), nameof(Measure));
            File.WriteAllText(Path.Combine(folder, tag + ".json"), data.GetRawText());
        }
    }

    private static string Measure(string publication)
    {
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("harbor");
        var starts = new Dictionary<string,double[]>();
        var scans = new Dictionary<string,string>();
        var controls = new Dictionary<string,int[]>();
        var models = new[] { "fitter", "signal", "wayfinder" };
        var steps = new Dictionary<string,string>();
        var approach = new List<object>();
        foreach (var (cyan, amber) in Pairs)
        foreach (var (source, target) in new[] { (cyan, amber), (amber, cyan) })
        {
            var key = source + ">" + target;
            var room = new StationaryDamageRoom(world, _ => "wayfinder");
            var a = room[source];
            var b = room[target];
            starts[source] = [a.X,a.Z,a.Yaw];
            starts[target] = [b.X,b.Z,b.Yaw];
            var range = double.Hypot(b.X-a.X,b.Z-a.Z);
            var yaw = Math.Atan2(b.X-a.X,b.Z-a.Z);
            // The two exact tangent rays are in the standard 109-angle fixture.
            var recipients = new char[8999];
            for (int i=-4499; i<=4499; i++)
            {
                // Keep the fixture's synthetic half-second weapon cadence inside
                // one match, as in the 109-shot room controls.
                if (i != -4499 && (i + 4499) % 109 == 0)
                    room = new StationaryDamageRoom(world, _ => "wayfinder");
                double heading = yaw + Math.Asin((i/10000d)/range);
                var hit = room.FireAt(room[source],heading,false);
                recipients[i+4499] = hit?[1] ?? '.';
            }
            scans.Add(key,new string(recipients));

            // Follow each change of recipient across the grid. Repeat the last
            // miss and first hit with every ordered pairing of avatar heights.
            var probes = new SortedSet<int> { 0, 4499, 8998 };
            for (int i=1; i<recipients.Length; i++)
                if (recipients[i] != recipients[i-1]) probes.UnionWith([i-1, i]);
            controls[key] = probes.Select(i => i-4499).ToArray();
            foreach (string shooterModel in models)
            foreach (string targetModel in models)
            foreach (bool low in new[] {false,true})
            foreach (bool crouch in new[] {false,true})
            {
                var mixed = new StationaryDamageRoom(world, seat =>
                    seat==source ? shooterModel : seat==target ? targetModel : "wayfinder");
                var enemy = mixed[target];
                enemy.SetMovementInput(0,0,enemy.Yaw,crouch,false);
                foreach (int i in probes)
                {
                    var heading=yaw+Math.Asin(((i-4499)/10000d)/range);
                    var hit=mixed.FireAt(mixed[source],heading,low);
                    if ((hit?[1] ?? '.')!=recipients[i])
                        throw new InvalidDataException($"Boundary changed at {key} {i-4499}: {shooterModel}/{targetModel} {low}/{crouch}");
                }
            }

            foreach (var movers in new[] { "cyan", "amber", "both" })
            {
                var results = new char[16];
                for (int tick=0; tick<results.Length; tick++)
                {
                    // Independent snapshots. Leave all fourteen other starts occupied.
                    var actors = new StationaryDamageRoom(world, _ => "wayfinder");
                    for (int n=0; n<tick; n++)
                    {
                        if (movers != "amber") Walk(actors[cyan]);
                        if (movers != "cyan") Walk(actors[amber]);
                    }
                    var from = actors[source];
                    var to = actors[target];
                    double aim = Math.Atan2(to.X-from.X,to.Z-from.Z);
                    results[tick] = actors.FireAt(from,aim,false)?[1] ?? '.';
                    if (source=="c2" && target=="a3" && movers=="cyan" && tick>=9)
                    {
                        var distance = double.Hypot(to.X-from.X,to.Z-from.Z);
                        var contact = world.TracePulse(from.X,from.TorsoY,from.Z,
                            Math.Sin(aim),Math.Cos(aim),(to.TorsoY-from.TorsoY)/distance,distance);
                        approach.Add(new { tick, x=from.X, z=from.Z, yaw=aim, clear=contact==null });
                    }
                }
                steps.Add(key+"/"+movers,new string(results));
            }
        }
        return JsonSerializer.Serialize(new {revision=world.MapRevision, server=RoomDamageReplay.ServerHash(publication),
                                             starts, scans, controls, steps, approach});

        void Walk(Player p)
        {
            p.SetMovementInput(1,0,p.Yaw,false,false);
            p.Move(1d/60,world);
            if (!p.Grounded || !world.CanOccupy(p.X,p.Z)) throw new InvalidDataException("Lost footing");
        }
    }
}
