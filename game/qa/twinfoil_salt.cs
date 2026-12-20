using PrismYard.Server;
using System.Text.Json;
using System.Diagnostics;

internal static class Crossing
{
    private static HashSet<int> Reserved(BotRoute route) => route.Cells.Skip(route.Cursor).ToHashSet();

    // A retry after a restored destination has identified a shared route cell.
    // Both actors have steered, but no movement or future inputs are consulted.
    private static double? Threat(Player a,Player b,string rule,BotPoint[] shared)
    {
        var x=b.X-a.X;
        var z=b.Z-a.Z;
        if (x*x+z*z>3.2*3.2) return null;
        var v=a.WalkVelocity;
        var w=b.WalkVelocity;
        double dx=w.X-v.X,dz=w.Z-v.Z;
        double speed2=dx*dx+dz*dz;
        if (speed2<1) return null;
        double t=-(x*dx+z*dz)/speed2;
        if (t<=0 || t>.42) return null;
        var gap=double.Hypot(x+dx*t,z+dz*t);
        if (gap>=2*Arena.PlayerRadius) return null;
        if (rule!="any")
        {
            double va=double.Hypot(v.X,v.Z),vb=double.Hypot(w.X,w.Z);
            if (va<2 || vb<2 || Math.Abs(v.X*w.X+v.Z*w.Z)>.4*va*vb) return null;
        }
        if ((rule=="cell" || rule=="brief"))
        {
            // Both predicted feet must pass within one mesh spacing of the
            // same reserved point. Ignore glancing approaches.
            var pa=new BotPoint(a.X+v.X*t,a.Z+v.Z*t);
            var pb=new BotPoint(b.X+w.X*t,b.Z+w.Z*t);
            if (gap>.4) return null;
            foreach (var cell in shared)
                if (pa.Distance(cell)<=.4 && pb.Distance(cell)<=.4) return gap;
            return null;
        }
        return gap;
    }

