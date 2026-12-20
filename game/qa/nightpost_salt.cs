using PrismYard.Server;

// Predict the distance between stopping points after one possible 100 ms
// update. Use current velocities only. No upcoming input or clock is read.
internal static class Entry
{
    internal static bool Warn(string rule, Player a, Player b, BotPoint[] shared,
                              WorldDefinition world, ref double ux, ref double uz)
    {
        if (rule!="soon" && Risk(rule,a,b,shared,ref ux,ref uz)) return true;
        return rule!="lean" && Soon.Closing(a,b,shared,world,ref ux,ref uz);
    }

    private static bool Risk(string rule,Player a,Player b,BotPoint[] shared,
                             ref double ux,ref double uz)
    {
        var v=a.WalkVelocity;
        var w=b.WalkVelocity;
        double va=double.Hypot(v.X,v.Z),vb=double.Hypot(w.X,w.Z);
        if (va<.75 || vb<4 || va>=vb || v.X*w.X+v.Z*w.Z<.95*va*vb) return false;
        double dx=a.X-b.X,dz=a.Z-b.Z,x=w.X/vb,z=w.Z/vb;
        double along=dx*x+dz*z, side=Math.Abs(dx*z-dz*x);
        const double diameter=2*Arena.PlayerRadius;
        if (along<diameter || along>2.5 || side>diameter) return false;
        const double horizon=.100;
        double ta=(horizon+va/(2*MovementPhysics.Braking))*a.Loadout.MoveScale;
        double tb=(horizon+vb/(2*MovementPhysics.Braking))*b.Loadout.MoveScale;
        double rx=dx+ta*v.X-tb*w.X,rz=dz+ta*v.Z-tb*w.Z;
        if ((rule=="along"?rx*x+rz*z:double.Hypot(rx,rz))>diameter) return false;
        foreach(var cell in shared)
        {
            if (BotPoint.At(a).Distance(cell)>.9 || BotPoint.At(b).Distance(cell)>2.5) continue;
            ux=x;
            uz=z;
            return true;
        }
        return false;
    }
}
