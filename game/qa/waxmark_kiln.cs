using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

// Positions are produced by normal acceleration and braking in a full room.
// No direct writes to position, velocity or team assignment are used.
internal static partial class OpeningRaces
{
    private static readonly JsonSerializerOptions Tape = new(JsonSerializerDefaults.Web);
    private const int Hold = 12, Stop = 16;

    private static void Slide(WorldDefinition world, Player p, int mm, bool crouch, int tick)
    {
        p.SetMovementInput(0, 0, p.Yaw, crouch, false);
        double h = Hold / (double)Rate;
        double correction = .5 / MovementPhysics.Acceleration - .5 / MovementPhysics.Braking;
        double metres = Math.Abs(mm) * .001 / p.Loadout.MoveScale;
        double speed = 2 * metres / (h + Math.Sqrt(h * h - 4 * correction * metres));
        double input = Math.Sign(mm) * speed / (p.StanceSpeedScale * MovementPhysics.WalkSpeed);
        if (Math.Abs(input) > 1) throw new InvalidDataException("Unreachable strafe");
        p.SetMovementInput(0, p.Team == "cyan" ? input : -input, p.Yaw, crouch, false);
        for (int i = 0; i < tick; ++i)
        {
            if (i == Hold) p.SetMovementInput(0, 0, p.Yaw, crouch, false);
            p.Move(1d / Rate, world);
            if (!p.Grounded || !world.CanOccupy(p.X, p.Z) || p.WallContactSequence != 0)
                throw new InvalidDataException("Invalid lateral path");
        }
        double startZ = p.Team == "cyan" ? -25 : 25;
        if (Math.Abs(p.Z - startZ) > 1e-9 || Math.Abs(p.X - 12) > .200000001 ||
            tick == Stop && (Math.Abs(p.X - 12 - mm * .001) > 1e-9 || p.WalkVelocity != (0d, 0d)))
            throw new InvalidDataException($"Bad endpoint {p.X}, {p.Z}");
    }

    private static object Trial(WorldDefinition world, string model, int a, int c, bool reverse,
        bool low, bool targetLow, int tick, int[] offsets)
    {
        string shooter = reverse ? "c7" : "a6", target = reverse ? "a6" : "c7";
        StationaryDamageRoom room = null!;
        Player x = null!, y = null!;
        double yaw = 0, distance = 0;
        var bands = new List<int[]>();
        int accepted = 0, damage = 0;
        for (int i = 0; i < offsets.Length; ++i)
        {
            if (i % 100 == 0)
            {
                room = new StationaryDamageRoom(world, _ => model);
                Slide(world, room["a6"], a, reverse ? targetLow : low, tick);
                Slide(world, room["c7"], c, reverse ? low : targetLow, tick);
                x = room[shooter];
                y = room[target];
                double dx = y.X - x.X, dz = y.Z - x.Z;
                yaw = Math.Atan2(dx, dz);
                distance = double.Hypot(dx, dz);
            }
            var victim = room.FireAt(x, yaw + Math.Asin(offsets[i] * 1e-6 / distance), low);
            ++accepted;
            if (victim == null) continue;
            if (victim != target) throw new InvalidDataException("Intervening bystander");
            ++damage;
            if (bands.Count == 0 || bands[^1][1] + 1 != i) bands.Add([i,i]);
            else bands[^1][1] = i;
        }
        double[] Pose(Player p) => [p.X, p.WalkVelocity.X];
        return new { model, a, c, reverse, low, targetLow, tick, accepted, damage, bands,
            amber = Pose(room["a6"]), cyan = Pose(room["c7"]) };
    }

