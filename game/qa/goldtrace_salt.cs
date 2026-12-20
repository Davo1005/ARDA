using PrismYard.Server;
using System.Diagnostics;

// Private comparison only. Reuse the already available input for both
// players. No later command or elapsed time from the replay reaches Predict.
internal static class Horizon
{
    internal static int Mode;
    internal static Result? Observation;
    internal static object? Timing;
    internal static readonly bool Measure = Environment.GetEnvironmentVariable("GOLDTRACE_TIME")=="1";
    private static long? core;
    private static bool warm;
    private static readonly int[][] Orders = [[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]];

    internal readonly record struct Result(double FirstMinimum,double FirstAtMs,bool Terminal,
        double Minimum,double AtMs,int ExtraSamples,bool Withhold);

    private static Result Predict(Player actor, int mode)
    {
        var ally = Gap.Other;
        var world = Gap.World;
        double minimum = BotPoint.At(actor).Distance(BotPoint.At(ally));
        int lowest = 0;
        void Check(int i)
        {
            double t = .1*i/400;
            var a = Separation.Project(actor,world,t);
            var b = Separation.Project(ally,world,t);
            double gap = a.Distance(b);
            if (gap < minimum) { minimum = gap; lowest = i; }
        }
        for (int i = 1; i<=400; ++i) Check(i);
        double firstMinimum = minimum;
        int firstIndex = lowest;
        bool terminal = firstIndex==400 && minimum < 1.10;
        int extra = mode==1 && terminal ? 200 : 0;
        for (int i = 401; i<=400+extra; ++i) Check(i);
        bool veto = mode==2 && terminal;
        return new Result(firstMinimum,firstIndex*.25,terminal,minimum,lowest*.25,extra,
                          veto || minimum < 2*Arena.PlayerRadius);
    }

    internal static bool Decide(Player actor)
    {
        if (Observation.HasValue) throw new InvalidDataException("Repeated decision");
        if (Measure)
        {
            if (!warm)
            {
                if (OperatingSystem.IsWindows() || OperatingSystem.IsLinux())
                {
                    using var proc = Process.GetCurrentProcess();
                    long mask = (long)proc.ProcessorAffinity;
                    core = mask & -mask;
                    proc.ProcessorAffinity = (nint)core.Value;
                }
                for (int i=0; i<120; ++i) Predict(actor,i%3);
                warm = true;
            }
            var costs = new List<long[]>();
            var expected = new[]{Predict(actor,0),Predict(actor,1),Predict(actor,2)};
            foreach (var permutation in Orders)
            foreach (int mode in permutation)
            {
                long bytes = GC.GetAllocatedBytesForCurrentThread();
                long before = Stopwatch.GetTimestamp();
                var result = Predict(actor,mode);
                long ticks = Stopwatch.GetTimestamp()-before;
                long allocated = GC.GetAllocatedBytesForCurrentThread()-bytes;
                if (expected[mode]!=result) throw new InvalidDataException("Prediction changed");
                costs.Add([mode,ticks,allocated]);
            }
            Timing = new { costs, Stopwatch.Frequency, core, expected };
        }
        var prediction = Predict(actor,Mode);
        Observation = prediction;
        return prediction.Withhold;
    }
}
