using PrismYard.Server;
using System.Diagnostics;

// A two-factor replay. Modes one and three see the command available when
// A1 steers. Modes two and four see both decisions from this same update.
internal static class TurnCheck
{
    private static int mode;
    private static (double Forward, double Strafe, double Yaw) usual;
    private static Result? result;
    private static bool warm;
    private static long? mask;
    private static readonly List<long[]> costs = [];
    internal static bool Active => mode!=0;

    internal readonly record struct Result(double Minimum, double AtMs, double Heading, bool Withhold);

    internal static void Start(int trial)
    {
        mode=trial;
        result=null;
        costs.Clear();
    }

    internal static object Report()
    {
        var report = new { result, timing=Horizon.Measure ?
            new { affinity=mask, frequency=Stopwatch.Frequency, data=costs.ToArray() } : null };
        mode=0;
        return report;
    }

    private static Result Predict(Player actor, Player other, double threshold)
    {
        double min=BotPoint.At(actor).Distance(BotPoint.At(other));
        int at=0;
        for (int i=1; i<=400; ++i)
        {
            double seconds=.1*i/400;
            var p=Separation.Project(actor,Gap.World,seconds);
            var q=Separation.Project(other,Gap.World,seconds);
            double distance=p.Distance(q);
            if (distance<min) { min=distance; at=i; }
        }
        bool withhold = min < 2*Arena.PlayerRadius || (at==400 && min<threshold);
        return new Result(min,at*.25,other.Yaw,withhold);
    }

    private static void Evaluate(Player actor)
    {
        if (result.HasValue) throw new InvalidDataException("Repeated forecast");
        double limit=mode>2 ? 1.20 : 1.10;
        var other=Gap.Other;
        if (Horizon.Measure)
        {
            if (!warm)
            {
                if (OperatingSystem.IsWindows() || OperatingSystem.IsLinux())
                {
                    using var proc=Process.GetCurrentProcess();
                    long available=(long)proc.ProcessorAffinity;
                    mask=available & -available;
                    proc.ProcessorAffinity=(nint)mask.Value;
                }
                for (int i=0; i<120; i++) Predict(actor,other,limit);
                warm=true;
            }
            for (int i=0; i<4; i++)
            {
                long bytes=GC.GetAllocatedBytesForCurrentThread();
                long before=Stopwatch.GetTimestamp();
                var current=Predict(actor,other,limit);
                long elapsed=Stopwatch.GetTimestamp()-before;
                long allocation=GC.GetAllocatedBytesForCurrentThread()-bytes;
                if (result is {} previous && current!=previous)
                    throw new InvalidDataException("Inconsistent timing result");
                costs.Add([elapsed,allocation]);
                result=current;
            }
        }
        else result=Predict(actor,other,limit);
    }

    internal static void Stage(Player actor, double speed, double heading, double yaw)
    {
        usual=(speed*Math.Cos(heading-yaw),speed*Math.Sin(heading-yaw),yaw);
        if (mode==1 || mode==3) Evaluate(actor);
    }

    internal static void Finish(Player actor)
    {
        if (mode==2 || mode==4) Evaluate(actor);
        if (result is not {} choice) throw new InvalidDataException("Missing forecast");
        if (choice.Withhold)
        {
            actor.SetInput(usual.Forward,usual.Strafe,usual.Yaw);
            Forecast.Responded=false;
        }
    }
}
