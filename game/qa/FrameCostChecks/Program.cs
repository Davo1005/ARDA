using System.Diagnostics;
using System.Net.WebSockets;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if (args.Length != 2) throw new ArgumentException("Expected package and report path.");
string Digest(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
var assembly = Digest(typeof(GameConnection).Assembly.Location);
Check(assembly == Digest(Path.Combine(args[0], "PrismYard.Server.dll")));
var world = new WorldCatalog(Path.Combine(args[0], "wwwroot")).Get("tokyo");
var room = new GameRoom("FRAMES", world, 8, mode: "casual");
var players = Enumerable.Range(0,16).Select(i => room.TryJoin($"Courier{i}")!).ToArray();
void Drain()
{
    foreach (var player in players) while (player.Outbox.TryRead(out _)) { }
}
Drain();
foreach (var p in players)
{
    room.Apply(p, new("input", .3, .1, p.Yaw + Math.PI));
    room.Apply(p, new("pulse", null, null, null));
}
Drain();
room.Tick();
byte[] Take(Player p) => p.Outbox.TryRead(out var data) ? data : throw new InvalidOperationException();
var payload = Take(players[0]);
Check(players.Skip(1).All(p => payload.AsSpan().SequenceEqual(Take(p))));
var state = JsonSerializer.Deserialize<JsonElement>(payload);
Check(state.GetProperty("players").GetArrayLength() == 16 && state.GetProperty("phase").GetString() == "playing");
Check(GameConnection.MessageFlags(payload) == WebSocketMessageFlags.EndOfMessage);
Drain();
room.Apply(players[0], new("ping", null, null, null));
var marker = Take(players[0]);
Check(JsonSerializer.Deserialize<JsonElement>(marker).GetProperty("teamPings").GetArrayLength() == 1);
// Never forward a real welcome. Use a padded fixture without credentials.
var welcome = JsonSerializer.SerializeToUtf8Bytes(new { type = "welcome", padding = new string('a', 4096) });
var unknown = JsonSerializer.SerializeToUtf8Bytes(new { type = "unknown", padding = new string('b', payload.Length) });
var fallback = new[] { marker, welcome, unknown, "{\"type\":\"state\",\"teamPings\":[],\"short\":true}"u8.ToArray() };
foreach (var test in fallback)
    Check(GameConnection.MessageFlags(test) == (WebSocketMessageFlags.EndOfMessage | WebSocketMessageFlags.DisableCompression));
var rows = new List<object>();
// Negative 15 exercises a real private marker over a deflate-capable 15-bit connection.
int[] sizes = [0, 15, 14, 13, 12, 11, 10, -15];
Console.WriteLine($"Coil Market public={payload.Length} private={marker.Length}");
foreach (int sockets in new[] {1,16})
{
    foreach (int bits in sizes)
        await Probe(sockets, bits, 0, 64);
    if (args[1] == "verify") continue;
    for (int pass = 1; pass <= 6; pass++)
        foreach (int bits in (pass % 2 == 1 ? sizes.AsEnumerable() : sizes.Reverse()))
            await Probe(sockets, bits, pass, 2048);
}

// A new peer can decode any frame independently when the server forbids context takeover.
async Task Peer(Sink sink, WebSocketDeflateOptions? compression, byte[] expected)
{
    using var stream = new MemoryStream(sink.Bytes, 0, sink.LastLength, writable: true, publiclyVisible: false);
    using var client = WebSocket.CreateFromStream(stream, new WebSocketCreationOptions {
        IsServer = false, KeepAliveInterval = Timeout.InfiniteTimeSpan, DangerousDeflateOptions = compression
    });
    var buffer = new byte[expected.Length + 1];
    int offset = 0;
    while (true)
    {
        var part = await client.ReceiveAsync(buffer.AsMemory(offset), CancellationToken.None);
        Check(part.MessageType == WebSocketMessageType.Text && (part.Count > 0 || part.EndOfMessage));
        offset += part.Count;
        Check(offset <= expected.Length);
        if (part.EndOfMessage) break;
    }
    Check(buffer.AsSpan(0, offset).SequenceEqual(expected));
}

async Task Probe(int count, int variant, int pass, int frames)
{
    bool privateFrame = variant < 0;
    int bits = Math.Abs(variant);
    byte[] packet = privateFrame ? marker : payload;
    var pipes = new Sink[count];
    var sockets = new WebSocket[count];
    var options = new WebSocketCreationOptions {
        IsServer = true, KeepAliveInterval = Timeout.InfiniteTimeSpan,
        DangerousDeflateOptions = bits == 0 ? null : new WebSocketDeflateOptions {
            ServerMaxWindowBits = bits, ServerContextTakeover = false
        }
    };
    try
    {
        for (int i=0; i<count; i++)
        {
            var sink = pipes[i] = new Sink();
            var socket = sockets[i] = WebSocket.CreateFromStream(sink, options);
            foreach (var test in fallback)
            {
                await socket.SendAsync(test.AsMemory(), WebSocketMessageType.Text, GameConnection.MessageFlags(test), default);
                Check(sink.Bytes[0] == 0x81 && sink.Bytes.AsSpan(sink.LastLength-test.Length,test.Length).SequenceEqual(test));
                if (i == 0) await Peer(sink, options.DangerousDeflateOptions, test);
            }
            await socket.SendAsync(packet.AsMemory(), WebSocketMessageType.Text, GameConnection.MessageFlags(packet), default);
            Check(sink.Bytes[0]==(bits == 0 || privateFrame ? 0x81 : 0xC1));
            sink.Writes = 0;
        }
        int bytes = pipes[0].LastLength;
        byte[] first = pipes[0].Bytes.AsSpan(0, bytes).ToArray();
        await Peer(pipes[0], options.DangerousDeflateOptions, packet);
        int thread = Environment.CurrentManagedThreadId;
        long start = GC.GetAllocatedBytesForCurrentThread();
        long t = Stopwatch.GetTimestamp();
        for (int i=0; i<frames; i++)
        {
            var send = sockets[i%count].SendAsync(packet.AsMemory(), WebSocketMessageType.Text,
                GameConnection.MessageFlags(packet), default);
            Check(send.IsCompletedSuccessfully);
            await send;
        }
        double us = Stopwatch.GetElapsedTime(t).TotalMicroseconds;
        long allocated = GC.GetAllocatedBytesForCurrentThread() - start;
        Check(thread == Environment.CurrentManagedThreadId);
        Check(pipes.All(p => p.Writes == frames/count && p.LastLength == bytes &&
                            p.Bytes.AsSpan(0,bytes).SequenceEqual(first)));
        await Peer(pipes[^1], options.DangerousDeflateOptions, packet);
        if (pass > 0)
        {
            rows.Add(new { count, bits, privateFrame, pass, frames, bytes, us, allocated });
            Console.WriteLine($"{count} x {variant} / {pass} | {bytes} B, {us/frames:F2} us, {(double)allocated/frames:F2} B allocation");
        }
    }
    finally { foreach (var socket in sockets) socket?.Dispose(); }
}

if (args[1] == "verify") return;
var report = new { assembly, runtime = Environment.Version.ToString(), worldKey = world.Key,
    publicBytes = payload.Length, privateBytes = marker.Length, privacyFlags = true, peerDecode = true, rows };
File.WriteAllText(args[1],JsonSerializer.Serialize(report,new JsonSerializerOptions {WriteIndented=true}) + "\n");

static void Check(bool passed, [System.Runtime.CompilerServices.CallerLineNumber] int line=0)
{
    if (!passed) throw new InvalidDataException($"Failed invariant on line {line}");
}

sealed class Sink : MemoryStream
{
    public byte[] Bytes { get; } = new byte[65536];
    public int Writes;
    public int LastLength;
    public override ValueTask WriteAsync(ReadOnlyMemory<byte> data, CancellationToken cancellationToken = default)
    {
        data.CopyTo(Bytes);
        LastLength=data.Length;
        Writes++;
        return ValueTask.CompletedTask;
    }
}
