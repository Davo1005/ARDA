using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;
using PrismYard.Server.Identity;

bool baseline = args.Length == 3 && args[2] == "--reference";
if (args.Length != 2 && !baseline) throw new ArgumentException("Expected an extracted player folder and new JSON output.");
string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
var server = Hash(typeof(Player).Assembly.Location);
Check(server == Hash(Path.Combine(args[0], "PrismYard.Server.dll")), "Unexpected server build.");
var world = new WorldCatalog(Path.Combine(args[0], "wwwroot")).Worlds.Single(w => w.Key == "yerevan");
var rows = new List<object>();
var samples = new List<object>();
foreach (bool amber in new[] { false, true })
{
    foreach (string stance in new[] { "sprint", "jump", "feedback", "shortFeedback", "nearExpiry", "expired" })
        rows.Add(Trial(amber, stance));
    foreach (string action in new[] { "input", "pulse", "jump" })
        foreach (bool fresh in new[] { false, true })
            samples.Add(Sample(amber, action, fresh));
}

using var file = File.Open(args[1], FileMode.CreateNew);
JsonSerializer.Serialize(file, new { server, baseline, rows, samples });

object Trial(bool amber, string stance)
{
    using var directory = new RoomDirectory(() => new());
    bool expired = stance == "expired";
    var origin = Connection();
    var observer = new VerifiedPlaySession("witness", "one", () => true);
    var first = directory.Join("RACE", "First", world, 1, PlayerModels.Default, amber ? observer : origin, mode: "casual");
    var room = first.Room;
    var clock = Time.Clock(room);
    clock.Reset();
    var holds = new HoldClock();
    Time.Timer(Time.Returns(room)) = holds;
    var second = directory.Join("RACE", "Second", world, 1, PlayerModels.Default, amber ? origin : observer, mode: "casual");
    var member = (amber ? second : first).Player!;
    var peer = (amber ? first : second).Player!;
    var proof = Welcome(member, false);
    Check(member.Team == (amber ? "amber" : "cyan"), "Wrong starting seat.");
    int elapsed = 0;
    void Advance(int ms)
    {
        elapsed += ms;
        holds.Now += ms;
        Time.Elapsed(clock) = elapsed * Stopwatch.Frequency / 1000;
        room.Tick();
        Drain(peer);
    }
    bool Send(VerifiedPlaySession owner, ClientCommand command) =>
        directory.ApplyCommand(room, member, owner, command, new FairPlayGuard(TimeProvider.System));
    var gun = member.Loadout.ActiveMagazine!;
    var fire = new ClientCommand("pulse", null, null, null);
    var run = new ClientCommand("input", 1, 0, member.Yaw, Sprint: true);
    Check(Send(origin, fire) && Send(origin, new("reload", null, null, null)) && gun.Reloading, "Reload setup.");
    if (stance is not ("feedback" or "shortFeedback"))
    {
        // Finish all feedback displacement before moving. Reload is still active.
        for (int i = 0; i < 9; i++)
            Advance(50);
        Check(member.Loadout.Feedback == 0 && Send(origin, run), "Sprint setup.");
        for (int i = 0; i < 5; i++)
            Advance(50);
        Check(member.Sprinting && member.IsMoving && gun.Reloading, "Missing sprint or reload.");
        if (stance == "jump")
        {
            Check(Send(origin, new("jump", null, null, null)), "Jump setup.");
            Advance(50);
            Check(!member.Grounded && member.Y > 0, "Expected to be airborne.");
        }
    }
    var spawn = member.SpawnSequence;
    var beforeY = member.Y;
    var old = member.Outbox;
    Drain(member);
    directory.Leave(room.Code, room, member, origin, unexpected: true);
    var x = member.X;
    var z = member.Z;
    var velocity = (int)Math.Round(1000 * double.Hypot(member.WalkVelocity.X, member.WalkVelocity.Z));
    Check(!gun.Reloading && !member.Sprinting && !member.Crouching && old.Completion.IsCompletedSuccessfully, "Hold failed.");
    Check(gun.Loaded == 11 && gun.Reserve == 24 && gun.ReloadCompletedSequence == 0, "Ammo while held.");
    Check(!Send(origin, run) && !Send(origin, fire), "Held seat accepted commands.");
    int holdMs = stance switch
    {
        "expired" => RoomReconnect.WindowSeconds * 1000,
        "nearExpiry" => RoomReconnect.WindowSeconds * 1000 - 1,
        "shortFeedback" => 100,
        _ => 4000
    };
    Advance(holdMs);
    Check(room.AccessSnapshot().ActiveCount == 1 && room.AccessSnapshot().HeldCount == (expired ? 0 : 1),
        "Hold population.");
    var (owner, loser, returned) = Race(directory, room, world, proof);
    Check((returned != member) == expired && returned.Team == member.Team && returned.Slot == member.Slot, "Seat mismatch.");
    member = returned;
    var nextProof = Welcome(member, !expired);
    Check(nextProof != proof && member.Outbox != old && member.Outbox.Count == 1, "Welcome sequence.");
    var initial = ReadState(member);
    Check(initial == elapsed && (expired || member.SpawnSequence == spawn && member.Y == beforeY), "Unexpected return state.");
    var pulse = member.Loadout.PulseSequence;
    int feedbackMilli = (int)Math.Round(1000 * member.Loadout.Feedback);
    if (!expired)
        Check(member.X == x && member.Z == z, "Displaced during absence.");
    foreach (var stale in new[] { origin, loser })
    {
        Check(!Send(stale, run) && !Send(stale, fire), "Previous connection changed seat.");
        directory.Leave(room.Code, room, member, stale, unexpected: true);
        directory.Leave(room.Code, room, member, stale);
    }
    Check(room.AccessSnapshot() is { ActiveCount: 2, HeldCount: 0 } && member.Loadout.PulseSequence == pulse &&
          !member.Sprinting && !member.Crouching, "Unexpected change after return.");
    Check(member.Loadout.ActiveMagazine is { Reloading: false } &&
          (expired || (gun.Loaded == 11 && gun.Reserve == 24 && gun.ReloadCompletedSequence == 0)), "Held reload completed.");
    x = member.X;
    z = member.Z;
    for (int i = 0; i < 16; i++)
        Advance(50);
    int drift = (int)Math.Round(1000 * double.Hypot(member.X - x, member.Z - z));
    Console.WriteLine($"{member.Team} {stance}: held speed {velocity} mm/s, drift {drift} mm");
    Check(member.Grounded && !member.IsMoving && member.WalkVelocity == (0d, 0d), "Unsettled returned player.");
    if (stance is "feedback" or "shortFeedback")
    {
        int residual = baseline ? 350 : Math.Max(0, 350 - holdMs);
        Check(drift == (int)Math.Round(residual * residual / 700d) &&
            feedbackMilli == (int)Math.Round(residual * 1000d / 350), "Incorrect remaining shot feedback.");
    }
    else if (!baseline)
        Check(velocity == 0 && drift == 0, "Returned movement leaked.");
    else if (!expired)
        Check(velocity > 0 && drift > 0, "Expected original glide.");
    if (stance == "jump")
        Check(member.LandingSequence == 1, "Lost vertical arc.");
    Check(Send(owner, run) && Send(owner, fire) && member.Loadout.PulseSequence == pulse + 1, "Winning connection not active.");
    Advance(50);
    Check(member.Sprinting && member.IsMoving, "Fresh movement failed.");
    Drain(member);
    directory.Leave(room.Code, room, member, owner, unexpected: true);
    Check(room.AccessSnapshot().HeldCount == 1, "Second hold failed.");
    var last = Connection();
    var again = directory.Join(room.Code, "Return", world, 1, PlayerModels.Default, last, returnProof: nextProof, mode: "casual");
    Check(again.Player == member && Welcome(member, true) != nextProof && !Send(owner, run), "Second return ownership.");
    directory.Leave(room.Code, room, member, last);
    Check(room.AccessSnapshot() is { ActiveCount: 1, HeldCount: 0 }, "Final leave failed.");
    return new
    {
        team = member.Team,
        stance,
        holdMs,
        feedbackMilli,
        heldSpeedMmS = velocity,
        driftMm = drift,
        returned = !expired,
        winners = 1,
        declined = 1,
        staleCommandsDenied = 4,
        secondReturn = true
    };
}

