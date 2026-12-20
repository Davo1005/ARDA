using PrismYard.Server;

// Behind a slower teammate, yield using only current foot positions, speeds
// and the shared path. Both players must be moving in the same direction.
internal sealed class CatchUp
{
    public int Brake {get;private set;}
    public int Start {get;private set;}
    public int Resume {get;private set;}
    public int Tests {get;private set;}
    public int Stationary {get;private set;}
    private double ux,uz;
    public List<double[]> Journal {get;}=[];

    private bool Closing(Player a,Player b,BotPoint[] shared)
    {
        ++Tests;
        var v=a.WalkVelocity;
        var w=b.WalkVelocity;
        double va=double.Hypot(v.X,v.Z), vb=double.Hypot(w.X,w.Z);
        if (va<.75 || vb<.75) { ++Stationary; return false; }
        if (va>2 || vb<4 || v.X*w.X+v.Z*w.Z<.95*va*vb) return false;
        double dx=a.X-b.X,dz=a.Z-b.Z;
        ux=w.X/vb;
        uz=w.Z/vb;
        double along=dx*ux+dz*uz;
        if (along<2*Arena.PlayerRadius || along>2.5 ||
            Math.Abs(dx*uz-dz*ux)>2*Arena.PlayerRadius) return false;
        foreach(var cell in shared)
            if (BotPoint.At(a).Distance(cell)<=.9 && BotPoint.At(b).Distance(cell)<=2.5)
                return true;
        return false;
    }

    public void Update(string rule,Player a,Player b,BotPoint[] shared,WorldDefinition world,
                       int step,int elapsed,Phase phase,bool trace)
    {
        if (Brake==0 && Closing(a,b,shared)) { Brake=step; Start=elapsed; }
        if (Brake==0 || Resume!=0) return;
        double offset=Math.Abs((a.X-b.X)*uz-(a.Z-b.Z)*ux);
        bool hold=rule switch {
            "fixed" => elapsed-Start<750,
            "project" => phase.Hold(rule,a,b,world,elapsed,Start,step,false),
            _ => elapsed-Start<1800 && offset<2*Arena.PlayerRadius+.06
        };
        if (trace)
        {
            var v=a.WalkVelocity;
            var w=b.WalkVelocity;
            Journal.Add([step,elapsed/3d,double.Hypot(v.X,v.Z),double.Hypot(w.X,w.Z),offset,hold?1:0]);
        }
        if (hold) b.SetInput(0,0,b.Yaw);
        else Resume=step;
    }
}
