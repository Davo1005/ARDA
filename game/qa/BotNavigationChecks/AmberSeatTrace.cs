using System.Collections;
using System.Reflection;
using PrismYard.Server;

// Read the actual choices of the amber seat after each simulation tick.
// Keep this observer in the test assembly so both published servers can run unchanged.
internal sealed class AmberSeatTrace(WorldDefinition arena)
{
    private const BindingFlags PrivateInstance = BindingFlags.Instance | BindingFlags.NonPublic;

    private readonly (double X, double Z, double Yaw) origin = arena.Spawn("amber", 1);
    private readonly List<object> events = [];
    private string? lastState;
    private TimeSpan nextAction;
    private int pulses;
    private int targetTicks, visibleTicks, alignedTicks, clearTicks, playingTicks, resets;
    private int? spawn;
    private double? first, last;
    private Player? seat;
    private string phase = "waiting";

    private static T Field<T>(GameRoom room, string name) =>
        (T)(typeof(GameRoom).GetField(name, PrivateInstance)?.GetValue(room)
            ?? throw new MissingFieldException(nameof(GameRoom), name));

    internal void Observe(GameRoom room, WorldDefinition world, BotNavigationMesh mesh, double now)
    {
        var current = Field<string>(room, "phase");
        if (phase != current)
        {
            phase = current;
            events.Add(new { now, phase });
        }
        if (phase != "playing") return;
        var minds = Field<IDictionary>(room, "botMinds");
        seat ??= minds.Keys.Cast<Player>().SingleOrDefault(p => p.Team == "amber" && p.Slot == 1);
        if (seat is null || minds[seat] is not { } mind) return;
        if (first is null && BotPoint.At(seat).Distance(new(origin.X, origin.Z)) > 1.5)
            throw new InvalidDataException("Unexpected start for the amber bot under test.");
        first ??= now;
        last = now;
        playingTicks++;
        if (spawn is not null && spawn != seat.SpawnSequence) resets++;
        spawn = seat.SpawnSequence;
        var type = mind.GetType();
        var choice = type.GetProperty("Opponent", PrivateInstance) ?? throw new MissingMemberException("Opponent");
        var target = (Player?)choice.GetValue(mind);
        var due = (TimeSpan)(type.GetProperty("NextAction", PrivateInstance)?.GetValue(mind)
            ?? throw new MissingMemberException("NextAction"));
        var step = Field<TimeSpan>(room, "lastMove");
        var visible = target != null && mesh.Visible(BotPoint.At(seat), BotPoint.At(target), seat.TorsoY, target.TorsoY);
        var (dx, dz) = Math.SinCos(seat.Yaw);
        var aligned = target != null && Arena.TryTargetDistance(seat, target, dx, dz, out _, out _);
        var clear = target != null && world.PulseReaches(seat, target);
        if (target != null) targetTicks++;
        if (visible) visibleTicks++;
        if (aligned) alignedTicks++;
        if (clear) clearTicks++;

        // AdvanceBotActions schedules 680 + 37 ms per slot. Choosing a
        // different target schedules 600 + 43 ms per slot instead.
        var action = due != nextAction && due - step == TimeSpan.FromMilliseconds(680 + seat.Slot * 37);
        var fired = seat.Loadout.PulseSequence > pulses;
        var state = $"{target?.Slot}/{spawn}/{seat.Loadout.Hp}/{visible}/{aligned}/{clear}";
        if (lastState != state || action || fired)
        {
            events.Add(new { now, spawn, hp = seat.Loadout.Hp, cyanSlot = target?.Slot,
                x = Math.Round(seat.X, 3), z = Math.Round(seat.Z, 3), visible, aligned, clear, action, fired });
        }
        lastState = state;
        pulses = seat.Loadout.PulseSequence;
        nextAction = due;
    }

    internal object Report()
    {
        if (playingTicks == 0) throw new InvalidDataException("No active samples for the second amber seat.");
        return new
        {
            origin = new { origin.X, origin.Z },
            method = "Amber slot 1. Post-tick state changes, action intervals and pulses during play. Cyan slot 0 is the host. Visibility is torso sight to the chosen opponent. Aligned tests aim. Clear includes world occlusion. An action tick is a scheduled opportunity and can pass without firing.",
            first, last, phase, playingTicks, targetTicks, visibleTicks, alignedTicks, clearTicks, resets, events
        };
    }
}
