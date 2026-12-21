using PrismYard.Server;

// Private trial. Measure the distance still to cover along the line
// from the waiting player to the next shared point.
internal static class Passage
{
    internal static bool Hold(Player a,Player b,BotPoint[] shared,int elapsed)
    {
        if (elapsed>=3000) return false;
        foreach (var cell in shared)
        {
            double x=cell.X-b.X,z=cell.Z-b.Z,range=double.Hypot(x,z);
            if (range<.9 || range>2.5) continue;
            double remaining=((cell.X-a.X)*x+(cell.Z-a.Z)*z)/range;
            if (remaining>BotRoute.ArrivalRadius) return true;
        }
        return false;
    }

    // Test entry separately when current headings are still turning.
    internal static bool Entry(Player a,Player b,BotPoint[] shared,WorldDefinition world,
                               ref double ux,ref double uz)
    {
        var v=a.WalkVelocity;
        var w=b.WalkVelocity;
        double va=double.Hypot(v.X,v.Z),vb=double.Hypot(w.X,w.Z);
        if (va<.75 || va>=2 || vb<4 || v.X*w.X+v.Z*w.Z>=.95*va*vb) return false;
        double x=w.X/vb,z=w.Z/vb,dx=a.X-b.X,dz=a.Z-b.Z;
        const double gap=2*Arena.PlayerRadius;
        if (dx*x+dz*z<gap || Math.Abs(dx*z-dz*x)>gap) return false;
        var p=Separation.Project(a,world,.1);
        var q=Separation.Project(b,world,.1);
        foreach (var cell in shared)
        {
            if (p.Distance(cell)<=gap+.3 || p.Distance(cell)>gap+Arena.PlayerRadius || q.Distance(cell)>2.5) continue;
            var u=Separation.Project(a,world,.099);
            var r=Separation.Project(b,world,.099);
            double ax=(p.X-u.X)*1000,az=(p.Z-u.Z)*1000,bx=(q.X-r.X)*1000,bz=(q.Z-r.Z)*1000;
            double ma=double.Hypot(ax,az),mb=double.Hypot(bx,bz);
            if (ma<.75 || mb<=ma || ax*bx+az*bz<.95*ma*mb) continue;
            double sa=ma/(2*MovementPhysics.Braking),sb=mb/(2*MovementPhysics.Braking);
            if (double.Hypot(p.X-q.X+ax*sa-bx*sb,p.Z-q.Z+az*sa-bz*sb)>gap) continue;
            ux=x;
            uz=z;
            return true;
        }
        return false;
    }
}
