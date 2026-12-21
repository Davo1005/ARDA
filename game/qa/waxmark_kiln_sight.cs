using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    public static async Task ReadCorner(string publication, string file)
    {
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("kiln-arcade");
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        var mesh = await BotNavigationMesh.Load(world);
        var checks = new List<object>();
        var tracks = new List<object>();

        foreach (bool cyanA in new[] {true,false})
        {
            for (int s = 0; s < 16; ++s)
            {
                string team = s < 8 ? "cyan" : "amber";
                var racer = new Racer(world, deck, team, s % 8, (s < 8) == cyanA);
                using var trace = new MemoryStream();
                using var point = new BinaryWriter(trace);
                for (int tick = 1; tick <= 1700 && racer.Entered == null; ++tick)
                {
                    racer.Move(world, mesh, deck, tick);
                    var body = racer.Body;
                    point.Write(body.X);
                    point.Write(body.Y);
                    point.Write(body.Z);
                    point.Write(body.WalkVelocity.X);
                    point.Write(body.WalkVelocity.Z);
                    point.Write(body.WallContactSequence);
                }
                if (racer.Entered == null) throw new InvalidDataException("No deck entry");
                tracks.Add(new {cyanA,team,seat=s%8+1,tick=racer.Entered,
                    contacts=racer.Body.WallContactSequence,
                    digest=Convert.ToHexStringLower(SHA256.HashData(trace.ToArray()))});
            }
            // Reset all sixteen runners for each observation. A pulse cannot perturb a later run.
            foreach (string model in new[] {"fitter","wayfinder"})
            for (int tick = 0; tick <= 90; ++tick)
            {
                var room = new StationaryDamageRoom(world, _ => model);
                var runners = new List<Racer>();
                for (int s = 0; s < 16; ++s)
                {
                    var body = room[(s < 8 ? "c" : "a") + (s % 8 + 1)];
                    runners.Add(new Racer(world, deck, body, (s < 8) == cyanA));
                }
                for (int step = 1; step <= tick; ++step)
                    foreach (var r in runners) r.Move(world, mesh, deck, step);
                var c = room["c7"];
                var a = room["a4"];
                var ca = Sight(world,mesh,c,a);
                var ac = Sight(world,mesh,a,c);
                var toAmber = room.FireAt(c, Math.Atan2(a.X - c.X, a.Z - c.Z), false);
                var toCyan = room.FireAt(a, Math.Atan2(c.X - a.X, c.Z - a.Z), false);
                checks.Add(new {cyanA,model,tick,c=BotPoint.At(c),a=BotPoint.At(a),ca,ac,toAmber,toCyan});
            }
        }
        File.WriteAllText(file, JsonSerializer.Serialize(new {world.MapRevision,tracks,checks},
            new JsonSerializerOptions(JsonSerializerDefaults.Web)));
    }
}
