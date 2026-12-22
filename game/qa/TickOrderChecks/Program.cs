using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if (args.Length != 2 && !(args.Length == 3 && args[2] is "--profile" or "--authority"))
    throw new ArgumentException("Supply an extracted player folder, a new report path and optional --profile or --authority.");
string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
var server = Hash(typeof(PlayerOutbox).Assembly.Location);
Check(server == Hash(Path.Combine(args[0], "PrismYard.Server.dll")), "Wrong server assembly");
var world = new WorldCatalog(Path.Combine(args[0], "wwwroot")).Worlds.Single(w=>w.Key=="yerevan");
if (args.Length == 3)
{
    if (args[2] == "--authority") SeatAuthority.Run(world, server, args[1]);
    else SeatProfile.Run(world, server, args[1]);
    return;
}
var groups = new SortedDictionary<string, Counts>();
var examples = new SortedDictionary<string, object>();
int maxDepth = 0;
foreach (int periodic in new[]{2,3,4})
foreach (string events in new[]{"","E","e","F","EF","eF","FR","EFR","eFR"})
foreach (string script in Scripts(periodic, events))
{
    var source = Broadcasts(world, script);
    var tokens = source.Select(p=>p.Token).ToArray();
    bool duplicate = Enumerable.Range(1,source.Length-1).Any(i=>source[i-1].Periodic && source[i].Periodic
        && source[i-1].Bytes.AsSpan().SequenceEqual(source[i].Bytes));
    var key = $"{periodic}-{(events.Length==0?"ticks":"events")}-{(duplicate?"repeated":"distinct")}";
    if (!groups.TryGetValue(key,out var count)) groups[key] = count = new();
    count.Scripts++;
    // Only the last unread tick immediately followed by another tick can
    // disappear. Ordered packets seal the preceding tick. Exhaust all subsets
    // of replaceable boundaries, including no reads until the final drain.
    var optional = Enumerable.Range(0,source.Length-1)
        .Where(i=>source[i].Periodic && source[i+1].Periodic).ToArray();
    var streams = new List<StreamView>();
    for (int mask=0; mask < 1 << optional.Length; mask++)
    {
        var queue = new PlayerOutbox(Player.OutboxCapacity);
        var delivered = new List<int>();
        void Drain()
        {
            while (queue.TryRead(out var bytes))
            {
                int index = Array.FindIndex(source, p=>ReferenceEquals(p.Bytes,bytes));
                Check(index>=0 && (delivered.Count==0 || index>delivered[^1]),"Reordered payload");
                delivered.Add(index);
            }
        }
        var expected = new List<int>();
        for (int i=0; i<source.Length; i++)
        {
            queue.Enqueue(source[i].Bytes,source[i].Periodic);
            maxDepth = Math.Max(maxDepth,queue.Count);
            Check(!queue.WasFull && queue.Count<=Player.OutboxCapacity,"Overflow");
            int bit = Array.IndexOf(optional,i);
            if (bit<0) expected.Add(i);
            else if ((mask & (1<<bit))!=0)
            {
                expected.Add(i);
                Drain();
            }
        }
        queue.Complete();
        Drain();
        Check(delivered.SequenceEqual(expected) && queue.Count==0 && queue.Completion.IsCompletedSuccessfully,
            "Lost an ordered event, sealed tick or final tick");
        count.Streams++;
        count.OrderedDelivered += events.Length;
        count.Replaced += source.Length-delivered.Count;
        streams.Add(new(delivered.ToArray(),delivered.Select(i=>tokens[i]).ToArray()));
    }
    foreach (var actor in streams)
    foreach (var peer in streams)
    {
        count.Pairs++;
        var issue = Alignment(actor.Frames, peer.Frames, false);
        var revised = Alignment(actor.Frames, peer.Frames, true);
        if (revised != null) count.Unresolved++;
        Check(issue == revised || issue == "ambiguous", "Changed an unrelated match");
        if (issue == null) continue;
        count.Failures++;
        if (issue=="ambiguous") count.Ambiguous++;
        // Keep a compact witness for each failure, including one where
        // the first common same-stamp payload is third on the actor socket.
        string? kind = script switch
        {
            "PTLL" => "disjoint",
            "PTeLL" when issue=="ambiguous" => "ambiguous",
            "PTTLL" when actor.Indices.Take(3).SequenceEqual([0,1,2]) && peer.Indices[0]==2 => "deeper",
            "PPTLL" when actor.Indices.Take(3).SequenceEqual([0,1,2]) && peer.Indices[0]==2 => "repeated",
            "PPTEFRLL" when actor.Indices.Take(3).SequenceEqual([0,1,2]) && peer.Indices[0]==2 => "ordered",
            _ => null
        };
        if (kind==null) continue;
        examples.TryAdd(kind,new {
            script, issue, source=Wire(tokens), actor=Wire(actor.Frames), peer=Wire(peer.Frames),
            actorIndices=actor.Indices, peerIndices=peer.Indices
        });
    }
}
Check(examples.ContainsKey("disjoint") && examples.ContainsKey("repeated")
    && examples.Count == 5, "Expected prior alignment failures");
var report = new { server, inventory=Hash(Path.Combine(args[0],"SHA256SUMS")), capacity=Player.OutboxCapacity,
    maxDepth, boundary=Boundary(), groups, examples };
using var output = File.Open(args[1],FileMode.CreateNew);
JsonSerializer.Serialize(output, report, new JsonSerializerOptions { PropertyNamingPolicy=JsonNamingPolicy.CamelCase });
Console.WriteLine($"{groups.Values.Sum(g=>g.Scripts)} scripts, {groups.Values.Sum(g=>g.Streams)} outbox deliveries, {groups.Values.Sum(g=>g.Failures)} legacy alignment failures in {groups.Values.Sum(g=>g.Pairs)} pairs.");

