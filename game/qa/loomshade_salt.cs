using PrismYard.Server;

// One independent watch per visit. This class only reads current player state.
internal sealed class Phase
{
    private BotPoint cell;
    private double ux,uz;
    public List<double[]> Decisions { get; }=[];
    public void Start(BotPoint origin,Player b)
    {
        var w=b.WalkVelocity;
        var scale=double.Hypot(w.X,w.Z);
        ux=w.X/scale;
        uz=w.Z/scale;
        cell=origin;
    }
    // Test immediate release under the already-issued steering input.
    // Re-evaluate prefixes independently. Never advance either real player.
    private static double Project(Player a,Player b,WorldDefinition world)
    {
        double minimum=BotPoint.At(a).Distance(BotPoint.At(b));
        for (int j=1;j<=42;++j)
        {
            double seconds=j*.010;
            var pa=Separation.Project(a,world,seconds);
            var pb=Separation.Project(b,world,seconds);
            minimum=Math.Min(minimum,pa.Distance(pb));
        }
        return minimum;
    }
    public int Probes { get; private set; }

    public bool Hold(string rule,Player a,Player b,WorldDefinition world,int elapsed,
                     int start,int step,bool trace)
    {
        double progress=(b.X-cell.X)*ux+(b.Z-cell.Z)*uz;
        double speed=b.WalkVelocity.X*ux+b.WalkVelocity.Z*uz;
        double minimum=-1;
        bool hold;
        if (rule=="cell") hold=elapsed-start<510;
        else if (elapsed-start>=1800) hold=false;
        else if (rule=="occupied") hold=progress<Arena.PlayerRadius;
        else if (elapsed-start<300) hold=true;
        else
        {
            ++Probes;
            minimum=Project(a,b,world);
            // The two actors can close at most 60 mm from the nearest
            // 10 ms sample in this flat, walking-only exercise.
            hold=minimum<2*Arena.PlayerRadius+.010*MovementPhysics.WalkSpeed;
        }
        if(trace) Decisions.Add([step,elapsed/3d,progress,speed,hold?1:0,minimum]);
        return hold;
    }
}