object Sample(bool amber, string action, bool fresh)
{
    using var directory = new RoomDirectory(() => new());
    var origin = Connection();
    var observer = new VerifiedPlaySession("witness", "one", () => true);
    var first = directory.Join("SAMPLE", "First", world, 1, PlayerModels.Default, amber ? observer : origin, mode: "casual");
    var room = first.Room;
    var clock = Time.Clock(room);
    clock.Reset();
    var second = directory.Join(room.Code, "Second", world, 1, PlayerModels.Default, amber ? origin : observer, mode: "casual");
    var p = (amber ? second : first).Player!;
    string proof = Welcome(p, false);
    Drain(p);
    void Tick(int t)
    {
        Time.Elapsed(clock) = t * Stopwatch.Frequency / 1000;
        room.Tick();
    }
    Tick(100);
    var staleStamp = ReadState(p);
    int spawn = p.SpawnSequence;
    directory.Leave(room.Code, room, p, origin, unexpected: true);
    Tick(350);
    var owner = Connection();
    var returned = directory.Join(room.Code, "Return", world, 1, PlayerModels.Default, owner, returnProof: proof, mode: "casual");
    Check(returned.Player == p && p.SpawnSequence == spawn, "Sample fixture changed life.");
    Welcome(p, true);
    var current = ReadState(p);
    Check(current - staleStamp == 250, "Unexpected sample age.");
    var cmd = action == "input" ? new ClientCommand("input", 1, 0, p.Yaw, Sprint: true) :
        new ClientCommand(action, null, null, null);
    var x = p.X;
    var z = p.Z;
    cmd = cmd with
    {
        SeenTimeMs = fresh ? current : staleStamp,
        SeenSpawn = spawn
    };
    // Directory acceptance only confirms ownership. Measure the command's
    // actual effect after the room validates its sample timestamp.
    Check(directory.ApplyCommand(room, p, owner, cmd, new FairPlayGuard(TimeProvider.System)), "Valid binding rejected.");
    Tick(400);
    int distance = (int)Math.Round(1000 * double.Hypot(p.X - x, p.Z - z));
    int height = (int)Math.Round(1000 * p.Y);
    int pulses = p.Loadout.PulseSequence;
    int loaded = p.Loadout.ActiveMagazine!.Loaded;
    bool applied = action switch
    {
        "input" => p.IsMoving && p.Sprinting && distance > 0,
        "pulse" => pulses == 1 && loaded == 11,
        _ => !p.Grounded && height > 0
    };
    Console.WriteLine($"{p.Team} {action}, fresh {fresh}, applied {applied}, floor {p.SpawnInputFloorMs}");
    Check(applied == (fresh || baseline) && p.SpawnInputFloorMs == (baseline ? 0 : current),
        "Wrong sample effect or floor.");
    if (!applied)
        Check(distance == 0 && height == 0 && !p.Sprinting && p.Grounded && pulses == 0 && loaded == 12, "Partial stale action.");
    return new
    {
        team = p.Team,
        action,
        fresh,
        seenMs = cmd.SeenTimeMs,
        returnMs = current,
        floorMs = p.SpawnInputFloorMs,
        applied,
        distanceMm = distance,
        heightMm = height,
        pulses,
        loaded
    };
}

