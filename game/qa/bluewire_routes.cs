using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    // Replay the movement tape into independent duels and occupied rooms. Fire
    // along each player's aim before resetting the room for the next sample.
    internal static async Task TieSamples(string publication, string output)
    {
        var server = RoomDamageReplay.ServerHash(publication);
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get(StudyKey);
        var mesh = await BotNavigationMesh.Load(world);
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY == s.EndY && s.StartY > 0);
        var attacks = new List<object>();
        foreach (var (c,a,start,end) in new[] {(7,8,117,127),(8,6,26,40),(6,6,396,435),(6,8,396,435)})
        foreach (var cyanA in new[]{true,false})
        {
            var left = new Racer(world,deck,"cyan",c-1,cyanA);
            var right = new Racer(world,deck,"amber",a-1,!cyanA);
            var tape = new List<(Motion C,Motion A)>();
            for (int tick=1; tick<=end; tick++)
            {
                left.Move(world,mesh,deck,tick);
                right.Move(world,mesh,deck,tick);
                var cyan = left.Body;
                var amber = right.Body;
                tape.Add((Motion.Capture(cyan),Motion.Capture(amber)));
                if (tick<start) continue;
                string label = $"C{c}/A{a} " + (cyanA ? "AB" : "BA");
                attacks.Add(new {
                    label, tick,
                    cyan = Pose(cyan,$"c{c}"), amber = Pose(amber,$"a{a}"),
                    duel = SampleRoom(world,cyan,amber,tape,"duel"),
                    occupied = SampleRoom(world,cyan,amber,tape,"occupied"),
                    cyanToAmber = Direction(world,mesh,cyan,amber),
                    amberToCyan = Direction(world,mesh,amber,cyan)
                });
            }
        }
        File.WriteAllText(output, JsonSerializer.Serialize(new{server,world.MapRevision,attacks},Format));
    }
}
