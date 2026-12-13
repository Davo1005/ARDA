namespace PrismYard.Server;

internal sealed class ZoneHoldClock
{
    public string? Owner { get; private set; }
    private TimeSpan creditedThrough;

    public void Reset(TimeSpan now)
    {
        Owner = null;
        creditedThrough = now;
    }

    public void ObserveOwner(string? controllingTeam, TimeSpan now)
    {
        if (controllingTeam == Owner) return;
        Owner = controllingTeam;
        creditedThrough = now;
    }

    public int Advance(string? controllingTeam, TimeSpan now)
    {
        // Settle the previous owner up to this authoritative sample before dropping its
        // fractional second. A change immediately after a whole second still earns that point.
        var seconds = Owner != null && now > creditedThrough
            ? (now - creditedThrough).Ticks / TimeSpan.TicksPerSecond : 0;
        creditedThrough += TimeSpan.FromTicks(seconds * TimeSpan.TicksPerSecond);
        ObserveOwner(controllingTeam, now);
        return (int)seconds;
    }
}
