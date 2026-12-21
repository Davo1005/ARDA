using System.Buffers;
using System.Text.Json.Serialization;
using System.Diagnostics;
using System.Linq.Expressions;
using System.Net.WebSockets;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using Microsoft.Extensions.Logging.Abstractions;
using PrismYard.Server;

bool smoke = args.Length==3 && args[2]=="--smoke";
if(args.Length!=2 && !smoke) throw new ArgumentException("Expected publication directory and output file");
static string Digest(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));
var assembly=Digest(typeof(GameRoom).Assembly.Location);
Require(assembly==Digest(Path.Combine(args[0],"PrismYard.Server.dll")),"Assembly drift");
var world=new WorldCatalog(Path.Combine(args[0],"wwwroot")).Get("tokyo");
var rooms=new List<object>();
int repetitions=smoke?1:7, iterations=smoke?1:192;
const int batch=32;
foreach(int teamSize in new[]{1,8})
foreach(bool split in new[]{false,true})
{
    var game=new GameRoom("COST",world,teamSize,mode:"casual");
    var clock=Server.Clock(game);
    clock.Reset();
    Player[] seats=Enumerable.Range(1,2*teamSize).Select(i=>game.TryJoin("Seat"+i)!).ToArray();
    var now=TimeSpan.FromMilliseconds(1250);
    Server.Elapsed(clock)=Stopwatch.Frequency*5/4;
    game.Tick();
    var cyan=seats.First(p=>p.Team=="cyan");
    if(split) game.Apply(cyan,new ClientCommand("ping",null,null,null));
    foreach(var seat in seats)
    {
        Require(!seat.OutboxWasFull,"Join traffic overflowed");
        while(seat.Outbox.TryRead(out _)) { }
    }
    string?[] audiences=split ? ["cyan","amber"] : [null];
    object[] players=[],marks=[],effects=[],impacts=[];
    object? zone=null;
    var visible=new object[audiences.Length][];
    var encoded=new byte[audiences.Length][];
    void Prepare()
    {
        Server.Prune(game,now);
        marks=Server.Marks(game);
        effects=Server.Effects(game);
        impacts=Server.Impacts(game);
        players=Server.Players(game,now);
        zone=Server.Zone(game);
        for(int i=0;i<audiences.Length;i++) visible[i]=Server.Pings(game,audiences[i],now);
    }
    void Encode()
    {
        for(int i=0;i<encoded.Length;i++)
            encoded[i]=Server.Encode(game,1250,visible[i],marks,effects,impacts,players,zone);
    }
    void Broadcast()
    {
        Server.Broadcast(game,true,null);
        foreach(var seat in seats)
            if(!seat.Outbox.TryRead(out _)) throw new InvalidDataException("Empty recipient");
    }
    Prepare();
    Encode();
    Server.Broadcast(game,true,null);
    byte[]?[] shared=new byte[audiences.Length][];
    foreach(var seat in seats)
    {
        int i=split&&seat.Team=="amber"?1:0;
        Require(seat.Outbox.TryRead(out var msg) && seat.Outbox.Count==0,"Delivery count");
        shared[i]??=msg;
        Require(ReferenceEquals(msg,shared[i]) && encoded[i].AsSpan().SequenceEqual(msg),"Different broadcast");
        using var doc=JsonDocument.Parse(msg!);
        var pings=doc.RootElement.GetProperty("teamPings");
        Require(pings.GetArrayLength()==(split&&i==0?1:0),"Marker audience");
        if(pings.GetArrayLength()==1) Require(pings[0].GetProperty("sourceId").GetString()==cyan.Id,"Marker origin");
        Require(doc.RootElement.GetProperty("players").GetArrayLength()==seats.Length,"Roster");
    }
    Require(!split || !ReferenceEquals(shared[0],shared[1]),"Private overlap");

    // A separate counterfactual upper bound. Empty rosters still pay for the
    // complete real envelope including pings, history, scores and mode data.
    void Empty()
    {
        for(int i=0;i<encoded.Length;i++)
            _=Server.Encode(game,1250,visible[i],marks,effects,impacts,[],zone);
    }
    void Roster() => _=JsonSerializer.SerializeToUtf8Bytes(players);
    var costs=new Dictionary<string,Action> {
        ["prepare"]=Prepare, ["encode"]=Encode, ["fullBroadcast"]=Broadcast,
        ["envelopesOnly"]=Empty, ["singleRoster"]=Roster
    };
    Utf8JsonWriter? release=null;
    if(split)
    {
        // Private trial. One transient byte range per player. No marker data
        // enters this buffer. Its lifetime ends before each subsequent encode.
        var buffer=new ArrayBufferWriter<byte>(32768);
        var writer=new Utf8JsonWriter(buffer);
        var cached=players.Select(_=>new PlayerBytes()).ToArray();
        var trial=new byte[2][];
        void Shared()
        {
            buffer.Clear();
            for(int i=0;i<players.Length;i++)
            {
                writer.Reset(buffer);
                int from=buffer.WrittenCount;
                JsonSerializer.Serialize(writer,players[i]);
                writer.Flush();
                cached[i].Json=buffer.WrittenMemory[from..];
            }
            for(int i=0;i<trial.Length;i++)
                trial[i]=Server.Encode(game,1250,visible[i],marks,effects,impacts,cached,zone);
        }
        void Checked()
        {
            Shared();
            for(int i=0;i<2;i++) Require(encoded[i].AsSpan().SequenceEqual(trial[i]),"Shared roster altered audience");
        }
        Checked();
        costs["sharedRosterTrial"]=Shared;
        // Keep the writer alive through the timed batches and dispose below.
        release=writer;
    }
    var observations=costs.Keys.ToDictionary(k=>k,_=>new List<Reading>());
    foreach(var test in costs.Values) for(int i=0;i<(smoke?1:80);i++) test();
    for(int pass=0;pass<repetitions;pass++)
    {
        foreach(var (name,test) in pass%2==0?costs.AsEnumerable():costs.Reverse())
            observations[name].Add(Measure(test,iterations));
    }
    release?.Dispose();
    var socketSamples=new List<object>();
    for(int i=0;i<encoded.Length;i++)
    {
        var frame=encoded[i];
        using var stream=new MemoryStream(batch*(frame.Length+16));
        using var socket=WebSocket.CreateFromStream(stream,isServer:true,subProtocol:null,keepAliveInterval:Timeout.InfiniteTimeSpan);
        using var cts=new CancellationTokenSource();
        using var sender=new Sender(socket,cts.Token);
        var reader=seats.First(p=>audiences[i]==null||audiences[i]==p.Team);
        var readings=new List<Reading>();
        for(int pass=smoke?0:-3;pass<repetitions;pass++)
        {
            stream.SetLength(0);
            reader.Complete();
            reader.ReopenOutbox();
            for(int j=0;j<batch;j++) reader.Enqueue(frame);
            reader.Complete();
            int thread=Environment.CurrentManagedThreadId;
            long start=GC.GetAllocatedBytesForCurrentThread();
            long timestamp=Stopwatch.GetTimestamp();
            var work=sender.Run(reader);
            await work;
            double us=Stopwatch.GetElapsedTime(timestamp).TotalMicroseconds;
            long bytes=GC.GetAllocatedBytesForCurrentThread()-start;
            Require(thread==Environment.CurrentManagedThreadId,"Unexpected thread hand-off");
            Require(reader.Outbox.Count==0 && stream.Length==(frame.Length+4)*batch,"WebSocket frame count");
            for(int f=0;f<batch;f++)
            {
                var offset=f*(frame.Length+4);
                Require(stream.GetBuffer()[offset]==0x81 && stream.GetBuffer().AsSpan(offset+4,frame.Length).SequenceEqual(frame),
                    "Wrong uncompressed server payload");
            }
            if(pass>=0)readings.Add(new Reading(us/batch,bytes/(double)batch));
        }
        socketSamples.Add(new { audience=audiences[i]??"both", payload=frame.Length,
            messageFlags=GameConnection.MessageFlags(frame).ToString(),perFrame=Summary(readings) });
    }
    rooms.Add(new {teamSize,split,rawRosterBytes=JsonSerializer.SerializeToUtf8Bytes(players).Length,
        perRoom=observations.ToDictionary(o=>o.Key,o=>Summary(o.Value)), socketSamples});
}
File.WriteAllText(args[1],JsonSerializer.Serialize(new {
    assembly, runtime=Environment.Version.ToString(),repetitions,iterations,batch,rooms
},new JsonSerializerOptions{WriteIndented=true})+"\n");
Console.WriteLine("Four rooms passed byte identity, marker scope, sharing, socket and frame checks.");