    public static void RunSlides(string publication, string folder, string name)
    {
        string web = Path.Combine(publication, "wwwroot");
        var world = new WorldCatalog(web).Get("kiln-arcade");
        // Signed offsets are micrometres normal to each shot.
        int[] coarse = Enumerable.Range(-450, 901).Select(i => i * 1000).ToArray();
        int[] rim = Enumerable.Range(4000, 500).Select(i => i * 100)
            .Concat([449990,449999]).Where(i => i % 1000 != 0).ToArray();
        int[] walk = [-449999,-449990,-449000,-440000,-432000,-420000,-410000,-408000,-407000,
            -400000,-350000,-300000,-250000,-200000,-150000,-100000,-50000,0,50000,100000,150000,
            200000,250000,300000,350000,400000,407000,408000,410000,420000,432000,440000,449000,449990,449999];
        var path = Path.Combine(folder, name + ".jsonl");
        using var stream = new StreamWriter(path);
        void Emit(object o) => stream.WriteLine(JsonSerializer.Serialize(o, Tape));
        Emit(new { world.MapRevision, server = RoomDamageReplay.ServerHash(publication), coarse, rim, walk });
        foreach (bool reverse in new[] {false,true})
        {
            int[] angles = coarse.Concat(rim.Select(v => reverse ? v : -v)).Order().ToArray();
            foreach (string model in new[] {"fitter","wayfinder"})
            foreach (bool low in new[] {false,true})
            foreach (bool targetLow in new[] {false,true})
            {
                for (int a = -200; a <= 200; a += 50)
                    for (int c = -200; c <= 200; c += 50)
                        Emit(Trial(world, model, a, c, reverse, low, targetLow, Stop, angles));
                for (int a = -200; a <= 200; a += 200)
                    for (int c = -200; c <= 200; c += 200)
                        for (int tick = 0; tick <= Stop; ++tick)
                            Emit(Trial(world, model, a, c, reverse, low, targetLow, tick, walk));
                stream.Flush();
            }
        }
    }

    public static void Refine(string publication, string file, bool lip)
    {
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("kiln-arcade");
        using var stream = new StreamWriter(file);
        stream.WriteLine(JsonSerializer.Serialize(new { world.MapRevision }, Tape));
        for (int a = -200; a <= 200; a += 50)
        for (int c = -200; c <= 200; c += 50)
        {
            // A6 must clear both right corners of the original screen and any added return.
            double Corner(double x, double z)
            {
                double dx = x - 12 - a * .001, dz = z - 25;
                return 1e6 * (-50 * dx - (c - a) * .001 * dz) / double.Hypot(dx, dz);
            }
            var edge = Math.Min(Corner(12.122, -18.625), Corner(12.122, -17.875));
            if (lip) edge = Math.Min(edge, Math.Min(Corner(12.349, -17.875), Corner(12.349, -17.795)));
            var offsets = Enumerable.Range((int)Math.Floor(edge) - 5, 12)
                .Concat([-450001,-449999,-449990]).Distinct().Order().ToArray();
            foreach (string model in new[] {"fitter","wayfinder"})
            foreach (bool low in new[] {false,true})
            foreach (bool targetLow in new[] {false,true})
            {
                var outcome = Trial(world, model, a, c, false, low, targetLow, Stop, offsets);
                stream.WriteLine(JsonSerializer.Serialize(new { edge, offsets, outcome }, Tape));
            }
        }
    }

    public static void SingleMover(string publication, string file)
    {
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("kiln-arcade");
        int[] offsets = [-449999,-449990,-449000,-408000,-407745,-407744,-350000,
            -300000,-250000,-200000,-150000,-100000,-50000,0,50000,100000,150000,200000,250000,
            300000,350000,407744,407745,408000,449000,449990,449999];
        using var stream = new StreamWriter(file);
        stream.WriteLine(JsonSerializer.Serialize(new { world.MapRevision, offsets }, Tape));
        foreach (bool reverse in new[] {false,true})
            for (int shift = -200; shift <= 200; ++shift)
                foreach (bool moveCyan in new[] {true,false})
                {
                    int a = moveCyan ? 0 : shift, c = moveCyan ? shift : 0;
                    // Both standing and 'fitter' only. The full stance/roster grid covers each 50 mm.
                    var row = Trial(world, "fitter", a, c, reverse, false, false, Stop, offsets);
                    stream.WriteLine(JsonSerializer.Serialize(new { moveCyan, row }, Tape));
                }
    }
}
