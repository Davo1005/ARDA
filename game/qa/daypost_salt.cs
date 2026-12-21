using PrismYard.Server;

// Both players approach a shared cell in parallel at different speeds.
internal static class Headway
{
    internal static bool Warn(string rule,Player a,Player b,BotPoint[] shared,WorldDefinition world,
                                  ref double ux,ref double uz)
    {
        var v=a.WalkVelocity;
        var w=b.WalkVelocity;
        double va=double.Hypot(v.X,v.Z),vb=double.Hypot(w.X,w.Z);
        if (va<.75 || va>=2 || vb<.8*MovementPhysics.WalkSpeed || v.X*w.X+v.Z*w.Z<.95*va*vb)
            return false;
        double x=w.X/vb,z=w.Z/vb,dx=a.X-b.X,dz=a.Z-b.Z;
        double ahead=dx*x+dz*z;
        const double gap=2*Arena.PlayerRadius;
        if (ahead<gap || ahead>2.5 || Math.Abs(dx*z-dz*x)>gap) return false;
        var p=Separation.Project(a,world,.100);
        var q=Separation.Project(b,world,.100);

        var u=Separation.Project(a,world,.099);
        var r=Separation.Project(b,world,.099);
        double ax=p.X-u.X,az=p.Z-u.Z,bx=q.X-r.X,bz=q.Z-r.Z;
        double ma=double.Hypot(ax,az),mb=double.Hypot(bx,bz);
        if (ma<.00075 || mb<=ma || ax*bx+az*bz<.95*ma*mb) return false;
        // Infer terminal velocity from the last millisecond. Both actors
        // have unit movement scale in the walking fixture.
        if (rule=="edge")
        {
            if (p.Distance(q)>gap+.06) return false;
        }
        else
        {
            double sa=1e6*ma/(2*MovementPhysics.Braking);
            double sb=1e6*mb/(2*MovementPhysics.Braking);
            if (double.Hypot(p.X-q.X+ax*sa-bx*sb,p.Z-q.Z+az*sa-bz*sb)>gap) return false;
        }
        const double walk=MovementPhysics.WalkSpeed;
        foreach(var cell in shared)
        {
            if (p.Distance(cell)>gap+walk*walk/(2*MovementPhysics.Braking) || q.Distance(cell)>2.5) continue;
            ux=x;
            uz=z;
            return true;
        }
        return false;
    }
}