static void Require(bool ok,string cause)
{
    if(!ok) throw new InvalidDataException(cause);
}

static Reading Measure(Action action,int count)
{
    long start=GC.GetAllocatedBytesForCurrentThread();
    long timestamp=Stopwatch.GetTimestamp();
    for(int n=0;n<count;n++)action();
    double us=Stopwatch.GetElapsedTime(timestamp).TotalMicroseconds;
    return new Reading(us/count,(GC.GetAllocatedBytesForCurrentThread()-start)/(double)count);
}

static object Summary(List<Reading> values)
{
    var timings=values.Select(r=>r.Us).Order().ToArray();
    return new {medianUs=Math.Round(timings[timings.Length/2],3),
        minUs=Math.Round(timings.First(),3),maxUs=Math.Round(timings.Last(),3),
        medianBytes=Math.Round(values.Select(r=>r.Bytes).Order().ElementAt(values.Count/2),2)};
}

internal readonly record struct Reading(double Us,double Bytes);


// Bind the private CloseRecord once so reflection costs stay outside the timed path.
internal sealed class Sender : IDisposable
{
    private readonly IDisposable record;
    private readonly Func<Player,Task> send;
    internal Sender(WebSocket socket,CancellationToken token)
    {
        var connection=typeof(GameConnection);
        var type=connection.GetNestedType("CloseRecord",BindingFlags.NonPublic)!;
        record=(IDisposable)Activator.CreateInstance(type,NullLogger.Instance,socket,token,token)!;
        var method=connection.GetMethod("SendAsync",BindingFlags.Static | BindingFlags.NonPublic)!;
        var player=Expression.Parameter(typeof(Player));
        var revoked=new TaskCompletionSource();
        var body=Expression.Call(method,Expression.Constant(socket),player,Expression.Constant(token),
            Expression.Constant(record,type),Expression.Constant(revoked.Task,typeof(Task)));
        send=Expression.Lambda<Func<Player,Task>>(body,player).Compile();
    }
    internal Task Run(Player player)=>send(player);
    public void Dispose()=>record.Dispose();
}

