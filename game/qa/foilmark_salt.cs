using PrismYard.Server;

// Private one-command test. The gate sees only the movement inputs available
// when the actor steers. The other player can still change orders afterwards.
internal static class Gap
{
    internal static object? Decision;
    internal static bool Test;
    internal static WorldDefinition World = null!;
    internal static Player Other = null!;

    internal static bool Withhold(Player actor)
    {
        if (!Test) return false;
        if (Decision != null) throw new InvalidDataException("Repeated gap decision");
        const int divisions = 400;
        var now = BotPoint.At(actor).Distance(BotPoint.At(Other));
        double minimum = now, time = 0;
        for (int i = 1; i <= divisions; i++)
        {
            double t = .1*i/divisions;
            var a = Separation.Project(actor, World, t);
            var b = Separation.Project(Other, World, t);
            double gap = a.Distance(b);
            if (gap < minimum) { minimum = gap; time = t; }
        }
        bool withhold = minimum < 2*Arena.PlayerRadius;
        Decision = new { now, minimum, atMs = time*1000, withhold };
        return withhold;
    }

    internal readonly record struct Feet(BotPoint Position, double Vx, double Vz, double Yaw,
        int Hits, int Cursor)
    {
        internal static Feet Of(Player actor, int cursor) => new(BotPoint.At(actor),
            Probe.SpeedX(actor), Probe.SpeedZ(actor), actor.Yaw, actor.WallContactSequence, cursor);
    }

    // Check every recorded step of the gated visit against the branch it
    // selected. The fine-grid measurements can then be reused without
    // resimulating a third, identical set of motion prefixes.
    internal readonly record struct Pair(Feet Actor, Feet Ally);
}
