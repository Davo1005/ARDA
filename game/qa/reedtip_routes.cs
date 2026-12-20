// Private room trials. Start each arm from the same eight standard 20 Hz
// advances. Only the observation rate after 400 ms changes.
foreach(bool swap in new[]{false,true}){
    WorldDefinition w=swap?Trial([],true):original;
    string shooter=swap?"a8":"c8", intended=swap?"c8":"a8", third=swap?"c1":"a1";
    var series=new List<object>();
    foreach(int hz in new[]{20,60})
    foreach(bool advance in new[]{false,true})
    foreach(int side in new[]{-1,1}){
        var rows=new List<object>();
        for(int tick=0;tick<=hz/2;tick++){
            var room=new GameRoom("overtake",w,8);
            var clock=Clock(room);clock.Reset();
            var roster=new Dictionary<string,Player>();
            for(int i=0;i<16;i++){
                var body=room.TryJoin("Seat"+i)!;
                roster.Add(Id(body),body);
            }
            var c=roster[shooter];var a=roster[intended];var b=roster[third];
            var cg=new FairPlayGuard(TimeProvider.System);
            var ag=new FairPlayGuard(TimeProvider.System);
            var bg=new FairPlayGuard(TimeProvider.System);
            void Move(Player p,FairPlayGuard g,double forward,int right,double yaw){
                room.Apply(p,new("input",forward,right,yaw),g);
            }
            double cy=Wire(c.Yaw),ay=Wire(a.Yaw),by=Wire(b.Yaw);
            Move(c,cg,1,0,cy);Move(a,ag,1,0,ay);
            for(int i=1;i<=8;i++){
                Elapsed(clock)=Stopwatch.Frequency*i/20;
                room.Tick();
            }
            Check(c.WallContactSequence==1&&c.Z==-22.275,"start");
            if(tick>0){
                Move(c,cg,0,side,cy);
                if(!advance)Move(a,ag,0,0,ay);
                Move(b,bg,-1,0,by);
                for(int i=1;i<=tick;i++){
                    Elapsed(clock)=Stopwatch.Frequency*8/20+Stopwatch.Frequency*i/hz;
                    room.Tick();
                }
            }
            double heading=Heading(c,a,8);
            Move(c,cg,0,0,heading);
            var (dx,dz)=Math.SinCos(c.Yaw);
            double Along(Player v)=>(v.X-c.X)*dx+(v.Z-c.Z)*dz;
            double lead=Along(b)-Along(a);
            bool aa=w.PulseReaches(c,a),bb=w.PulseReaches(c,b);
            var eligible=roster.Values.Where(v=>v.Team!=c.Team&&w.PulseReaches(c,v))
                .OrderBy(Along).Select(Id).ToArray();
            string? expected=eligible.FirstOrDefault();
            room.Apply(c,new("pulse",null,null,null),cg);
            var hurt=roster.Values.SingleOrDefault(p=>p.Loadout.Armor!=50||p.Loadout.Hp!=100);
            string? recipient=hurt==null?null:Id(hurt);
            Check(c.Loadout.PulseSequence==1 && expected==recipient,"recipient");
            Check(c.WallContactSequence==1&&a.WallContactSequence==0&&b.WallContactSequence==0,"contacts");
            rows.Add(new{tick,ms=400+tick*1000d/hz,at=At(c),far=At(a),near=At(b),
                heading=c.Yaw,lead,aa,bb,eligible,recipient});
        }
        series.Add(new{hz,side,advance,shooter,intended,third,rows});
    }
    variants[swap?"exchange":"home"]=series;
}
File.WriteAllText(args[2],JsonSerializer.Serialize(new{server,original.MapRevision,variants},options));
