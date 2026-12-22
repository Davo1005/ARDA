using System.Diagnostics.CodeAnalysis;
using System.Threading.Channels;

namespace PrismYard.Server;

internal sealed class Player(string name, string team, string model = PlayerModels.Default, int slot = 0)
{
    private readonly MovementPhysics movement = new();
    private double forward;
    private double strafe;
    private long? movementSampleMs;
    private TimeSpan heldAt;
    private bool playerControlled;
    internal const int OutboxCapacity = 32;
    private PlayerOutbox messages = new(OutboxCapacity);

    public string Id { get; } = Guid.NewGuid().ToString("N");
    public string Name { get; } = name;
    public string Team { get; } = team;
    public string? AccountId { get; init; }
    private static readonly IReadOnlyDictionary<int, string> BaseSkins = new Dictionary<int, string>();
    public IReadOnlyDictionary<int, string> EquippedSkinIdsBySlot { get; private set; } = BaseSkins;
    public string? EquippedSkinId => EquippedSkinIdsBySlot.GetValueOrDefault(Loadout.ActiveSlot);
    public string ActiveSkinId => EquippedSkinId ?? DeviceCatalog.Get(Loadout.ActiveSlot).BaseSkinId;

    public bool SetDeviceSkins(IReadOnlyDictionary<int, string>? skins)
    {
        skins ??= BaseSkins;
        var changed = skins.Count != EquippedSkinIdsBySlot.Count
            || skins.Any(binding => EquippedSkinIdsBySlot.GetValueOrDefault(binding.Key) != binding.Value);
        EquippedSkinIdsBySlot = skins;
        return changed;
    }
    public string Model { get; } = PlayerModels.IsSupported(model) ? model
        : throw new ArgumentOutOfRangeException(nameof(model), model, "Joining a team requires a supported player model.");
    public int Slot { get; } = slot is >= 0 and < 8 ? slot
        : throw new ArgumentOutOfRangeException(nameof(slot), slot, "Joining a team requires a seat from 0 through 7.");
    public int SpawnSequence { get; private set; }
    internal long SpawnInputFloorMs { get; private set; }
    public Loadout Loadout { get; } = new();
    public double X { get; private set; }
    public double Z { get; private set; }
    public bool IsMoving { get; private set; }
    public double Y => movement.Y;
    public bool Grounded => movement.Grounded;
    internal (double X, double Z) WalkVelocity => movement.WalkVelocity;
    public bool Crouching { get; private set; }
    public bool Sprinting { get; private set; }
    public double StanceSpeedScale => Crouching ? .5 : Sprinting ? 1.4 : 1;
    public double StanceLowering => Crouching ? .38 : 0;
    internal double TorsoHeight => (Model switch { "wayfinder" => 1.25, "signal" => 1.24, _ => 1.21 }) - StanceLowering;
    internal double TorsoY => Y + TorsoHeight;
    public int LandingSequence => movement.LandingSequence;
    public int WallContactSequence => movement.WallContactSequence;
    public double Yaw { get; private set; }
    public ChannelReader<byte[]> Outbox => messages;
    public bool OutboxWasFull => messages.WasFull;

    public void Enqueue(byte[] message) => messages.Enqueue(message, periodic: false);
    public void EnqueueTickState(byte[] message) => messages.Enqueue(message, periodic: true);
    public void Complete() => messages.Complete();
    internal void ReopenOutbox() => messages = new(OutboxCapacity);

    internal void SuspendMovement(TimeSpan now)
    {
        heldAt = now;
        SetMovementInput(0, 0, Yaw, crouch: false, sprint: false);
        // A held seat is absent from physics ticks. Drop horizontal momentum
        // without teleporting a jumper or changing the landing or contact counts.
        movement.StopWalking();
        IsMoving = false;
    }

    internal void ResumeAfterHold(TimeSpan now)
    {
        // Feedback ages during the absence, but there is no player to push.
        Loadout.AdvanceFeedback((now - heldAt).TotalSeconds);
        // The same life can return. Accept input from its new snapshots only.
        SpawnInputFloorMs = (long)now.TotalMilliseconds;
    }

    public void Respawn(WorldDefinition world) => RespawnAt(world, 0);

    internal void RespawnAt(WorldDefinition world, long inputFloorMs)
    {
        SpawnInputFloorMs = inputFloorMs;
        Loadout.RestoreOnSpawn();
        var spawn = world.Spawn(Team, Slot);
        X = spawn.X;
        Z = spawn.Z;
        IsMoving = false;
        movement.ResetOnSpawn(world, X, Z);
        SetInput(0, 0, spawn.Yaw);
        SpawnSequence++;
    }

    public void SetInput(double newForward, double newStrafe, double yaw) =>
        SetMovementInput(newForward, newStrafe, yaw, crouch: false, sprint: false, seenTimeMs: null, fromPlayer: false);

