using PrismYard.Server;

internal static class Approach
{
    internal static bool Warn(string rule, Player a, Player b, BotPoint[] shared,
                              WorldDefinition world, ref double ux, ref double uz)
    {
        if (Entry.Warn("along",a,b,shared,world,ref ux,ref uz)) return true;
        if (rule=="along") return false;

        var v=a.WalkVelocity;
        var w=b.WalkVelocity;
        double va=double.Hypot(v.X,v.Z),vb=double.Hypot(w.X,w.Z);
        if (va<.75 || vb<4 || va>=vb) return false;
        double cosine=(v.X*w.X+v.Z*w.Z)/(va*vb);
        if (cosine<(rule=="radial"?.95:rule=="turn"?.90:0)) return false;
        double dx=a.X-b.X,dz=a.Z-b.Z,x=w.X/vb,z=w.Z/vb;
        const double gap=2*Arena.PlayerRadius;
        double ahead=dx*x+dz*z;
        if (ahead<=0 || ahead>2.5 || Math.Abs(dx*z-dz*x)>gap || double.Hypot(dx,dz)<gap) return false;
        if (rule!="radial" && ahead<gap) return false;
        double delay=.100;
        double atRest=ahead+cosine*va*(delay+va/(2*MovementPhysics.Braking))*a.Loadout.MoveScale
                            -vb*(delay+vb/(2*MovementPhysics.Braking))*b.Loadout.MoveScale;
        if (atRest>gap) return false;
        foreach (var cell in shared)
        {
            if (BotPoint.At(a).Distance(cell)>gap || BotPoint.At(b).Distance(cell)>2.5) continue;
            if (rule!="radial")
            {
                // Intervene only if the current inputs bring the two paths
                // into alignment within one maximum server update.
                var p=Separation.Project(a,world,delay);
                var q=Separation.Project(b,world,delay);
                if (p.Distance(q)>=gap) return false;
                var u=Separation.Project(a,world,.099);
                var r=Separation.Project(b,world,.099);
                double ax=p.X-u.X,az=p.Z-u.Z,bx=q.X-r.X,bz=q.Z-r.Z;
                double ma=double.Hypot(ax,az),mb=double.Hypot(bx,bz);
                if (ma<.00075 || ma>=mb || ax*bx+az*bz<.95*ma*mb) return false;
                if ((p.X-q.X)*bx+(p.Z-q.Z)*bz<=0) return false;
            }
            ux=x;
            uz=z;
            return true;
        }
        return false;
    }

    private static double[] State(BotPoint a,BotPoint b,double vx,double vz,double wx,double wz,BotPoint[] shared)
    {
        double va=double.Hypot(vx,vz),vb=double.Hypot(wx,wz);
        if (va==0 || vb==0 || shared.Length==0) return [];
        var cell=shared.MinBy(c=>a.Distance(c));
        double x=wx/vb,z=wz/vb,dx=a.X-b.X,dz=a.Z-b.Z;
        double lead=dx*x+dz*z,side=Math.Abs(dx*z-dz*x),cos=(vx*wx+vz*wz)/(va*vb);
        double f=lead+cos*va*(.1+va/120)-vb*(.1+vb/120);
        return [a.X,a.Z,b.X,b.Z,vx,vz,wx,wz,va,vb,cos,lead,side,f,cell.X,cell.Z,a.Distance(cell),b.Distance(cell)];
    }

    internal static object Read(Player a, Player b, BotPoint[] shared, WorldDefinition world, int step,int elapsed)
    {
        var v=a.WalkVelocity;
        var w=b.WalkVelocity;
        var p=Separation.Project(a,world,.100);
        var q=Separation.Project(b,world,.100);
        var u=Separation.Project(a,world,.099);
        var r=Separation.Project(b,world,.099);
        return new {step,elapsed,
            current=State(BotPoint.At(a),BotPoint.At(b),v.X,v.Z,w.X,w.Z,shared),
            projected=State(p,q,(p.X-u.X)*1000,(p.Z-u.Z)*1000,(q.X-r.X)*1000,(q.Z-r.Z)*1000,shared)};
    }
}
