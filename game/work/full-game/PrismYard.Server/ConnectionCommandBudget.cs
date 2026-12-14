namespace PrismYard.Server;

internal sealed class ConnectionCommandBudget(TimeProvider clock)
{
    private const int CommandsPerSecond = 30;
    private const int Capacity = 8;
    // Fixed-point credit retains fractions of a command between consecutive reads.
    private const long CommandCost = TimeSpan.TicksPerSecond;
    private long credit = Capacity * CommandCost;
    private long lastTimestamp = clock.GetTimestamp();
    private double lastForward;
    private double lastStrafe;
    private bool lastCrouch;
    private bool lastSprint;

    // One WebSocket receive loop owns this budget and preserves command order.
    public async ValueTask<bool> AdmitAsync(ClientCommand command, CancellationToken cancellationToken)
    {
        while (!TryAdmit(command, out var releaseDelay))
        {
            if (releaseDelay == TimeSpan.Zero)
            {
                return false;
            }

            await Task.Delay(releaseDelay, clock, cancellationToken);
        }

        return true;
    }

    public bool TryAdmit(ClientCommand command, out TimeSpan releaseDelay)
    {
        var now = clock.GetTimestamp();
        var elapsed = clock.GetElapsedTime(lastTimestamp, now);
        lastTimestamp = now;
        var refill = Math.Min(elapsed.Ticks, TimeSpan.TicksPerSecond) * CommandsPerSecond;
        credit = Math.Min(Capacity * CommandCost, credit + refill);

        releaseDelay = TimeSpan.Zero;
        var isMovement = command.TryGetMovement(out var forward, out var strafe, out _);
        if (credit < CommandCost)
        {
            // A held key's release can be the final input from an otherwise idle client.
            if (isMovement && (ReleasesDirection(lastForward, forward) || ReleasesDirection(lastStrafe, strafe)
                || (lastCrouch && !command.Crouch) || (lastSprint && !command.Sprint)))
            {
                var missingCredit = CommandCost - credit;
                var milliseconds = (double)missingCredit / (CommandsPerSecond * TimeSpan.TicksPerMillisecond);
                releaseDelay = TimeSpan.FromMilliseconds(Math.Ceiling(milliseconds));
            }

            return false;
        }

        credit -= CommandCost;
        if (isMovement)
        {
            lastForward = forward;
            lastStrafe = strafe;
            lastCrouch = command.Crouch;
            lastSprint = command.Sprint;
        }

        return true;
    }

    private static bool ReleasesDirection(double previous, double next)
    {
        return previous != 0 && Math.Sign(previous) != Math.Sign(next);
    }
}
