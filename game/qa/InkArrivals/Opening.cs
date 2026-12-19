using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    private static object InkOpenings(WorldDefinition world, BotNavigationMesh mesh, WalkSurface deck,
        string prefix, string release)
    {
        var screen = world.Blocks.Single(b => b.X == 7.85 && b.Z == 0);
        var edge = new BotPoint(screen.X - screen.W / 2, screen.Z + screen.D / 2);
        double Clearance(Player c, Player a) => edge.X - c.X - (edge.Z - c.Z) * (a.X - c.X) / (a.Z - c.Z);
        var heldCyan = new Player("Held start", "cyan", slot: 4);
        var heldAmber = new Player("Held start", "amber", slot: 6);
        heldCyan.Respawn(world);
        heldAmber.Respawn(world);
        object Hold(Player c, Player a)
        {
            double cy = c.Yaw, ay = a.Yaw;
            bool ca = Sight(world, mesh, c, a), ac = Sight(world, mesh, a, c);
            c.SetInput(0, 0, cy);
            a.SetInput(0, 0, ay);
            return new
            {
                cyanToAmber = ca,
                amberToCyan = ac,
                clearanceXAtNorthFaceM = Clearance(c, a)
            };
        }
        var focused = new List<object>();
        var pairings = new List<object>();
        foreach (bool cyanA in new[] { true, false })
            for (int c = 1; c <= 8; c++)
                for (int a = 1; a <= 8; a++)
                {
                    var left = new Racer(world, deck, "cyan", c - 1, cyanA);
                    var right = new Racer(world, deck, "amber", a - 1, !cyanA);
                    var cw = new List<int[]>();
                    var aw = new List<int[]>();
                    var frames = new List<object>();
                    var tape = new List<(Motion C, Motion A)>();
                    string cyanMark = cyanA ? "A" : "B", amberMark = cyanA ? "B" : "A";
                    for (int tick = 0; tick <= 90 * Rate; tick++)
                    {
                        if (tick > 0)
                        {
                            left.Move(world, mesh, deck, tick);
                            right.Move(world, mesh, deck, tick);
                        }
                        var cyan = left.Body;
                        var amber = right.Body;
                        if (c == 5 && a == 7 && tick <= 60)
                        {
                            if (tick > 0)
                                tape.Add((Motion.Capture(cyan), Motion.Capture(amber)));
                            frames.Add(new
                            {
                                tick,
                                seconds = tick / (double)Rate,
                                cyan = Pose(cyan, "c5"),
                                amber = Pose(amber, "a7"),
                                duel = SampleRoom(world, cyan, amber, tape, false),
                                occupied = SampleRoom(world, cyan, amber, tape, true),
                                clearanceXAtNorthFaceM = Clearance(cyan, amber),
                                cyanMovesAlone = Hold(cyan, heldAmber),
                                amberMovesAlone = Hold(heldCyan, amber),
                                cyanToAmber = Direction(world, mesh, cyan, amber),
                                amberToCyan = Direction(world, mesh, amber, cyan)
                            });
                        }
                        if (Sight(world, mesh, cyan, amber))
                            IncludeTick(cw, tick);
                        if (Sight(world, mesh, amber, cyan))
                            IncludeTick(aw, tick);
                        if (left.Entered.HasValue && right.Entered.HasValue)
                            break;
                    }
                    if (left.Entered is not int lc || right.Entered is not int ra)
                        throw new InvalidDataException("Paired walk timed out");
                    int? first = cw.Concat(aw).Select(w => (int?)w[0]).Min();
                    pairings.Add(new
                    {
                        cyan = c,
                        amber = a,
                        cyanMark,
                        amberMark,
                        cyanDeckTick = lc,
                        amberDeckTick = ra,
                        throughTick = Math.Max(lc, ra),
                        first,
                        cyanToAmber = cw,
                        amberToCyan = aw
                    });
                    if (frames.Count > 0)
                        focused.Add(new
                        {
                            cyanMark,
                            amberMark,
                            samples = frames,
                            first,
                            cyanWindows = cw,
                            amberWindows = aw
                        });
                }
        File.WriteAllText(prefix + "-ink-contact.json", JsonSerializer.Serialize(new
        {
            release,
            world = world.Key,
            world.MapRevision,
            tickRate = Rate,
            scope = "Two standing racers; moving yaw and centre-aim yaw recorded separately. Windows are inclusive.",
            focusScreen = new
            {
                block = screen,
                westEdgeX = edge.X,
                northFaceZ = edge.Z,
                clearance = "West edge X minus centre-ray X at north face. Positive clears the northwest corner of gallery-west-cheek."
            },
            assignments = focused
        }, Format));
        return pairings;
    }
}
