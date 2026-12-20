using PrismYard.Server;
using System.Runtime.CompilerServices;

// Observe steering only after both actors have issued their commands.
// The held track separately uses the input available at A1's decision.
internal sealed class TurnLog
{
    internal static TurnLog? Current;
    public List<double[]> Held { get; } = [];
    public List<double[]> Moves { get; } = [];
    public List<double[]> Actual { get; } = [];
    public double[]? Inputs { get; private set; }

    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="forward")]
    private static extern ref double Forward(Player p);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="strafe")]
    private static extern ref double Strafe(Player p);

    private static (double X,double Z) Wish(Player p)
    {
        var (s,c) = Math.SinCos(p.Yaw);
        double f = Forward(p), r = Strafe(p);
        double scale = MovementPhysics.WalkSpeed*p.StanceSpeedScale/Math.Max(1,double.Hypot(f,r));
        return ((f*s+r*c)*scale,(f*c-r*s)*scale);
    }

    private static double[] At(Player a, Player b, double seconds, int ms)
    {
        var x = seconds==0 ? BotPoint.At(a) : Separation.Project(a,Gap.World,seconds);
        var y = seconds==0 ? BotPoint.At(b) : Separation.Project(b,Gap.World,seconds);
        return [ms,x.X,x.Z,y.X,y.Z];
    }

    internal void Proposal(Player a, Player b)
    {
        if (Inputs!=null) throw new InvalidDataException("Second forecast");
        var p = Wish(a);
        var q = Wish(b);
        Inputs = [p.X,p.Z,q.X,q.Z];
        for (int ms=0; ms<=150; ms+=10) Held.Add(At(a,b,ms/1000d,ms));
    }

    internal void Update(Player a, Player b, int at, int duration, int cursor, int other)
    {
        if (at < 0 || at>=1500) return;
        var p = Wish(a);
        var q = Wish(b);
        var va = a.WalkVelocity;
        var vb = b.WalkVelocity;
        Moves.Add([at,duration,a.X,a.Z,b.X,b.Z,va.Item1,va.Item2,vb.Item1,vb.Item2,
                   p.X,p.Z,q.X,q.Z,cursor,other]);
        while (Actual.Count<=50 && Actual.Count*30<=at+duration)
        {
            int t=Actual.Count*30;
            if(t<at) throw new InvalidDataException("Missing movement interval");
            Actual.Add(At(a,b,(t-at)/3000d,t/3));
        }
    }
}
