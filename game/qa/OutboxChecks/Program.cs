using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using System.Threading.Channels;
using PrismYard.Server;

if (args.Length != 2) throw new ArgumentException("Expected publication directory and JSON output path.");
var assembly = Digest(typeof(PlayerOutbox).Assembly.Location);
Check(assembly == Digest(Path.Combine(args[0], "PrismYard.Server.dll")), "Loaded DLL differs from the selected package");
Check(Player.OutboxCapacity == 32, "Review queue boundaries for the current capacity");
var world = new WorldCatalog(Path.Combine(args[0], "wwwroot")).Worlds.First();
var room = RoomProbe(world);
var boundaries = await Boundaries();
var stalled = await StalledReader();
var memory = Reclaim();
var samples = Bench();
var report = new {
    assembly, runtime = Environment.Version.ToString(), architecture = System.Runtime.InteropServices.RuntimeInformation.ProcessArchitecture.ToString(),
    capacity = Player.OutboxCapacity, room, boundaries, stalled, memory, samples
};
File.WriteAllText(args[1], JsonSerializer.Serialize(report, new JsonSerializerOptions { WriteIndented = true }) + "\n");
Console.WriteLine("Outbox order, completion, reclaim and synthetic per-seat accounting passed.");

static string Digest(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
static void Check(bool pass, string message)
{
    if (!pass) throw new InvalidDataException(message);
}

static JsonElement Read(ChannelReader<byte[]> queue)
{
    if (!queue.TryRead(out var bytes)) throw new InvalidDataException("Missing room packet");
    return JsonSerializer.Deserialize<JsonElement>(bytes);
}

static object RoomProbe(WorldDefinition world)
{
    var game = new GameRoom("QUEUE", world, 1, mode: "casual");
    var clock = Time.Clock(game);
    clock.Reset();
    var slow = game.TryJoin("First", accountId: "fixture-slow")!;
    var proof = Read(slow.Outbox).GetProperty("returnProof").GetString()!;
    var fast = game.TryJoin("Second", accountId: "fixture-fast")!;
    while (slow.Outbox.TryRead(out _)) { }
    while (fast.Outbox.TryRead(out _)) { }

    // Hold the clock still inside each server tick, including a pulse on that tick.
    var ordered = new List<(int Ms, int Pulse)>();
    void ReadExpected(int ms, int pulse)
    {
        var state = Read(fast.Outbox);
        var shooter = state.GetProperty("players").EnumerateArray().Single(p => p.GetProperty("id").GetString() == fast.Id);
        Check(state.GetProperty("inputTimeMs").GetInt32() == ms &&
              shooter.GetProperty("pulseSequence").GetInt32() == pulse, "Fast reader lost a room state");
        ordered.Add((ms,pulse));
    }
    int count = 0;
    for (int ms = 50; ms <= 500; ms += 50)
    {
        Time.Elapsed(clock) = ms * Stopwatch.Frequency / 1000;
        game.Tick();
        ReadExpected(ms,count);
        if (ms is 150 or 400)
        {
            game.Apply(fast,new ClientCommand("pulse",null,null,null) { SeenTimeMs = ms });
            ReadExpected(ms,++count);
        }
    }
    Check(fast.Outbox.Count == 0 && ordered.Count == 12, "Unexpected fast-reader messages");
    var expected = new[] { (150,0), (150,1), (400,1), (400,2), (500,2) };
    foreach (var (ms,pulse) in expected)
    {
        var state = Read(slow.Outbox);
        var shooter = state.GetProperty("players").EnumerateArray().Single(p => p.GetProperty("id").GetString() == fast.Id);
        Check(state.GetProperty("inputTimeMs").GetInt32() == ms &&
              shooter.GetProperty("pulseSequence").GetInt32() == pulse, "Coalescing crossed an ordered pulse");
    }
    Check(slow.Outbox.Count == 0 && !slow.OutboxWasFull, "Unexpected slow-reader messages");

    var old = slow.Outbox;
    var payloads = Enumerable.Range(0,33).Select(BitConverter.GetBytes).ToArray();
    foreach (var packet in payloads) slow.Enqueue(packet);
    Check(slow.OutboxWasFull && old.Count==32 && game.HoldUnexpected(slow), "Hold overflowed seat");
    var resumed = game.TryReturnSeat(slow.AccountId,proof,null,null);
    Check(ReferenceEquals(slow,resumed) && !ReferenceEquals(old,slow.Outbox) && !slow.OutboxWasFull, "Stale return queue");
    Check(Read(slow.Outbox).GetProperty("returned").GetBoolean() &&
          Read(slow.Outbox).GetProperty("type").GetString()=="state" && slow.Outbox.Count==0, "Welcome must precede state");
    for (int i=0;i<32;i++) Check(old.TryRead(out var frame) && ReferenceEquals(frame,payloads[i]), "Old reader lost its prefix");
    Check(old.Completion.IsCompletedSuccessfully && !slow.Outbox.Completion.IsCompleted, "Reclaim closed the new queue");
    return new { fastPackets = ordered.Count, slowPackets = expected.Select(p=>new { ms=p.Item1, sequence=p.Item2 }),
        overflowPrefixRetained=32, returnedWithFreshQueue=true, welcomeBeforeState=true };
}

static async Task<object> Boundaries()
{
    int capacity=Player.OutboxCapacity;
    var packets=Enumerable.Range(0,capacity+3).Select(BitConverter.GetBytes).ToArray();
    var queue=new PlayerOutbox(capacity);
    using var canceled = new CancellationTokenSource();
    var waiting=queue.WaitToReadAsync(canceled.Token);
    canceled.Cancel();
    try { await waiting; throw new InvalidDataException("Lost cancellation"); }
    catch (OperationCanceledException) when (canceled.IsCancellationRequested) { }
    var wake=queue.WaitToReadAsync();
    queue.Enqueue(packets[0],true);
    Check(await wake && queue.TryPeek(out var first) && ReferenceEquals(first,packets[0]), "First peek");
    queue.Enqueue(packets[1],true);
    Check(queue.Count==1 && queue.TryRead(out var last) && ReferenceEquals(last,packets[1]), "Peek sealed a pending tick");
    var idle=queue.WaitToReadAsync();
    queue.Complete();
    queue.Complete();
    Check(!await idle && !queue.WasFull && queue.Completion.IsCompletedSuccessfully, "Empty close");

    var full = new PlayerOutbox(capacity);
    for (int i=0;i<capacity;i++) full.Enqueue(packets[i],i==capacity-1);
    full.Enqueue(packets[capacity],true);
    Check(!full.WasFull && full.Count==capacity, "Replacing a full tail consumed a slot");
    full.Enqueue(packets[capacity+1],false);
    full.Enqueue(packets[capacity+2],true);
    Check(full.WasFull && !full.Completion.IsCompleted, "Overflow should seal, then drain");
    int n=0;
    await foreach (var p in full.ReadAllAsync())
    {
        Check(ReferenceEquals(p,packets[n==capacity-1 ? capacity : n]),"Ordered prefix changed");
        n++;
    }
    Check(n==capacity && full.Completion.IsCompletedSuccessfully && !await full.WaitToReadAsync(), "Overflow completion");
    var closed=new PlayerOutbox(capacity);
    closed.Enqueue(packets[0],true);
    closed.Complete();
    closed.Enqueue(packets[1],true);
    closed.Enqueue(packets[2],false);
    Check(!closed.WasFull && closed.TryRead(out var only) && ReferenceEquals(only,packets[0]) &&
          !closed.TryRead(out _) && closed.Completion.IsCompletedSuccessfully, "Write after graceful close");
    var saturated=new PlayerOutbox(capacity);
    for(int i=0;i<capacity;i++) saturated.Enqueue(packets[i],false);
    saturated.Enqueue(packets[capacity],true);
    Check(saturated.WasFull && saturated.Count==capacity, "Tick displaced ordered message");
    return new { canceledWaitRecovered=true, peekNonDestructive=true, emptyCloseWokeReader=true,
        fullTailReplaced=true, overflowDrained=n, writesAfterCloseIgnored=true, tickAgainstFullOrderedCloses=true };
}

[MethodImpl(MethodImplOptions.NoInlining)]
static WeakReference[] FillAndDrain(PlayerOutbox queue)
{
    var tracked = new WeakReference[3];
    for (int i=0;i<tracked.Length;i++)
    {
        var bytes=new byte[16384];
        tracked[i]=new WeakReference(bytes);
        queue.Enqueue(bytes,i!=2);
    }
    Check(queue.Count==2, "Expected latest tick then ordered packet");
    while(queue.TryRead(out _)) { }
    return tracked;
}

static object Reclaim()
{
    var queue=new PlayerOutbox(Player.OutboxCapacity);
    var tracked=FillAndDrain(queue);
    GC.Collect(GC.MaxGeneration,GCCollectionMode.Forced,true,true);
    Check(tracked.All(r=>!r.IsAlive), "Drained queue retained a payload");
    GC.KeepAlive(queue);
    return new { overwrittenAndDrainedPayloadsReleased=tracked.Length, queueStillOpen=true };
}

// Use the actual async iterator. Pause between pulls, as when a send has not
// finished, then continue pulling the sealed prefix after the queue closes.
static async Task<object> StalledReader()
{
    var players = Enumerable.Range(0,32).Select(i=>new Player("Seat",i%2==0?"cyan":"amber",slot:i/2%8)).ToArray();
    var stalled=players[0];
    await using var stream=stalled.Outbox.ReadAllAsync().GetAsyncEnumerator();
    var waiting=stream.MoveNextAsync();
    Check(!waiting.IsCompleted, "Empty sender did not wait");
    var first=BitConverter.GetBytes(0);
    stalled.EnqueueTickState(first);
    Check(await waiting && ReferenceEquals(stream.Current,first), "Async wake");
    int overflow=0, ordinal=0, fast=0;
    var expected=new List<byte[]>();
    // A tick every 50 ms, immediately followed by four ordered packets every fifth tick.
    // Each complete block contributes one sealed tick and four ordered packets.
    for (int tick=1;tick<=40;tick++)
    {
        for (int packet=0; packet<=(tick%5==0 ? 4 : 0);packet++)
        {
            var payload=BitConverter.GetBytes(10*tick+packet);
            foreach(var p in players)
            {
                if(packet==0)p.EnqueueTickState(payload);
                else p.Enqueue(payload);
                if(p==stalled)continue;
                Check(p.Outbox.TryRead(out var read) && ReferenceEquals(read,payload) &&
                    !p.OutboxWasFull && p.Outbox.Count==0, "Backlog spread to another seat");
                fast++;
            }
            if(tick%5==0 && expected.Count<32) expected.Add(payload);
            if(stalled.OutboxWasFull && overflow==0) { overflow=tick; ordinal=packet; }
        }
    }
    Check(overflow==35 && ordinal==2 && ReferenceEquals(stream.Current,first),
        "Unexpected saturation point or overwritten in-flight message");
    foreach(var item in expected)
        Check(await stream.MoveNextAsync() && ReferenceEquals(stream.Current,item),"Lost accepted prefix");
    Check(!await stream.MoveNextAsync() && stalled.Outbox.Completion.IsCompletedSuccessfully, "Stalled iterator hung");
    return new { readers=32, paused=1, ticks=40, tickMs=50, firstOverflowMs=overflow*50,
        orderedOrdinalWithinBurst=ordinal, drainedAfterStall=expected.Count, unaffectedDeliveries=fast };
}

static object Bench()
{
    const int seats = 32, hz = 20, seconds = 120, ticks = hz * seconds;
    const int burstEvery = 5, width = 4;
    // One immutable test token per broadcast, reused across the 32 recipient queues.
    var tokens=Enumerable.Range(0,ticks*(width+1)).Select(BitConverter.GetBytes).ToArray();
    var players=Enumerable.Range(0,seats).Select(i=>new Player("Seat",i%2==0?"cyan":"amber",slot:i/2%8)).ToArray();
    var scenarios=new List<object>();
    foreach (var (readEvery,burst) in new[] { (1,0), (10,0), (1,width), (10,width), (20,width) })
    {
        // Precompute the independent delivery oracle by retaining the tick immediately
        // before each ordered burst and the last tick in each reader interval.
        var expected=new List<byte[]>();
        for (int t=1;t<=ticks;t++)
        {
            bool ordered=burst!=0 && t%burstEvery==0;
            int index=(t-1)*(width+1);
            if(ordered || t%readEvery==0) expected.Add(tokens[index]);
            if(ordered) for (int p=1;p<=burst;p++) expected.Add(tokens[index+p]);
        }
        long Sample(int limit)
        {
            int drained=0;
            long allocated=GC.GetAllocatedBytesForCurrentThread();
            for(int t=1;t<=limit;t++)
            {
                int index=(t-1)*(width+1);
                foreach (var seat in players) seat.EnqueueTickState(tokens[index]);
                if(t%burstEvery==0)
                {
                    for (int p=1;p<=burst;p++) foreach(var seat in players) seat.Enqueue(tokens[index+p]);
                }
                if(t%readEvery!=0) continue;
                int end=0;
                int peak=burst==0 ? 1 : readEvery==1 ? (t%burstEvery==0 ? burst+1 : 1) : readEvery/burstEvery*(burst+1);
                foreach(var seat in players)
                {
                    Check(seat.Outbox.Count==peak, "Unexpected drain depth");
                    int next=drained;
                    while(seat.Outbox.TryRead(out var bytes))
                    {
                        Check(ReferenceEquals(bytes,expected[next++]), "Wrong payload or order in replay");
                    }
                    if (end==0) end=next;
                    Check(next==end && !seat.OutboxWasFull, "Unbalanced or overflowed recipients");
                }
                drained=end;
            }
            long result=GC.GetAllocatedBytesForCurrentThread()-allocated;
            Check(drained==expected.Count*limit/ticks, "Wrong delivery count");
            return result;
        }
        Sample(hz*4);
        long[] bytes=[Sample(ticks),Sample(ticks),Sample(ticks)];
        int queued=expected.Count*seats;
        int input=(ticks + ticks/burstEvery*burst)*seats;
        scenarios.Add(new { drainEveryMs=1000*readEvery/hz, burst, offered=input, delivered=queued,
            coalesced=input-queued, peakDepth=burst==0?1:Math.Max(1,readEvery/burstEvery)*(burst+1),
            bytes, bytesPerDelivered=bytes.Min()/(double)queued, bytesPerSimulatedSecond=bytes.Min()/seconds });
    }
    return new { seats,hz,seconds,burstEveryTicks=burstEvery,scenarios };
}

internal static class Time
{
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="clock")]
    internal static extern ref Stopwatch Clock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="_elapsed")]
    internal static extern ref long Elapsed(Stopwatch clock);
}