    internal static void Run(WorldDefinition world, BotNavigationMesh mesh, string file)
    {
        var all = new List<object>();
        var mode = Environment.GetEnvironmentVariable("TWINFOIL_MODE") ?? "focus";
        bool timing=mode=="time";
        long mask=0;
        if (timing && (OperatingSystem.IsLinux() || OperatingSystem.IsWindows()))
        {
            using var process=Process.GetCurrentProcess();
            long allowed=process.ProcessorAffinity;
            process.ProcessorAffinity=(nint)(allowed & -allowed);
            mask=process.ProcessorAffinity;
        }
        string[] rules=mode=="edge"?["native","cell","brief"]:["native","any","cross","cell","brief"];
        var orders=Schedules.Cases().Where(x=>x.AllySlot>=0);
        if (mode=="edge")
        {
            var clocks=orders.Where(c=>c.AllySlot==5 && c.StartMs==2700).ToArray();
            orders=from ms in Enumerable.Range(2500,301)
                   from c in clocks
                   select c with {StartMs=ms,Group="fine"};
        }
        foreach (var o in orders)
        {
            bool focus=mode!="edge" && o.AllySlot==5 && o.StartMs==2700 && o.BurstMs.Length==0;
            if ((mode=="focus" || timing) && !focus || mode=="pilot" && o.AllySlot!=5) continue;
            for(int repetition=0;repetition<(timing?30:1);++repetition)
            foreach (bool allyFirst in new[] { false,true })
            {
                var results=new List<object>();
                for(int j=0;j<rules.Length;++j)
                {
                    string rule=rules[(j+repetition)%rules.Length];
                    var before=GC.GetAllocatedBytesForCurrentThread();
                    var tick=Stopwatch.GetTimestamp();
                    var a = new Player("Runner",o.Team,slot:o.Slot);
                    var b = new Player("Ally",o.Team,slot:o.AllySlot);
                    a.Respawn(world);
                    b.Respawn(world);
                    var from=BotPoint.At(a);
                    var route=new BotRoute();
                    var other=new BotRoute();
                    var hits=new List<int>();
                    var allyHits=new List<int>();
                    var plans=new List<int>();
                    var allyPlans=new List<int>();
                    var tape=new List<double[]>();
                    var bookings=new List<object>();
                    var gaps=new List<double>();
                    var samples=new Separation();
                    var start=(o.FlipMs+o.GapMs)*3;
                    int elapsed=0, moment=0, restore=0;
                    bool watch=false;
                    BotPoint[] points=[];
                    int allyDone=0;
                    int brake=0, stop=0, resume=0, calls=0;
                    double? forecast=null;
                    void Note(int step)
                    {
                        if (!focus || timing) return;
                        var pa=BotPoint.At(a);
                        var pb=BotPoint.At(b);
                        tape.Add([step,elapsed/3d,pa.X,pa.Z,pb.X,pb.Z,
                            Probe.SpeedX(a),Probe.SpeedZ(a),Probe.SpeedX(b),Probe.SpeedZ(b),
                            a.Yaw,b.Yaw,route.Cursor,other.Cursor,
                            route.Cells.ElementAtOrDefault(route.Cursor),other.Cells.ElementAtOrDefault(other.Cursor)]);
                    }
                    Note(0);
                    for (int i=1;i<=3000;++i)
                    {
                        var now=TimeSpan.FromSeconds(elapsed/3000d);
                        int dt=elapsed>=start && moment<o.BurstMs.Length ? 3*o.BurstMs[moment++] : 50;
                        if (o.Group=="fine" && elapsed<start)
                        {
                            dt=50-elapsed%50;
                            if (elapsed<o.StartMs*3) dt=Math.Min(dt,o.StartMs*3-elapsed);
                        }
                        void Ally()
                        {
                            if (elapsed>=o.StartMs*3 && other.NeedsPlan(now,o.AllyGoal!.Value))
                            {
                                other.Plan(mesh,BotPoint.At(b),o.AllyGoal.Value,Reserved(route),now);
                                allyPlans.Add(i);
                            }
                            other.Steer(b,mesh,now,null);
                        }
                        if (allyFirst) Ally();
                        var goal=elapsed>=o.FlipMs*3 && elapsed<start ? from : o.Goal;
                        if (route.NeedsPlan(now,goal))
                        {
                            var busy=Reserved(other);
                            route.Plan(mesh,BotPoint.At(a),goal,busy,now);
                            plans.Add(i);
                            if (elapsed>=start)
                            {
                                if (restore==0) restore=i;
                                var shared=route.Cells.Where(busy.Contains).ToArray();
                                watch=shared.Length>0 && i>restore;
                                if (watch && (rule=="cell" || rule=="brief")) points=shared.Select(mesh.Point).ToArray();
                                bookings.Add(new {step=i, cells=route.Cells.ToArray(),
                                    allyCells=other.Cells.Skip(other.Cursor).ToArray(), shared});
                            }
                        }
                        route.Steer(a,mesh,now,null);
                        if (!allyFirst) Ally();
                        if (watch && rule!="native" && brake==0)
                        {
                            ++calls;
                            forecast=Threat(a,b,rule,points);
                            if (forecast!=null) { brake=i; stop=elapsed+(rule=="brief"?390:rule=="cell"?510:630); }
                        }
                        if (elapsed<stop) a.SetInput(0,0,a.Yaw);
                        else if (brake!=0 && resume==0) resume=i;
                        bool observe=!timing && (focus || brake!=0 || (mode=="edge" && rule=="native" && elapsed>=start));
                        samples.Ceiling=mode=="edge"?1.45:1.9;
                        if (observe) samples.Observe(a,b,world,i,elapsed,dt,false);
                        int count=a.WallContactSequence, allyCount=b.WallContactSequence;
                        a.Move(dt/3000d,world);
                        b.Move(dt/3000d,world);
                        if(observe) samples.Confirm(a,b);
                        if (!a.Grounded || !b.Grounded || !world.CanOccupy(a.X,a.Z) || !world.CanOccupy(b.X,b.Z))
                            throw new InvalidDataException("Footprint");
                        if (count!=a.WallContactSequence) hits.Add(i);
                        if (allyCount!=b.WallContactSequence) allyHits.Add(i);
                        if (elapsed>=start) gaps.Add(BotPoint.At(a).Distance(BotPoint.At(b)));
                        elapsed+=dt;
                        if(other.Arrived && allyDone==0) allyDone=elapsed;
                        Note(i);
                        if (elapsed>start && route.Arrived && BotPoint.At(a).Distance(o.Goal)<.5)
                        {
                            if (timing)
                            {
                                var span=Stopwatch.GetElapsedTime(tick).Ticks;
                                var bytes=GC.GetAllocatedBytesForCurrentThread()-before;
                                results.Add(new {rule,steps=i,span,bytes,brake,calls});
                                break;
                            }
                            int finish=allyDone;
                            if (focus && finish==0)
                            {
                                // Let the ally complete its trip after A1 stops.
                                var x=BotPoint.At(a);
                                for (int k=1;k<=2000;++k)
                                {
                                    now=TimeSpan.FromSeconds((elapsed+50*(k-1))/3000d);
                                    other.Steer(b,mesh,now,null);
                                    b.Move(1d/60,world);
                                    if (allyCount!=b.WallContactSequence || !b.Grounded ||
                                        !world.CanOccupy(b.X,b.Z) || x.Distance(BotPoint.At(b))<1.2)
                                        throw new InvalidDataException("Check crossing tail");
                                    if (other.Arrived) { finish=elapsed+50*k; break; }
                                }
                                if (finish==0) throw new InvalidDataException("Ally stalled");
                            }
                            results.Add(new {rule,allyDone,finish,steps=i,thirds=elapsed,hits,allyHits,plans,allyPlans,restore,
                               end=BotPoint.At(a),bookings,tape,samples,minGap=gaps.Min(),brake,resume,forecast,calls});
                            break;
                        }
                        if (i==3000) throw new InvalidDataException($"Missed destination {o}");
                    }
                }
                all.Add(new {order=o,allyFirst,results});
            }
        }
        File.WriteAllText(file,JsonSerializer.Serialize(new {world.MapRevision,rows=all,mask},
                             new JsonSerializerOptions(JsonSerializerDefaults.Web)));
    }
}
