using PrismYard.Server;

internal static class SecondPass
{
    internal static bool Early(string rule) => rule=="entry" || rule=="both";

    internal static bool Hold(string rule,int elapsed,double side,double along)
    {
        if (ExitTest.Hold("clear",elapsed,side,along)) return true;
        if (rule!="release" && rule!="both") return false;
        // Allow 150 extra ms for the turn if the leader is still close
        // to the incoming path. Timers use thirds of a millisecond.
        return elapsed<2250 && side<2*Arena.PlayerRadius+.06;
    }
}
