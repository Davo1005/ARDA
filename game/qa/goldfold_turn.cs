using System.Reflection;
using System.Text.Json;
using PrismYard.Server;

var game=args[0];
var folder=args[1];
await GlazeReturn.Write(game,Path.Combine(folder,"returns.json"));
File.WriteAllText(Path.Combine(folder,"corner.json"),JsonSerializer.Serialize(Goldfold.Trials,new JsonSerializerOptions(JsonSerializerDefaults.Web)));

// Observe the original QA walker. No production assembly or controller is replaced.
internal static class Goldfold
{
    internal static List<object> Trials=new();
    static readonly List<(double speed,double yaw)> tape=new();
    static bool armed;
    static Action<BotPoint,BotPoint>? observe;
    static readonly BotPoint Hall=new(-3.5,1);
    static readonly BotPoint Gate=new(-15.05,11.6);
    internal static void Arm(){tape.Clear();armed=true;}
    internal static void Step(Player body,BotPoint from,BotPoint stop,double left){
        if(armed)tape.Add((Math.Min(1,left),body.Yaw));
        observe?.Invoke(from,stop);
    }
    internal static void Run(WorldDefinition world,BotNavigationMesh nav,Player reference,string team,bool crouch){
        armed=false;
        var initial=BotPoint.At(reference);
        var field=BindingFlags.Instance|BindingFlags.NonPublic;
        var forward=typeof(Player).GetField("forward",field)!;
        var strafe=typeof(Player).GetField("strafe",field)!;
        void Check(bool ok,string err){if(!ok)throw new Exception(err);}
        Player Replay(){
            var body=new Player("Kiln return",team);
            body.Respawn(world);
            foreach(var (speed,yaw) in tape){
                body.SetMovementInput(speed,0,yaw,crouch,false);
                body.Move(1d/60,world);
            }
            Check(BotPoint.At(body)==initial && body.Yaw==reference.Yaw &&
                body.WallContactSequence==reference.WallContactSequence && body.Crouching==crouch,"Prefix replay");
            return body;
        }

        // Both steering rates start at the same feet with the original approach velocity.
        // The unmodified policy always issues standing input. Force crouch separately.
        foreach(int rate in new[]{60,20}){
            if(rate==60){
                Drive("script",rate,crouch);
                Drive("split",rate,crouch);
            }
            Drive("steer",rate,false);
            if(crouch)Drive("forced",rate,true);
        }

        void Drive(string policy,int rate,bool low){
            var p=Replay();
            foreach(bool reverse in new[]{false,true}){
                if(reverse && policy=="split")break;
                var goal=reverse?initial:Hall;
                var origin=BotPoint.At(p);
                var baseline=p.WallContactSequence;
                var tick=0;
                var contactTicks=0;
                var frames=new List<object>();
                var plans=new List<object>();
                object? first=null;
                object? twoStep=null;
                double min=double.MaxValue;
                void Record(BotPoint from,BotPoint? target,int cursor=-1){
                    tick++;
                    var to=BotPoint.At(p);
                    Check(p.Grounded&&world.CanOccupy(p.X,p.Z)&&p.Crouching==low,"Invalid player state");
                    bool contact=Arena.TouchesWall(p.X,p.Z,world,1e-9,p.Y);
                    var nearby=to.Distance(Gate)<1.4 || to.Distance(new(-13.55,11.6))<1.4;
                    var dx=Math.Max(0,Math.Abs(-14.3-p.X)-.75);
                    var dz=Math.Max(0,Math.Abs(11.05-p.Z)-.55);
                    if(nearby)min=Math.Min(min,Math.Sqrt(dx*dx+dz*dz));
                    if(contact)contactTicks++;
                    if(nearby||contact||p.WallContactSequence>baseline&&first is null){
                        var frame=new{tick,from,to,target,p.Yaw,cursor,contact,sequence=p.WallContactSequence-baseline};
                        frames.Add(frame);
                        if(p.WallContactSequence>baseline && first is null)first=frame;
                    }
                }
                if(policy is "script" or "split"){
                    var walker=new PublishedRouteWalker(world,nav,p,crouch);
                    observe=(from,stop)=>Record(from,stop);
                    if(policy=="script")walker.Walk(goal,approach:true);
                    else {
                        // Counterfactual for this scripted leg only. Stop clear of the jamb
                        // before asking for lateral motion. Keep the original cells and destination.
                        foreach(int cell in nav.Plan(origin,goal,new HashSet<int>())){
                            var raw=nav.Point(cell);
                            var here=BotPoint.At(p);
                            if(raw.Distance(new(-14.8,11.6))<1e-6){
                                var corner=new BotPoint(here.X,Gate.Z+.006);
                                var target=new BotPoint(raw.X,corner.Z);
                                bool direct=nav.CanWalk(here,target);
                                Check(nav.CanWalk(here,corner)&&nav.CanWalk(corner,target),"Unverified split");
                                walker.Walk(corner);
                                var turn=BotPoint.At(p);
                                walker.Walk(target);
                                twoStep=new{here,raw,corner,target,direct,turn,end=BotPoint.At(p)};
                            }
                            else walker.Walk(CoalclayTurn.ClearanceTarget(world,nav,here,raw));
                        }
                        walker.Walk(goal);
                        Check(twoStep!=null,"Missed scripted target");
                    }
                    observe=null;
                    Check(tick==walker.Ticks,"Scripted step log");
                    plans.AddRange(walker.Replans);
                } else {
                    var route=new BotRoute();
                    for(int i=0;i<rate*120;i++){
                        var now=TimeSpan.FromSeconds(i/(double)rate);
                        var prior=BotPoint.At(p);
                        if(i%(rate*2/5)==0&&route.NeedsPlan(now,goal)){
                            route.Plan(nav,prior,goal,new HashSet<int>(),now);
                            plans.Add(new{tick=i+1,start=prior,firstSix=route.Cells.Take(6).Select(nav.Point).ToArray()});
                        }
                        route.Steer(p,nav,now,null);
                        Check(!p.Crouching,"Shipped standing policy changed");
                        if(low)p.SetMovementInput((double)forward.GetValue(p)!,(double)strafe.GetValue(p)!,p.Yaw,true,false);
                        BotPoint? point=route.Arrived||route.Cells.Count==0?null:nav.Point(route.Cells[route.Cursor]);
                        p.Move(1d/rate,world);
                        Record(prior,point,route.Cursor);
                        if(route.Arrived)break;
                    }
                    Check(route.Arrived,"Steering timed out");
                }
                var end=BotPoint.At(p);
                var error=end.Distance(goal);
                Check(error<(policy is "script" or "split" ? .0021 : .5),"Arrival error");
                Trials.Add(new{team,crouchPrefix=crouch,policy,rate,crouched=low,reverse,tapeTicks=tape.Count,origin,goal,end,error,
                    tick,contacts=p.WallContactSequence-baseline,contactTicks,first,plans,twoStep,nearest=min==double.MaxValue?(double?)null:min,frames});
            }
        }
    }
}
