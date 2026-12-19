using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    private static object Pose(Player p, string id) => new
    {
        id,
        p.Team,
        seat = p.Slot + 1,
        p.Model,
        p.X,
        p.Y,
        p.Z,
        yaw = p.Yaw,
        p.TorsoY,
        p.Crouching,
        p.Grounded,
        p.Sprinting,
        p.IsMoving,
        p.SpawnSequence,
        activeSlot = p.Loadout.ActiveSlot,
        p.ActiveSkinId
    };

    private static object Direction(WorldDefinition world, BotNavigationMesh mesh, Player shooter, Player target)
    {
        double dx = target.X - shooter.X, dz = target.Z - shooter.Z, range = double.Hypot(dx, dz);
        double heading = Math.Atan2(dx, dz);
        double priorYaw = shooter.Yaw;
        shooter.SetInput(0, 0, heading);
        var (ux, uz) = Math.SinCos(heading);
        if (!Arena.TryTargetDistance(shooter, target, ux, uz, out var entry, out var along))
            throw new InvalidDataException("Centred ray missed target cylinder");
        double slope = (target.TorsoY - shooter.TorsoY) / along;
        var centreHit = world.TracePulse(shooter.X, shooter.TorsoY, shooter.Z, dx / range, dz / range,
                                       (target.TorsoY - shooter.TorsoY) / range, range);
        var pulseHit = world.TracePulse(shooter.X, shooter.TorsoY, shooter.Z, ux, uz, slope, entry);
        bool visible = mesh.Visible(BotPoint.At(shooter), BotPoint.At(target), shooter.TorsoY, target.TorsoY);
        bool reaches = world.PulseReaches(shooter, target);
        if (visible != (!centreHit.HasValue) || reaches != (!pulseHit.HasValue))
            throw new InvalidDataException("Public and detailed ray disagree");
        object? Hit(PulseContact? contact, double vx, double vz)
        {
            if (contact is not { } h)
                return null;
            double x = shooter.X + h.Distance * vx, z = shooter.Z + h.Distance * vz;
            // Include every matching face; two solids can share an edge.
            var faces = world.Blocks.Select((b, i) => (b, i)).Where(v =>
                Math.Abs(x - v.b.X) <= v.b.W / 2 + 1e-7 && Math.Abs(z - v.b.Z) <= v.b.D / 2 + 1e-7 &&
                (Math.Abs(Math.Abs(x - v.b.X) - v.b.W / 2) < 1e-7 || Math.Abs(Math.Abs(z - v.b.Z) - v.b.D / 2) < 1e-7))
                .Select(v => new { index = v.i, block = v.b }).ToArray();
            return new
            {
                h.Distance,
                x,
                h.Y,
                z,
                faces
            };
        }
        var result = new
        {
            aimYaw = heading,
            torsoRangeM = range,
            slope,
            cylinderEntryM = entry,
            torsoSight = visible,
            pulseReaches = reaches,
            centreHit = Hit(centreHit, dx / range, dz / range),
            pulseHit = Hit(pulseHit, ux, uz)
        };
        shooter.SetInput(0, 0, priorYaw);
        return result;
    }

    private static object ContactStudy(WorldDefinition world, BotNavigationMesh mesh, WalkSurface deck, string prefix, string label)
    {
        var focus = new List<object>();
        var results = new List<object>();
        var screen = world.Frontline!.Cover.Single(b => b.X == 23.1 && b.Z == -8.3);
        double faceX = screen.X - screen.W / 2, edgeZ = screen.Z + screen.D / 2;
        var fixedCyan = new Player("Signed start", "cyan", slot: 1);
        var fixedAmber = new Player("Signed start", "amber", slot: 5);
        fixedCyan.Respawn(world);
        fixedAmber.Respawn(world);
        object Control(Player c, Player a)
        {
            double cy = c.Yaw, ay = a.Yaw;
            bool ca = Sight(world, mesh, c, a), ac = Sight(world, mesh, a, c);
            c.SetInput(0, 0, cy);
            a.SetInput(0, 0, ay);
            double clearance = c.Z + (faceX - c.X) * (a.Z - c.Z) / (a.X - c.X) - edgeZ;
            return new
            {
                cyanToAmber = ca,
                amberToCyan = ac,
                clearanceZAtWestFaceM = clearance
            };
        }
        foreach (bool cyanA in new[] { true, false })
            for (int c = 1; c <= 8; c++)
                for (int a = 1; a <= 8; a++)
                {
                    var cyan = new Racer(world, deck, "cyan", c - 1, cyanA);
                    var amber = new Racer(world, deck, "amber", a - 1, !cyanA);
                    var cyanWindows = new List<int[]>();
                    var amberWindows = new List<int[]>();
                    var samples = new List<object>();
                    string cyanMark = cyanA ? "A" : "B", amberMark = cyanA ? "B" : "A";
                    for (int tick = 0; tick <= Rate * 90; tick++)
                    {
                        if (tick > 0)
                        {
                            cyan.Move(world, mesh, deck, tick);
                            amber.Move(world, mesh, deck, tick);
                        }
                        if (c == 2 && a == 6 && tick <= 60)
                        {
                            var cyanPose = Pose(cyan.Body, "c2");
                            var amberPose = Pose(amber.Body, "a6");
                            double rayZ = cyan.Body.Z + (faceX - cyan.Body.X) * (amber.Body.Z - cyan.Body.Z) / (amber.Body.X - cyan.Body.X);
                            samples.Add(new
                            {
                                tick,
                                seconds = tick / (double)Rate,
                                cyan = cyanPose,
                                amber = amberPose,
                                clearanceZAtWestFaceM = rayZ - edgeZ,
                                cyanMovesAlone = Control(cyan.Body, fixedAmber),
                                amberMovesAlone = Control(fixedCyan, amber.Body),
                                cyanToAmber = Direction(world, mesh, cyan.Body, amber.Body),
                                amberToCyan = Direction(world, mesh, amber.Body, cyan.Body)
                            });
                        }
                        bool emitsC = Sight(world, mesh, cyan.Body, amber.Body), emitsA = Sight(world, mesh, amber.Body, cyan.Body);
                        if (emitsC)
                            IncludeTick(cyanWindows, tick);
                        if (emitsA)
                            IncludeTick(amberWindows, tick);
                        if (cyan.Entered.HasValue && amber.Entered.HasValue)
                            break;
                    }
                    if (cyan.Entered is not int cDeck || amber.Entered is not int aDeck)
                        throw new InvalidDataException("Incomplete independent exposure trial");
                    int? first = cyanWindows.Concat(amberWindows).Select(v => (int?)v[0]).Min();
                    results.Add(new
                    {
                        cyan = c,
                        amber = a,
                        cyanMark,
                        amberMark,
                        cyanDeckTick = cDeck,
                        amberDeckTick = aDeck,
                        throughTick = Math.Max(cDeck, aDeck),
                        first,
                        cyanToAmber = cyanWindows,
                        amberToCyan = amberWindows
                    });
                    if (samples.Count > 0)
                        focus.Add(new
                        {
                            cyanMark,
                            amberMark,
                            samples,
                            first,
                            cyanWindows,
                            amberWindows
                        });
                }
        File.WriteAllText(prefix + "-tideglass-contact.json", JsonSerializer.Serialize(new
        {
            release = label,
            world = world.Key,
            world.MapRevision,
            tickRate = Rate,
            scope = "Two standing opening racers, no bystanders. Native walking yaw and centre-aim yaw are separate. Window endpoints are inclusive.",
            focusScreen = new
            {
                block = screen,
                westFaceX = faceX,
                northEdgeZ = edgeZ,
                clearance = "Ray Z at west face minus north edge Z, measured along Z; positive clears this corner."
            },
            assignments = focus
        }, Format));
        return results;
    }

    private static void IncludeTick(List<int[]> windows, int tick)
    {
        if (windows.Count > 0 && windows[^1][1] == tick - 1)
            windows[^1][1] = tick;
        else
            windows.Add([tick, tick]);
    }
}
