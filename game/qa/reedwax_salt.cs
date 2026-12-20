using PrismYard.Server;

// Read-only explanation pass, separate from both timing captures.
// Match the actual early-warning decision at every invocation.
internal sealed class Miss
{
    public List<object> Journal { get; }=[];
    private static (BotPoint End,double X,double Z) Probe(Player p,WorldDefinition world)
    {
        var end=Separation.Project(p,world,.100);
        var prior=Separation.Project(p,world,.099);
        return (end,(end.X-prior.X)*1000,(end.Z-prior.Z)*1000);
    }

    public void Read(int step,int elapsed,Player a,Player b,WorldDefinition world,
                     BotPoint[] shared,double? forecast)
    {
        double distance=BotPoint.At(a).Distance(BotPoint.At(b));
        if (distance>3.2 || distance<.9)
        {
            if (forecast!=null) throw new InvalidDataException("Unexpected distance trigger");
            return;
        }
        var (p,x,z)=Probe(a,world);
        var (q,u,v)=Probe(b,world);
        double va=double.Hypot(x,z),vb=double.Hypot(u,v),now=double.Hypot(b.WalkVelocity.X,b.WalkVelocity.Z);
        double rx=q.X-p.X,rz=q.Z-p.Z,dx=u-x,dz=v-z;
        double t=dx*dx+dz*dz>0?-(rx*dx+rz*dz)/(dx*dx+dz*dz):0;
        var pa=new BotPoint(p.X+x*t,p.Z+z*t);
        var pb=new BotPoint(q.X+u*t,q.Z+v*t);
        double dot=Math.Abs(x*u+z*v);
        double gap=pa.Distance(pb);
        double reach=shared.Min(c=>Math.Max(pa.Distance(c),pb.Distance(c)));
        string reason=va<2 || vb<2 || now<2 ? "speed" :
                      dot>.4*va*vb ? "angle" :
                      t<=0 || t>.42 ? "time" :
                      gap>Arena.PlayerRadius ? "gap" : reach>.4 ? "cell" : "accepted";
        if ((reason=="accepted")!=(forecast!=null) || (forecast!=null && gap!=forecast))
            throw new InvalidDataException("Diagnostic decision diverged");
        Journal.Add(new {step,elapsed,distance,p,q,va,vb,now,dot,t,pa,pb,gap,reach,reason});
    }
}