static void Check(bool ok,string reason)
{
    if (!ok) throw new InvalidDataException(reason);
}

static int[][] Wire(Token[] stream) => stream.Select(p=>new[]{p.Ms,p.Signature}).ToArray();

// Preserve the one-frame lookahead. Compare the old count of matching
// actor frames with the count of distinct matching state values.
static string? Alignment(Token[] actor, Token[] peer, bool distinct)
{
    int i=0,j=0;
    while (i<actor.Length && j<peer.Length)
    {
        var a=actor[i]; var b=peer[j];
        if (a.Ms<b.Ms) { i++; continue; }
        if (a.Ms>b.Ms) { j++; continue; }
        if (a==b) { i++; j++; continue; }
        var nextA=actor[i+1]; var nextB=peer[j+1];
        bool now = a==nextB;
        bool next = nextA.Ms==a.Ms && (nextA==b || nextA==nextB);
        if (distinct && now && nextA == a) next = false;
        if (now==next) return now ? "ambiguous" : "absent";
        var chosen = now ? a : nextA;
        i += a==chosen ? 1 : 2;
        j += b==chosen ? 1 : 2;
    }
    Check(i==actor.Length && j==peer.Length,"Lost final tick");
    return null;
}

// P repeats current orientation. T turns before a tick. Fix the first tick
// orientation, then enumerate every change bit and ordered event placement.
static IEnumerable<string> Scripts(int ticks,string events,bool first=true)
{
    if (ticks==0) { yield return events+"LL"; yield break; }
    if (events.Length>0)
        foreach (var rest in Scripts(ticks, events[1..], first)) yield return events[0]+rest;
    foreach (var rest in Scripts(ticks-1,events,false))
    {
        yield return "P"+rest;
        if (!first) yield return "T"+rest;
    }
}

static Packet[] Broadcasts(WorldDefinition world, string script)
{
    var room = new GameRoom("ORDER",world,1,mode:"casual");
    var clock = Time.Clock(room);
    clock.Reset();
    var player = room.TryJoin("First",accountId:"fixture-a")!;
    var other = room.TryJoin("Second",accountId:"fixture-b")!;
    while (player.Outbox.TryRead(out _)) {}
    while (other.Outbox.TryRead(out _)) {}
    var result = new List<Packet>();
    var signatures = new List<string>();
    int stamp = 100;
    foreach (char op in script)
    {
        if (op=='L') stamp+=50;
        Time.Elapsed(clock)=stamp*Stopwatch.Frequency/1000;
        switch (op)
        {
            case 'E': case 'e': room.Apply(other,new("equip",null,null,null,op=='E'?35:19)); break;
            case 'F': room.Apply(player,new("pulse",null,null,null)); break;
            case 'R': room.Apply(player,new("reload",null,null,null)); break;
            default:
                if (op=='T') room.Apply(player,new("input",0,0,player.Yaw+.05));
                room.Tick();
                break;
        }
        if (!player.Outbox.TryRead(out var bytes) || !other.Outbox.TryRead(out var second)
            || !bytes.AsSpan().SequenceEqual(second) || player.Outbox.Count!=0 || other.Outbox.Count!=0)
            throw new InvalidDataException($"Unexpected room broadcast for {script} / {op}");
        using var doc = JsonDocument.Parse(bytes);
        var state = doc.RootElement;
        Check(state.GetProperty("inputTimeMs").GetInt32()==stamp &&
            state.GetProperty("phase").GetString()=="playing","Unexpected clock or phase");
        string payload = state.GetProperty("roundId").GetRawText()+state.GetProperty("players").GetRawText();
        if (!signatures.Contains(payload)) signatures.Add(payload);
        result.Add(new(bytes,op is 'P' or 'T' or 'L',new(stamp,signatures.IndexOf(payload))));
    }
    return result.ToArray();
}

static object Boundary()
{
    int capacity = Player.OutboxCapacity;
    var packets=Enumerable.Range(0,capacity+3).Select(BitConverter.GetBytes).ToArray();
    foreach (bool periodicTail in new[]{true,false})
    {
        var q=new PlayerOutbox(capacity);
        for (int i=0;i<capacity;i++) q.Enqueue(packets[i],periodicTail && i==capacity-1);
        q.Enqueue(packets[capacity],true);
        Check(q.Count==capacity && q.WasFull!=periodicTail,"Bad full-tail replacement");
        q.Enqueue(packets[capacity+1],false);
        Check(q.WasFull && q.Count==capacity,"Unbounded backlog");
        for (int i=0;i<capacity;i++)
            Check(q.TryRead(out var bytes) && ReferenceEquals(bytes,packets[periodicTail && i==capacity-1?capacity:i]),
                "Overflow changed prefix");
        Check(q.Completion.IsCompletedSuccessfully,"Overflow failed to close");
    }
    return new { sealedPrefix=capacity, replaceAtCapacity=true, orderedOverflowCloses=true };
}

record Token(int Ms,int Signature);
record Packet(byte[] Bytes,bool Periodic,Token Token);
record StreamView(int[] Indices,Token[] Frames);
sealed class Counts
{
    public int Scripts { get; set; }
    public int Streams { get; set; }
    public int OrderedDelivered { get; set; }
    public int Replaced { get; set; }
    public int Pairs { get; set; }
    public int Failures { get; set; }
    public int Ambiguous { get; set; }
    public int Unresolved { get; set; }
}

internal static class Time
{
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="clock")]
    internal static extern ref Stopwatch Clock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="_elapsed")]
    internal static extern ref long Elapsed(Stopwatch clock);
}
