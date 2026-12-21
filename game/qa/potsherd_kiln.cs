using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    // Aim with one micrometre of granularity around each limiting corner.
    // The server still decides which actor, if any, takes damage.
    private static int[] Aims(int a, int c, bool reverse, int extension, int depth)
    {
        double sx = 12 + .001 * (reverse ? c : a), sz = reverse ? -25 : 25;
        double dx = .001 * (reverse ? a - c : c - a), dz = -2 * sz;
        double Cross(double x, double z) =>
            1e6 * (dz * (x - sx) - dx * (z - sz)) / double.Hypot(x - sx, z - sz);
        var corners = new List<double> { Cross(12.122, -18.625), Cross(12.122, -17.875) };
        if (extension > 0)
        {
            double z = depth > 0 ? -17.875 : -17.875 + depth * .0005;
            corners.Add(Cross(12.122 + extension * .001, z));
            corners.Add(Cross(12.122 + extension * .001, z + depth * .001));
        }
        double limit = reverse ? corners.Max() : corners.Min();
        double board = Math.Min(Cross(12.4, 21.275), Cross(12.4, 22.325));
        int[] common = [-449999,-449990,-449000,-440000,-432000,-400000,-350000,-300000,-250000,
            -200000,-150000,-100000,-50000,0,50000,100000,150000,200000,250000,300000,350000,
            400000,410000,420000,430000,440000,449000,449990,449999];
        var offsets = common.ToHashSet();
        void Bracket(double edge)
        {
            if (Math.Abs(edge) >= 450000) return;
            int index = (int)Math.Floor(edge);
            for (int i = index - 1; i <= index + 2; ++i)
                if (Math.Abs(i) < 450000) offsets.Add(i);
        }
        Bracket(limit);
        if (reverse) Bracket(board);
        return offsets.Order().ToArray();
    }

    public static void Reply(WorldDefinition world, string file, int extension, int depth)
    {
        using var stream = new StreamWriter(file);
        void Emit(object item) => stream.WriteLine(JsonSerializer.Serialize(item, Tape));
        Emit(new { world.MapRevision, extension, depth });
        foreach (bool reverse in new[] { false, true })
        {
            for (int a = -200; a <= 200; a += 50)
            for (int c = -200; c <= 400; c += 50)
            {
                int[] offsets = Aims(a, c, reverse, extension, depth);
                var trials = new List<object>();
                foreach (string model in new[] { "fitter", "wayfinder" })
                foreach (bool low in new[] { false, true })
                foreach (bool targetLow in new[] { false, true })
                    trials.Add(Trial(world, model, a, c, reverse, low, targetLow, Stop, offsets));
                Emit(new { offsets, trials });
            }
            // Single-seat extension, including the original interval to locate the first reply.
            for (int c = 0; c <= 400; ++c)
            {
                int[] offsets = Aims(0, c, reverse, extension, depth);
                var trial = Trial(world, "fitter", 0, c, reverse, false, false, Stop, offsets);
                Emit(new { offsets, trial });
            }
        }
    }
}
