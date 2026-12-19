using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    private static async Task WriteInterception(string publication, string output)
    {
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get(StudyKey);
        var mesh = await BotNavigationMesh.Load(world);
        var deck = world.Frontline!.WalkSurfaces.Single(v => v.StartY == v.EndY && v.StartY > 0);
        var cabinet = world.Frontline.Cover.Single(b => b.X == FocusScreenX && b.Z == FocusScreenZ);
        var parked = new StationaryDamageRoom(world, _ => "fitter")["c1"];
        var cases = new List<object>();
        foreach (bool cToA in new[] { true, false })
        {
            var c = new Racer(world, deck, "cyan", 1, cToA);
            var a = new Racer(world, deck, "amber", 2, !cToA);
            var tape = new List<(Motion C, Motion A)>();
            var frames = new List<object>();
            for (int tick = 0; tick <= 60; tick++)
            {
                if (tick > 0)
                {
                    c.Move(world, mesh, deck, tick);
                    a.Move(world, mesh, deck, tick);
                    tape.Add((Motion.Capture(c.Body), Motion.Capture(a.Body)));
                }
                var room = new StationaryDamageRoom(world, _ => "fitter");
                foreach (var moves in tape)
                {
                    moves.C.Advance(room["c2"], world);
                    moves.A.Advance(room["a3"], world);
                }
                var shooter = room["a3"];
                var bystander = room["c1"];
                if (shooter.X != a.Body.X || shooter.Z != a.Body.Z ||
                    room["c2"].X != c.Body.X || room["c2"].Z != c.Body.Z)
                    throw new InvalidDataException("Independent direct-aim room did not replay the same feet.");
                string? directRecipient = room.FireAt(shooter, Math.Atan2(bystander.X - shooter.X, bystander.Z - shooter.Z), false);
                frames.Add(new {
                    tick, cyan = Pose(c.Body, "c2"), amber = Pose(a.Body, "a3"),
                    onAmberAim = BodyChord(world, a.Body, c.Body, parked),
                    onCyanAim = BodyChord(world, c.Body, a.Body, parked),
                    directToParkedC1 = Direction(world, mesh, a.Body, parked),
                    directRecipient
                });
            }
            cases.Add(new { cyanMark = cToA ? "A" : "B", samples = frames });
        }
        File.WriteAllText(output, JsonSerializer.Serialize(new {
            world = world.Key, world.MapRevision, cabinet, parked = Pose(parked, "c1"), cases
        }, Format) + "\n");
    }
}
