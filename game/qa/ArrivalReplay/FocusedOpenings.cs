using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    private static object BodyChord(WorldDefinition world, Player source, Player aim, Player body)
    {
        double yaw = Math.Atan2(aim.X - source.X, aim.Z - source.Z);
        var (dx, dz) = Math.SinCos(yaw);
        double ox = body.X - source.X, oz = body.Z - source.Z;
        double offset = ox * dz - oz * dx;
        bool onRay = Arena.TryTargetDistance(source, body, dx, dz, out var entry, out var centre);
        double slope = centre > 1e-8 ? (body.TorsoY - source.TorsoY) / centre : 0;
        var obstruction = onRay ? world.TracePulse(source.X, source.TorsoY, source.Z, dx, dz, slope, entry) : null;
        return new
        {
            body = $"{body.Team[0]}{body.Slot + 1}",
            sameTeam = source.Team == body.Team,
            radius = Arena.PlayerRadius,
            signedOffsetM = offset,
            radiusMinusAbsOffsetM = Arena.PlayerRadius - Math.Abs(offset),
            centreAlongM = centre,
            intersects = onRay,
            entryM = onRay ? (double?)entry : null,
            blockerM = obstruction?.Distance,
            reachableEnemy = source.Team != body.Team && onRay && obstruction is null
        };
    }

    private static string SeatId(Player p) => $"{p.Team[0]}{p.Slot+1}";

    private static object[] Bodies(WorldDefinition world, Player shooter, Player aimed, Dictionary<string, Player> roster)
    {
        var bodies = new List<object> { BodyChord(world, shooter, aimed, aimed) };
        double yaw = Math.Atan2(aimed.X - shooter.X, aimed.Z - shooter.Z);
        var (dx, dz) = Math.SinCos(yaw);
        foreach (var (id, parked) in roster)
            if (id != SeatId(shooter) && id != SeatId(aimed) && Arena.TryTargetDistance(shooter, parked, dx, dz, out _, out _))
                bodies.Add(BodyChord(world, shooter, aimed, parked));
        return bodies.ToArray();
    }

    private static object RecordOpenings(WorldDefinition world, BotNavigationMesh mesh, WalkSurface deck,
        string prefix, string release)
    {
        var screen = world.Frontline!.Cover.Single(b => b.X == FocusScreenX && b.Z == FocusScreenZ);
        var eastX = screen.X + screen.W / 2;
        var southZ = screen.Z - screen.D / 2;
        var northZ = screen.Z + screen.D / 2;
        double Clearance(Player c, Player a)
        {
            double dxPerZ = (a.X - c.X) / (a.Z - c.Z);
            return Math.Min(c.X + (southZ - c.Z) * dxPerZ, c.X + (northZ - c.Z) * dxPerZ) - eastX;
        }
        var roster = new[] { "cyan", "amber" }.SelectMany(team => Enumerable.Range(0, 8).Select(slot => Spawn(world, team, slot))).ToDictionary(p => $"{p.Team[0]}{p.Slot + 1}");
        var startingRoom = new StationaryDamageRoom(world, _ => "fitter");
        var actualRoomStarts = roster.Keys.ToDictionary(id => id, id => Pose(startingRoom[id], id));
        var heldAmber = new Player("Held start", "amber", slot: FocusAmber-1);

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
                clearanceEastM = Clearance(c, a)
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
                        if (FocusCyan(c) && a == FocusAmber && tick <= 60)
                        {
                            if (tick > 0)
                                tape.Add((Motion.Capture(cyan), Motion.Capture(amber)));
                            var occupiedMovers = new Dictionary<string, object>();
                            var bystanders = roster.Keys.Where(id => id != SeatId(cyan) && id != SeatId(amber));
                            frames.Add(new
                            {
                                tick,
                                seconds = tick / (double)Rate,
                                cyan = Pose(cyan, $"c{c}"),
                                amber = Pose(amber, SeatId(amber)),
                                duel = SampleRoom(world, cyan, amber, tape, "duel"),
                                occupied = SampleRoom(world, cyan, amber, tape, "occupied", walkingPoses: occupiedMovers),
                                occupiedMovers,
                                omittedSeats = bystanders.ToDictionary(id => id,
                                    id => SampleRoom(world, cyan, amber, tape, "occupied", id)),
                                cyanAimBodies = Bodies(world, cyan, amber, roster),
                                amberAimBodies = Bodies(world, amber, cyan, roster),
                                clearanceEastM = Clearance(cyan, amber),
                                cyanMovesAlone = Hold(cyan, heldAmber),
                                amberMovesAlone = Hold(roster[$"c{c}"], amber),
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
                            pair = $"c{c}-a{a}",
                            cyanSeat = c,
                            amberSeat = a,
                            samples = frames,
                            first,
                            cyanWindows = cw,
                            amberWindows = aw
                        });
                }
        File.WriteAllText(prefix + $"-{StudyFile}-contact.json", JsonSerializer.Serialize(new
        {
            release,
            world = world.Key,
            world.MapRevision,
            tickRate = Rate,
            scope = "Two standing racers; moving yaw and centre-aim yaw recorded separately. Windows are inclusive.",
            focusScreen = new
            {
                block = screen,
                eastEdgeX = eastX, southFaceZ = southZ, northFaceZ = northZ,
                clearance = "Minimum centre-ray X at the two Z faces minus the east edge X. Positive clears the whole solid."
            },
            rosterAtSpawn = actualRoomStarts,
            individualRacerSpawns = roster.ToDictionary(x => x.Key, x => Pose(x.Value, x.Key)),
            assignments = focused
        }, Format));
        return pairings;
    }
}
