namespace PrismYard.Server;

internal sealed class WeaponPulseCadence
{
    public static readonly TimeSpan Interval = TimeSpan.FromMilliseconds(300);
    private TimeSpan? lastAccepted;

    public bool IsReady(TimeSpan roomElapsed) => lastAccepted is not TimeSpan previous || roomElapsed - previous >= Interval;

    // Called under the room lock with elapsed time from the server's monotonic clock.
    public bool TryAccept(TimeSpan roomElapsed)
    {
        if (!IsReady(roomElapsed))
        {
            return false;
        }
        lastAccepted = roomElapsed;
        return true;
    }
}
