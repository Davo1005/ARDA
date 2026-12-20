// Room driver fragment. In a swapped bank "near" is A8 and "far" is C1/C8.
// Use the same 400 ms approach as the Inkflight and Pinwing checks.
foreach(bool swapped in new[]{false,true})
foreach(bool fitted in new[]{false,true}){
    ArenaBlock[] add=fitted?[End(4,349),End(1,25)]:[];
    WorldDefinition w=swapped||fitted ? Trial(add,swapped) : original;
    string name=(swapped?"exchange":"home")+(fitted?"25":"");
    var series=new Dictionary<string,object>();
    foreach(string seat in new[]{"1","8"})
    foreach(bool reverse in new[]{false,true})
    foreach(bool advance in new[]{false,true})
    foreach(int strafe in new[]{0,-1,1})
    foreach(bool brake in strafe==0?new[]{false}:new[]{false,true}){
        string near=swapped?"a8":"c8",far=(swapped?"c":"a")+seat;
        string pair=reverse?$"{near}/{far}":$"{far}/{near}";
        string move=strafe==0?"hold":(strafe<0?"left":"right")+(brake?"Tap":"");
        string key=$"{pair}/{(advance?"advance":"release")}/{move}";
        var steps=new List<object>();
        for(int t=0;t<=12;t++){
            var room=new GameRoom("side",w,8);
            var clock=Clock(room);clock.Reset();
            var roster=new Dictionary<string,Player>();
            for(int n=0;n<16;n++){
                var guest=room.TryJoin("Seat"+n)!;
                roster.Add(Id(guest),guest);
            }
            var e=roster[near];var f=roster[far];
            var actor=reverse?e:f;var rival=reverse?f:e;
            var ng=new FairPlayGuard(TimeProvider.System);
            var fg=new FairPlayGuard(TimeProvider.System);
            var guard=reverse?ng:fg;
            double ne=Wire(e.Yaw),ff=Wire(f.Yaw);
            void Move(Player p,FairPlayGuard g,double forward,double side,double yaw){
                room.Apply(p,new("input",forward,side,yaw),g);
            }
            Move(e,ng,1,0,ne);Move(f,fg,1,0,ff);
            for(int at=1;at<=8+t;at++){
                if(at==9){
                    Move(e,ng,0,strafe,ne);
                    if(!advance) Move(f,fg,0,0,ff);
                }
                if(at==10&&brake)Move(e,ng,0,0,ne);
                Elapsed(clock)=Stopwatch.Frequency*at/20;
                room.Tick();
                if(at==8)Check(Math.Abs(e.X)<1e-10&&Math.Abs(e.Z+22.275)<1e-8&&e.WallContactSequence==1,"contact");
            }
            Check(w.CanOccupy(e.X,e.Z)&&w.CanOccupy(f.X,f.Z)&&e.Grounded&&f.Grounded,"position");
            double start=actor.Yaw;
            var headings=Enumerable.Range(0,offsets.Length).Select(i=>Heading(actor,rival,i))
                .Concat(Enumerable.Range(-180,361).Select(i=>Wire(start+i*.0024))).Distinct().ToArray();
            var found=new List<double>();
            int reachable=0;
            foreach(var yaw in headings){
                actor.SetInput(0,0,yaw);
                if(!w.PulseReaches(actor,rival))continue;
                reachable++;
                if(Find(room,actor,false)==rival)found.Add(yaw);
            }
            actor.SetInput(0,0,start);
            double centre=Heading(actor,rival,8);
            double chosen=found.Count>0?found[0]:centre;
            Move(actor,guard,0,0,chosen);
            room.Apply(actor,new("pulse",null,null,null),guard);
            var hurt=roster.Values.SingleOrDefault(p=>p.Loadout.Armor!=50||p.Loadout.Hp!=100);
            Check(actor.Loadout.PulseSequence==1 && (hurt==rival)==(found.Count>0),"recipient");
            steps.Add(new{ms=400+t*50,atNear=At(e),atFar=At(f),nearContact=e.WallContactSequence,
                farContact=f.WallContactSequence,count=headings.Length,reachable,found,centre,chosen,
                recipient=hurt==null?null:Id(hurt)});
        }
        series[key]=steps;
    }
    var paths=await Tracks(w);
    variants[name]=new{series,paths,add};
    Console.WriteLine(name+" "+series.Count);
}
File.WriteAllText(args[2],JsonSerializer.Serialize(new{server,original.MapRevision,variants},options));
