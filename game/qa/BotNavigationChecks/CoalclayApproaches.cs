using System.Reflection;
using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    private const double SlowStep = .02;
    private const double StoppedStep = 1e-6;

    internal static async Task CoalclayApproaches(string folder, string races, string output)
    {
        var web = Path.Combine(folder, "wwwroot");
        var world = new WorldCatalog(web).Get("gyumri");
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        using var input = JsonDocument.Parse(File.ReadAllBytes(races));
        var root = input.RootElement;
        var candidate = root.GetProperty("candidate");
        var sector = candidate.GetProperty("sectors").EnumerateArray().Single();
        var server = Hash(Path.Combine(folder, "PrismYard.Server.dll"));
        if (root.GetProperty("suite").GetString() != "coalclay" || root.GetProperty("protocol").GetString() != Protocol ||
            server != Hash(typeof(Player).Assembly.Location) || server != candidate.GetProperty("serverSha256").GetString() ||
            Hash(Path.Combine(web, "assets", "frontlines.json")) != candidate.GetProperty("geometrySha256").GetString() ||
            world.MapRevision != sector.GetProperty("mapRevision").GetString())
            throw new InvalidDataException("Expected the Coalclay races from this publication.");

        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var steering = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        {
            var side = sector.GetProperty("sides").EnumerateArray().Single(s => s.GetProperty("team").GetString() == team);
            var seats = side.GetProperty("seats").EnumerateArray().ToDictionary(s => s.GetProperty("slot").GetInt32());
            for (var slot = 1; slot <= 8; slot++)
                foreach (var mark in new[] { "A", "B" })
                    trips.Add(TraceApproach(new Racer(world, deck, team, slot - 1, mark == "A"),
                        world, mesh, deck, seats[slot], mark, steering));
        }
        var report = new
        {
            world.MapRevision, serverSha256 = server, raceSha256 = Hash(races), rate = Rate,
            method = "Replay each standing route alone up to first deck entry. Compare ticks and horizontal metres " +
                "with the swapped races. Count changes in the steering heading after the first input, excluding " +
                "opponent sight probes. Slow spans cover steps under 2 cm, including stopped steps under 1 micrometre. " +
                "Wall contacts count changes of the server contact sequence.",
            trips,
            steeringMethod = "For the five named seats at both marks, observe each route after Steer and the stored " +
                "forward/strafe inputs used by Move. The first new path list is the initial plan and later lists are replans. " +
                "Target changes compare successive active cell IDs. Cursor is a zero-based index into the current plan. " +
                "Positions and distances are from before movement, metres is the resulting horizontal step. " +
                "Slow-tick categories partition the under-2-cm steps by the event on that tick. Forward-floor counts " +
                "are independent. The local trace includes all steps starting within 0.65 m of (-12.5,-8.1).",
            steering
        };
        var format = new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true, NewLine = "\n" };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output, JsonSerializer.Serialize(report, format) + "\n");
    }

    private static object TraceApproach(Racer racer, WorldDefinition world, BotNavigationMesh mesh, WalkSurface deck,
        JsonElement expected, string mark, List<object> steering)
    {
        var body = racer.Body;
        var slot = body.Slot + 1;
        var ticks = expected.GetProperty($"mark{mark}DeckTicks").GetInt32();
        var metres = expected.GetProperty($"mark{mark}DeckMetres").GetDouble();
        if (ticks <= 0 || ticks > 90 * Rate) throw new InvalidDataException("Invalid deck entry tick.");
        var turns = 0;
        var rotation = 0d;
        var slow = 0;
        var stopped = 0;
        var contacts = 0;
        var spans = new List<SlowSpan>();
        var trace = (body.Team, slot) is ("cyan", 1 or 3 or 6) or ("amber", 1 or 7) ? new SteeringTrace() : null;
        var first = 0;
        var start = BotPoint.At(body);
        for (var tick = 1; tick <= ticks; tick++)
        {
            var from = BotPoint.At(body);
            var previous = body.Yaw;
            var sequence = body.WallContactSequence;
            var oldPath = racer.Route.Cells;
            racer.Move(world, mesh, deck, tick);
            if (body.WallContactSequence != sequence) contacts++;
            if (tick > 1)
            {
                var angle = Math.Abs(Math.IEEERemainder(body.Yaw - previous, Math.Tau)) * 180 / Math.PI;
                if (angle >= 15) turns++;
                rotation += angle;
            }
            var step = from.Distance(BotPoint.At(body));
            trace?.Observe(racer, mesh, tick, from, step, oldPath);
            if (step < SlowStep)
            {
                if (first == 0)
                {
                    first = tick;
                    start = from;
                }
                slow++;
                if (step < StoppedStep) stopped++;
            }
            if (first != 0 && (step >= SlowStep || tick == ticks))
            {
                var last = step < SlowStep ? tick : tick - 1;
                spans.Add(new(first, last, Math.Round(start.X, 3), Math.Round(start.Z, 3)));
                first = 0;
            }
        }
        if (racer.Entered != ticks || Math.Round(racer.MetresToDeck, 3) != metres)
            throw new InvalidDataException($"Replay differs from {body.Team} {slot} to {mark}.");
        if (trace != null) steering.Add(trace.Report(body.Team, slot, mark, spans));
        return new { body.Team, slot, mark, ticks, metres, turnsAtLeast15Degrees = turns,
            totalDegrees = Math.Round(rotation, 1), slowTicks = slow, stoppedTicks = stopped,
            wallContacts = contacts, slowSpans = spans };
    }

    private sealed record SlowSpan(int First, int Last, double X, double Z);

    private sealed class SteeringTrace
    {
        // The released Player exposes yaw but holds the clamped inputs privately.
        // Read them after Move; the observer never calls SetInput or the planner.
        private static readonly FieldInfo Forward = InputField("forward"), Strafe = InputField("strafe");
        private static FieldInfo InputField(string name) =>
            typeof(Player).GetField(name, BindingFlags.Instance | BindingFlags.NonPublic)
            ?? throw new MissingFieldException(typeof(Player).FullName, name);

        private sealed record Step(int Tick, int Cursor, int? Cell, bool Planned, bool Changed,
            BotPoint Start, double? TargetMetres, double Forward, double Strafe, double Yaw, double Metres);

        private readonly List<Step> steps = [];
        private readonly List<object> plans = [];
        private readonly List<object> targets = [];
        private static double Rounded(double n) => Math.Round(n, 4);
        private static double? Rounded(double? n) => n.HasValue ? Rounded(n.Value) : null;

        internal void Observe(Racer racer, BotNavigationMesh mesh, int tick, BotPoint from, double metres, List<int> oldPath)
        {
            var route = racer.Route;
            var planned = !ReferenceEquals(oldPath, route.Cells);
            if (planned) plans.Add(new { tick, cells = route.Cells.ToArray() });
            int? cell = route.Cursor < route.Cells.Count ? route.Cells[route.Cursor] : null;
            BotPoint? target = cell.HasValue ? mesh.Point(cell.Value) : null;
            var previous = steps.LastOrDefault();
            var changed = previous != null && previous.Cell != cell;
            var body = racer.Body;
            var step = new Step(tick, route.Cursor, cell, planned, changed, from, target?.Distance(from),
                (double)Forward.GetValue(body)!, (double)Strafe.GetValue(body)!, body.Yaw, metres);
            if (previous == null || planned || changed || route.Cursor != previous.Cursor)
            {
                targets.Add(new
                {
                    tick, route.Cursor, cell, x = Rounded(target?.X), z = Rounded(target?.Z),
                    fromX = Rounded(from.X), fromZ = Rounded(from.Z), targetMetres = Rounded(step.TargetMetres),
                    forward = Rounded(step.Forward), strafe = Rounded(step.Strafe),
                    yawDegrees = Rounded(body.Yaw * 180 / Math.PI), metres = Rounded(metres)
                });
            }
            steps.Add(step);
        }

        internal object Report(string team, int slot, string mark, List<SlowSpan> spans)
        {
            var slow = steps.Where(s => s.Metres < SlowStep).ToArray();
            var windows = spans.Select(span =>
            {
                var run = steps.GetRange(span.First - 1, span.Last - span.First + 1);
                var first = run[0];
                var last = run[^1];
                return new
                {
                    span.First, span.Last, firstCell = first.Cell, lastCell = last.Cell,
                    startTargetMetres = Rounded(first.TargetMetres), endTargetMetres = Rounded(last.TargetMetres),
                    firstForward = Rounded(first.Forward), lastForward = Rounded(last.Forward),
                    minForward = Rounded(run.Min(s => s.Forward)), maxForward = Rounded(run.Max(s => s.Forward)),
                    maxAbsStrafe = Rounded(run.Max(s => Math.Abs(s.Strafe))),
                    targetChanges = run.Count(s => s.Changed), replans = run.Count(s => s.Planned && s.Tick > 1)
                };
            }).ToArray();
            var local = steps.Where(s => s.Start.Distance(new(-12.5, -8.1)) <= .65).Select(s => new
            {
                s.Tick, x = Rounded(s.Start.X), z = Rounded(s.Start.Z), s.Cursor, s.Cell,
                targetMetres = Rounded(s.TargetMetres),
                forward = Rounded(s.Forward), strafe = Rounded(s.Strafe), yawDegrees = Rounded(s.Yaw * 180 / Math.PI),
                metres = Rounded(s.Metres), slow = s.Metres < SlowStep
            }).ToArray();
            return new
            {
                team, slot, mark, replans = steps.Count(s => s.Planned && s.Tick > 1),
                targetChanges = steps.Count(s => s.Changed), slowTicks = slow.Length,
                slowTickEvents = new
                {
                    initialPlan = slow.Count(s => s.Tick == 1 && s.Planned),
                    replan = slow.Count(s => s.Tick > 1 && s.Planned),
                    changedTarget = slow.Count(s => !s.Planned && s.Changed),
                    unchangedTarget = slow.Count(s => !s.Planned && !s.Changed)
                },
                slowAtForwardFloor = slow.Count(s => Math.Abs(s.Forward - .15) < 1e-9),
                slowBelowFullForward = slow.Count(s => s.Forward < 1 - 1e-9),
                maxAbsStrafe = Rounded(steps.Max(s => Math.Abs(s.Strafe))),
                plans, targets, slowSpans = windows, bendSteps = local
            };
        }
    }
}
