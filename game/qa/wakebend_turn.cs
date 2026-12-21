using PrismYard.Server;
using System.Reflection;
using System.Text.Json;

await OpeningRaces.Turns(args[0], args[1]);

internal static partial class OpeningRaces
{
    // Replay the solitary runner between each pair of deck marks without
    // supplying an opponent. The occupied-room checker covers target locks.
    internal static async Task Turns(string folder, string output)
    {
        var server = Hash(Path.Combine(folder, "PrismYard.Server.dll"));
        if (server != Hash(typeof(GameRoom).Assembly.Location)) throw new InvalidDataException();
        var world = new WorldCatalog(Path.Combine(folder, "wwwroot")).Get("harbor");
        var mesh = await BotNavigationMesh.Load(world);
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        var method = typeof(GameRoom).GetMethod("TurnOnFoot", BindingFlags.NonPublic | BindingFlags.Static);
        var turn = method?.CreateDelegate<Func<double,double,double,double>>();
        var records = new Dictionary<string,object>();
        foreach (var team in new[]{"cyan","amber"})
        for (int seat=0; seat<8; seat++)
        foreach (var markA in new[]{true,false})
        {
            var r = new Racer(world, deck, team, seat, markA);
            var p = r.Body;
            double last = p.Yaw;
            var samples = new List<double[]>();
            for (var tick = 1; tick <= 2200; tick++)
            {
                var wasMoving = p.IsMoving;
                r.Move(world, mesh, deck, tick);
                var displayed = turn != null && wasMoving && p.IsMoving
                    ? turn(last, p.Yaw, 1d / Rate) : p.Yaw;
                samples.Add([p.X,p.Y,p.Z,p.Yaw,displayed,r.MetresWalked,p.WallContactSequence]);
                last = displayed;
                if (r.Entered.HasValue) break;
            }
            if (!r.Entered.HasValue) throw new InvalidDataException("Unfinished approach");
            records[$"{team[0]}{seat+1}{(markA?"a":"b")}"] = samples;
        }
        var samplesChecked = 0;
        if (turn != null)
        {
            foreach (var dt in new[]{0d, .001, 1d/60, .05, .1})
            for (int i=-18; i<=18; i++)
            for (int j=-18; j<=18; j++)
            {
                double from=i*Math.PI/18,to=j*Math.PI/18;
                double distance = Math.Abs(Math.IEEERemainder(to-from, Math.Tau));
                var next = turn(from,to,dt);
                double remaining = Math.Abs(Math.IEEERemainder(to-next, Math.Tau));
                if (!double.IsFinite(next) || Math.Abs(remaining-Math.Max(0,distance-dt*Math.Tau))>1e-12)
                    throw new InvalidDataException("Angle step");
                samplesChecked++;
            }
        }
        File.WriteAllText(output,JsonSerializer.Serialize(new {server,samplesChecked,records}));
    }
}