internal static class Server
{
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="clock")]
    internal static extern ref Stopwatch Clock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="_elapsed")]
    internal static extern ref long Elapsed(Stopwatch clock);
    [UnsafeAccessor(UnsafeAccessorKind.Method,Name="PruneTeamPings")]
    internal static extern void Prune(GameRoom room,TimeSpan now);
    [UnsafeAccessor(UnsafeAccessorKind.Method,Name="GetEchoMarks")]
    internal static extern object[] Marks(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Method,Name="SnapshotTimedDevices")]
    internal static extern object[] Effects(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Method,Name="RecentDeviceImpacts")]
    internal static extern object[] Impacts(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Method,Name="SnapshotPlayers")]
    internal static extern object[] Players(GameRoom room,TimeSpan now);
    [UnsafeAccessor(UnsafeAccessorKind.Method,Name="SnapshotZoneControl")]
    internal static extern object? Zone(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Method,Name="SnapshotTeamPings")]
    internal static extern object[] Pings(GameRoom room,string? team,TimeSpan now);
    [UnsafeAccessor(UnsafeAccessorKind.Method,Name="SerializeState")]
    internal static extern byte[] Encode(GameRoom room,long ms,object[] pings,object[] marks,object[] effects,
        object[] impacts,object[] players,object? zone);
    [UnsafeAccessor(UnsafeAccessorKind.Method,Name="BroadcastState")]
    internal static extern void Broadcast(GameRoom room,bool periodic,string? team);
}

[JsonConverter(typeof(PlayerBytesConverter))]
internal sealed class PlayerBytes
{
    public ReadOnlyMemory<byte> Json;
}

internal sealed class PlayerBytesConverter : JsonConverter<PlayerBytes>
{
    public override PlayerBytes Read(ref Utf8JsonReader reader, Type type, JsonSerializerOptions options) =>
        throw new NotSupportedException();
    public override void Write(Utf8JsonWriter writer, PlayerBytes value, JsonSerializerOptions options) =>
        writer.WriteRawValue(value.Json.Span,skipInputValidation:true);
}
