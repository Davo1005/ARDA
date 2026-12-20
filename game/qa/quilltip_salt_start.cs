using PrismYard.Server;

internal static class Soon
{
    private static (BotPoint End,double X,double Z) Estimate(Player p,WorldDefinition world)
    {
        var at=Separation.Project(p,world,.100);
        var prev=Separation.Project(p,world,.099);
        return (at,(at.X-prev.X)*1000,(at.Z-prev.Z)*1000);
    }
    internal static bool Closing(Player a,Player b,BotPoint[] shared,WorldDefinition world,
                                 ref double ux,ref double uz)
    {
        var now=BotPoint.At(a).Distance(BotPoint.At(b));
        var av=a.WalkVelocity;
        var bv=b.WalkVelocity;
        if (now<.9 || now>3.2 || double.Hypot(av.X,av.Z)<.75 || double.Hypot(bv.X,bv.Z)<.75)
            return false;
        var (p,x,z)=Estimate(a,world);
        var (q,u,v)=Estimate(b,world);
        double va=double.Hypot(x,z), vb=double.Hypot(u,v);
        if (va<.75 || 2*va>vb || vb<4 || x*u+z*v<.95*va*vb) return false;
        double along=((p.X-q.X)*u+(p.Z-q.Z)*v)/vb;
        double offset=Math.Abs((p.X-q.X)*v-(p.Z-q.Z)*u)/vb;
        if (along<=0 || along>2.5 || offset>.9) return false;
        foreach(var c in shared)
        {
            if(p.Distance(c)>.9 || q.Distance(c)>2.5) continue;
            ux=u/vb;
            uz=v/vb;
            return true;
        }
        return false;
    }
}
