using PrismYard.Server;

// Private approach test. Read the issued steering before this tick moves.
// These projections use copies, never a future steering choice or clock.
internal static class Brake
{
    private static (BotPoint End, double X, double Z) Forecast(Player p, WorldDefinition world)
    {
        var end=Separation.Project(p,world,.100);
        var before=Separation.Project(p,world,.099);
        return (end,(end.X-before.X)*1000,(end.Z-before.Z)*1000);
    }
    internal static double? Check(Phase phase,Player a,Player b,WorldDefinition world,
        BotPoint[] shared,bool urgent,ref int scans)
    {
        double distance=BotPoint.At(a).Distance(BotPoint.At(b));
        if (distance>3.2 || distance<.9) return null;
        ++scans;
        var (p,x,z)=Forecast(a,world);
        var (q,u,v)=Forecast(b,world);
        double va=double.Hypot(x,z),vb=double.Hypot(u,v);
        if (va<2 || vb<2 || Math.Abs(x*u+z*v)>.4*va*vb || double.Hypot(b.WalkVelocity.X,b.WalkVelocity.Z)<2)
            return null;
        double rx=q.X-p.X,rz=q.Z-p.Z,dx=u-x,dz=v-z;
        double t=-(rx*dx+rz*dz)/(dx*dx+dz*dz);
        if (t<=0 || t>.42) return null;
        var pa=new BotPoint(p.X+x*t,p.Z+z*t);
        var pb=new BotPoint(q.X+u*t,q.Z+v*t);
        double gap=pa.Distance(pb);
        if (gap>Arena.PlayerRadius) return null;
        // Where would A1 finish braking after that update?
        double scale=va/(2*MovementPhysics.Braking);
        double lateral=Math.Abs((p.X+x*scale-q.X)*v-(p.Z+z*scale-q.Z)*u)/vb;
        if (urgent && lateral>2*Arena.PlayerRadius+.06) return null;
        foreach (var cell in shared)
        {
            if (pa.Distance(cell)>.4 || pb.Distance(cell)>.4) continue;
            phase.Start(cell,b);
            return gap;
        }
        return null;
    }
}
