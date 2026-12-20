// Private experiment. Keep the same post-contact movement and aim sampling
// as Quillfire. Only the other occupant of the sightline changes.
foreach(bool swap in new[]{false,true}){
    WorldDefinition w=swap?Trial([],true):original;
    string shooter=swap?"a8":"c8", intended=swap?"c8":"a8", third=swap?"c1":"a1";
    var shots=new List<object>();
    foreach(int instant in new[]{550,600,750,900})
    foreach(int side in new[]{-1,1})
    foreach(bool advance in new[]{false,true})
    foreach(string policy in new[]{"standing","back","aside","absent"})
    foreach(bool aimCentre in new[]{true,false}){
        var room=new GameRoom("offset",w,8);
        var clock=Clock(room);clock.Reset();
        var roster=new Dictionary<string,Player>();
        for(int i=0;i<16;i++){
            var player=room.TryJoin("Seat"+i)!;
            roster.Add(Id(player),player);
        }
        var source=roster[shooter];var target=roster[intended];var other=roster[third];
        var sg=new FairPlayGuard(TimeProvider.System);
        var tg=new FairPlayGuard(TimeProvider.System);
        var ag=new FairPlayGuard(TimeProvider.System);
        void Move(Player p,FairPlayGuard g,double forward,int right,double yaw){
            room.Apply(p,new("input",forward,right,yaw),g);
        }
        double sy=Wire(source.Yaw),ty=Wire(target.Yaw),ay=Wire(other.Yaw);
        Move(source,sg,1,0,sy);Move(target,tg,1,0,ty);
        for(int at=1;at<=instant/50;at++){
            if(at==9){
                Move(source,sg,0,side,sy);
                if(!advance)Move(target,tg,0,0,ty);
                if(policy=="back")Move(other,ag,-1,0,ay);
                if(policy=="aside")Move(other,ag,0,-1,ay);
            }
            Elapsed(clock)=Stopwatch.Frequency*at/20;
            room.Tick();
        }
        // Leave() resets a live series. For the occupancy control omit this
        // single body immediately before selection and the corresponding pulse.
        if(policy=="absent") Check(Players(room).Remove(other),"omit");
        var yaw0=source.Yaw;
        var headings=Enumerable.Range(0,offsets.Length).Select(i=>Heading(source,target,i))
            .Concat(Enumerable.Range(-180,361).Select(i=>Wire(yaw0+i*.0024))).Distinct().ToArray();
        var found=new List<double>();
        int reachable=0,diverted=0;
        foreach(double yaw in headings){
            source.SetInput(0,0,yaw);
            if(!w.PulseReaches(source,target))continue;
            reachable++;
            var candidate=Find(room,source,false);
            if(candidate==target)found.Add(yaw);
            if(candidate==other)diverted++;
        }
        double centre=Heading(source,target,8);
        double aimed=aimCentre||found.Count==0?centre:found[0];
        Move(source,sg,0,0,aimed);
        var selected=Find(room,source,false);
        room.Apply(source,new("pulse",null,null,null),sg);
        var damaged=roster.Values.SingleOrDefault(p=>p.Loadout.Armor!=50||p.Loadout.Hp!=100);
        Check(damaged==selected&&source.Loadout.PulseSequence==1,"damage");
        Check(source.WallContactSequence==1&&source.Z==-22.275,"stance");
        shots.Add(new{instant,side,advance,policy,aimCentre,shooter,intended,third,
            from=At(source),to=At(target),interposer=policy=="absent"?null:At(other),other.WallContactSequence,
            centre,aimed,reachable,diverted,found,recipient=damaged==null?null:Id(damaged)});
    }
    variants[swap?"exchange":"home"]=shots;
}
File.WriteAllText(args[2],JsonSerializer.Serialize(new{server,original.MapRevision,variants},options));
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="players")]
static extern ref List<Player> Players(GameRoom room);
