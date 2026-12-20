using PrismYard.Server;

// Keep the Sealcut relative-speed trigger and change only A6's release.
// "along" uses the direction A6 had before its braking command.
internal static class ExitTest
{
    internal static bool Hold(string rule,int elapsed,double lateral,double along)
    {
        if (elapsed<750) return true;
        return rule switch {
            "ratio" => false,
            "bounded" => elapsed<1200,
            "clear" => elapsed<1800 && lateral<2*Arena.PlayerRadius+.06,
            "room" => elapsed<1200 && lateral<2*Arena.PlayerRadius+.06 &&
                      along<MovementPhysics.WalkSpeed*.25,
            _ => throw new InvalidOperationException(rule)
        };
    }
}
