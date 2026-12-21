using System.Diagnostics;
using System.Globalization;

// Loaded only by the disposable archive test. Never reference this from the server.
internal static class StartupHook
{
    public static void Initialize()
    {
        if (Environment.GetEnvironmentVariable("ARDA_TEST_COUNTERS") is not { Length: > 0 } path)
        {
            return;
        }

        // A dedicated sampler keeps observing when the worker pool is busy.
        var thread = new Thread(() => Measure(path)) { IsBackground = true };
        thread.Start();
    }

    private static void Measure(string path)
    {
        using var stream = new FileStream(path, FileMode.CreateNew, FileAccess.Write, FileShare.Read);
        using var output = new StreamWriter(stream) { AutoFlush = true };
        var timer = Stopwatch.StartNew();
        while (true)
        {
            output.WriteLine(string.Create(CultureInfo.InvariantCulture,
                $"{timer.ElapsedMilliseconds},{GC.GetTotalAllocatedBytes()},{GC.CollectionCount(0)},{GC.CollectionCount(1)},{GC.CollectionCount(2)},{GC.GetTotalPauseDuration().Ticks},{ThreadPool.ThreadCount},{ThreadPool.PendingWorkItemCount},{ThreadPool.CompletedWorkItemCount},{Monitor.LockContentionCount}"));
            Thread.Sleep(250);
        }
    }
}
