using PrismYard.Server;

// A slow-moving leader may still be turning at the next shared point.
// Test the current inputs only, before knowing the length of this update.
internal static class SlowTurn
{
    internal static bool Warn(string rule,Player a,Player b,BotPoint[] shared,WorldDefinition world,
                              ref double ux,ref double uz)
    {
        if (Approach.Warn("turn",a,b,shared,world,ref ux,ref uz)) return true;
        if (rule=="turn") return false;
        var v=a.WalkVelocity;
        var w=b.WalkVelocity;
        double va=double.Hypot(v.X,v.Z),vb=double.Hypot(w.X,w.Z);
        if (va<.75 || va>=2 || vb<3 || Math.Abs(v.X*w.X+v.Z*w.Z)>.4*va*vb) return false;
        const double diameter=2*Arena.PlayerRadius;
        double x=w.X/vb,z=w.Z/vb,dx=a.X-b.X,dz=a.Z-b.Z;
        double ahead=x*dx+z*dz;
        if (ahead<diameter || ahead>2.5 || Math.Abs(dx*z-dz*x)>diameter) return false;
        var p=Separation.Project(a,world,.100);
        var q=Separation.Project(b,world,.100);
        double gap=p.Distance(q);
        if (gap>=diameter)
        {
            if (rule=="immediate") return false;
            var last=Separation.Project(b,world,.099);
            double rx=(q.X-last.X)*1000,rz=(q.Z-last.Z)*1000;
            double speed=double.Hypot(rx,rz);
            double scale=speed*b.Loadout.MoveScale/(2*MovementPhysics.Braking);
            if (double.Hypot(p.X-q.X-rx*scale,p.Z-q.Z-rz*scale)>=diameter) return false;
        }
        foreach (var cell in shared)
        {
            if (p.Distance(cell)>(rule=="reserve"?diameter+.06:diameter) || q.Distance(cell)>2.5) continue;
            ux=x;
            uz=z;
            return true;
        }
        return false;
    }
}
