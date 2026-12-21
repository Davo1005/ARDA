namespace PrismYard.Server;

internal sealed class WeaponPulseCadence
{
    public static readonly TimeSpan Interval = TimeSpan.FromMilliseconds(300);
    private TimeSpan nextReady;

    public bool IsReady(TimeSpan roomElapsed) => roomElapsed >= nextReady;

    // A new round starts everyone together. Respawning or changing slots keeps the delay.
    public void ResetForRound() => nextReady = TimeSpan.Zero;

    // Called under the room lock with elapsed time from the server's monotonic clock.
    public bool TryAccept(TimeSpan roomElapsed) => TryAccept(roomElapsed, Interval);

    public bool TryAccept(TimeSpan roomElapsed, TimeSpan interval)
    {
        if (!IsReady(roomElapsed)) return false;
        // Keep the accepted item's delay even if the player changes equipment.
        nextReady = roomElapsed + interval;
        return true;
    }
}