static (VerifiedPlaySession Winner, VerifiedPlaySession Loser, Player Player) Race(
    RoomDirectory directory, GameRoom room, WorldDefinition world, string proof)
{
    using var barrier = new Barrier(2);
    var attempts = new[] { Connection(), Connection() };
    var results = attempts.Select(session => Task.Factory.StartNew<Player?>(() =>
    {
        if (!barrier.SignalAndWait(TimeSpan.FromSeconds(5)))
            throw new TimeoutException("Join barrier.");
        try
        {
            var result = directory.Join(room.Code, "Return", world, 1, PlayerModels.Default, session,
                returnProof: proof, mode: "casual");
            return result.Player ?? throw new InvalidDataException("Unexpected capacity rejection.");
        }
        catch (GameSeatException) { return null; }
    }, CancellationToken.None, TaskCreationOptions.LongRunning, TaskScheduler.Default)).ToArray();
    Task.WaitAll(results);
    int winner = Enumerable.Range(0, 2).Single(i => results[i].Result != null);
    return (attempts[winner], attempts[1 - winner], results[winner].Result!);
}
static long ReadState(Player p)
{
    if (!p.Outbox.TryRead(out var bytes))
        throw new InvalidDataException("Expected state.");
    using var message = JsonDocument.Parse(bytes);
    var packet = message.RootElement;
    Check(packet.GetProperty("type").GetString() == "state" && packet.GetProperty("phase").GetString() == "playing",
        "Expected playing state.");
    return packet.GetProperty("inputTimeMs").GetInt64();
}

static VerifiedPlaySession Connection() => new("fixture", "one", () => true);
static void Drain(Player player)
{
    while (player.Outbox.TryRead(out _))
    {
    }
}
static string Welcome(Player player, bool returned)
{
    if (!player.Outbox.TryRead(out var bytes))
        throw new InvalidDataException("No welcome.");
    using var message = JsonDocument.Parse(bytes);
    var packet = message.RootElement;
    Check(packet.GetProperty("type").GetString() == "welcome" &&
          packet.GetProperty("returned").GetBoolean() == returned, "Unexpected welcome.");
    return packet.GetProperty("returnProof").GetString()!;
}
static void Check(bool ok, string name)
{
    if (!ok)
        throw new InvalidDataException(name);
}
sealed class HoldClock : TimeProvider
{
    public long Now
    {
        get; set;
    }
    public override long TimestampFrequency => 1000;
    public override long GetTimestamp() => Now;
}
static class Time
{
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "returns")]
    internal static extern ref RoomReconnect Returns(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "time")]
    internal static extern ref TimeProvider Timer(RoomReconnect holds);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "clock")]
    internal static extern ref Stopwatch Clock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "_elapsed")]
    internal static extern ref long Elapsed(Stopwatch clock);
}