    public void SetMovementInput(double newForward, double newStrafe, double yaw, bool crouch, bool sprint) =>
        SetMovementInput(newForward, newStrafe, yaw, crouch, sprint, null);

    internal void SetMovementInput(double newForward, double newStrafe, double yaw, bool crouch, bool sprint,
        long? seenTimeMs, bool fromPlayer = true)
    {
        playerControlled = fromPlayer;
        movementSampleMs = seenTimeMs;
        Crouching = crouch;
        Sprinting = sprint && !crouch && (newForward != 0 || newStrafe != 0);
        forward = Math.Clamp(newForward, -1, 1);
        strafe = Math.Clamp(newStrafe, -1, 1);
        Yaw = yaw;
    }

    internal void ExpireMovement(long oldestSampleMs)
    {
        if (movementSampleMs < oldestSampleMs) SetMovementInput(0, 0, Yaw, crouch: false, sprint: false);
    }

    public void Move(double seconds, WorldDefinition world)
    {
        if (!double.IsFinite(seconds) || seconds < 0)
        {
            throw new ArgumentOutOfRangeException(nameof(seconds), "Moving a player requires a nonnegative interval.");
        }
        // Keep player sweeps short during every stance and while braking.
        // A single long axis sweep can miss a corner even at walking speed.
        // Scripted bot routes use SetInput and keep their original timing.
        const double maxGroundStep = 1d / 60;
        var moving = forward != 0 || strafe != 0 || movement.WalkVelocity != (0d, 0d);
        var splitGroundStep = playerControlled && moving && world.Blocks.Count > 0;
        IsMoving = false;
        do
        {
            var step = Grounded
                ? (splitGroundStep ? Math.Min(seconds, maxGroundStep) : seconds)
                : movement.StepDuration(seconds, world.GroundHeight(X, Z));
            var push = Loadout.AdvanceFeedback(step);
            var next = movement.Advance(this, world, forward, strafe, step, push);
            IsMoving |= next.X != X || next.Z != Z;
            (X, Z) = next;
            seconds -= step;
        } while (seconds > 1e-12);
    }

    public bool TryJump() => movement.TryJump(Loadout.MoveScale);

    public void MoveByDevice(double yaw, double distance, WorldDefinition world)
    {
        // Sample the whole path so a ribbon or fan cannot move a player through cover.
        var steps = (int)Math.Ceiling(distance / (Arena.PlayerRadius / 2));
        var (sin, cos) = Math.SinCos(yaw);
        var stepX = sin * distance / steps;
        var stepZ = cos * distance / steps;
        for (var step = 0; step < steps; step++)
        {
            if (!movement.TryDeviceStep(world, X, Z, X + stepX, Z + stepZ))
            {
                break;
            }
            X += stepX;
            Z += stepZ;
            IsMoving = true;
        }
    }
}

internal sealed class PlayerOutbox(int capacity) : ChannelReader<byte[]>
{
    private sealed class Entry(byte[] payload)
    {
        public byte[] Payload { get; set; } = payload;
    }

    private readonly Lock gate = new();
    private readonly Channel<Entry> queue = Channel.CreateBounded<Entry>(capacity);
    private Entry? pendingTick;
    private bool closed;
    private volatile bool wasFull;

    public bool WasFull => wasFull;
    public override bool CanCount => true;
    public override int Count => queue.Reader.Count;
    public override Task Completion => queue.Reader.Completion;
    public override ValueTask<bool> WaitToReadAsync(CancellationToken token = default) => queue.Reader.WaitToReadAsync(token);

    public void Enqueue(byte[] payload, bool periodic)
    {
        lock (gate)
        {
            if (closed)
            {
                return;
            }
            // Only an unread tick at the tail may change. Every ordered message seals the preceding tick.
            if (periodic && pendingTick is not null)
            {
                pendingTick.Payload = payload;
                return;
            }

            var entry = new Entry(payload);
            if (queue.Writer.TryWrite(entry))
            {
                pendingTick = periodic ? entry : null;
                return;
            }

            wasFull = true;
            Close();
        }
    }

    public override bool TryRead([NotNullWhen(true)] out byte[]? payload)
    {
        lock (gate)
        {
            if (!queue.Reader.TryRead(out var entry))
            {
                payload = null;
                return false;
            }
            if (entry == pendingTick)
            {
                pendingTick = null;
            }
            payload = entry.Payload;
            return true;
        }
    }

    public override bool CanPeek => true;
    public override bool TryPeek([NotNullWhen(true)] out byte[]? payload)
    {
        lock (gate)
        {
            if (queue.Reader.TryPeek(out var entry))
            {
                payload = entry.Payload;
                return true;
            }
            payload = null;
            return false;
        }
    }

    public void Complete()
    {
        lock (gate)
        {
            Close();
        }
    }

    private void Close()
    {
        closed = true;
        pendingTick = null;
        queue.Writer.TryComplete();
    }
}
