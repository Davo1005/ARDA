using PrismYard.Server;

// A1 is still moving slowly and almost parallel to A6. The issued
// inputs can show its turn before the velocities themselves do.
internal static class Direction
{
    internal static bool Crossing(Player a,Player b,BotPoint[] shared,WorldDefinition world,
                                  ref double ux,ref double uz)
    {
        var v=a.WalkVelocity;
        var w=b.WalkVelocity;
        double va=double.Hypot(v.X,v.Z),vb=double.Hypot(w.X,w.Z);
        if (va<.75 || va>=2 || vb<.8*MovementPhysics.WalkSpeed || v.X*w.X+v.Z*w.Z<.4*va*vb)
            return false;
        double x=w.X/vb,z=w.Z/vb,dx=a.X-b.X,dz=a.Z-b.Z;
        double ahead=dx*x+dz*z;
        const double gap=2*Arena.PlayerRadius;
        if (ahead<gap || ahead>2.5 || Math.Abs(dx*z-dz*x)>gap) return false;
        var p=Separation.Project(a,world,.100);
        var q=Separation.Project(b,world,.100);
        if (p.Distance(q)>gap) return false;
        var u=Separation.Project(a,world,.099);
        var r=Separation.Project(b,world,.099);
        double ax=p.X-u.X,az=p.Z-u.Z,bx=q.X-r.X,bz=q.Z-r.Z;
        double ma=double.Hypot(ax,az),mb=double.Hypot(bx,bz);
        if (ma<.002 || mb<=ma || Math.Abs(ax*bx+az*bz)>.4*ma*mb) return false;
        foreach(var cell in shared)
        {
            if (p.Distance(cell)>1.2*gap || q.Distance(cell)>2.5) continue;
            ux=x;
            uz=z;
            return true;
        }
        return false;
    }
}
