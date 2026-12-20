// Inserted into the scratch room harness before writing its observations.
// Poll outstanding orders at the physics clock; the route still controls
// its own 400 ms minimum planning interval.
var ordersTest = new List<object>();
var scenarios=new List<(string name,int lifetime,int gap)> {
    ("uninterrupted",0,0),("reverseOnly",400,0),("reverseOnly",800,0),
    ("reaffirmOnly",800,0),("fromRest",800,0)
};
foreach(var lifetime in new[]{200,350,400,450,600,750,800,850,1000,1200})
foreach(var gap in new[]{50,200,350,400,450,600,800,1200})
    scenarios.Add(("both",lifetime,gap));

foreach(bool enabled in new[]{false,true})
foreach(int hz in new[]{20,60})
foreach(string gaze in new[]{"free","east","west","northEast"})
foreach(var (name,lifetime,gap) in scenarios){
    BotRoute.Enabled=enabled;
    BotRoute.Corrections=BotRoute.Sweeps=0;
    var mover=new Player("Return","amber",slot:0);
    mover.Respawn(world);
    var from=BotPoint.At(mover);
    BotPoint first=new(30.5,-2.85);
    var route=new BotRoute();
    var initial=name=="fromRest"?from:first;
    var target=initial;
    double? yaw=gaze switch{"west"=>-Math.PI/2,"east"=>Math.PI/2,"northEast"=>Math.PI/4,_=>null};
    var requested=new List<int>();
    var plans=new List<int>();
    var adjusted=new List<int>();
    var hits=new List<int>();
    var orderEnds=(lifetime+gap)*hz/1000;
    var cells=new HashSet<int>();
    var frames=new List<object>();
    BotPoint? planned=null;
    int t=0;
    for(;t<75*hz;t++){
        bool request=t==0;
        if(lifetime>0&&t==lifetime*hz/1000){
            target=name is "fromRest" or "reaffirmOnly"?first:from;
            request=true;
        }
        if(gap>0&&t==orderEnds){target=first;request=true;}
        if(request)requested.Add(t);
        var now=TimeSpan.FromSeconds((double)t/hz);
        if(route.NeedsPlan(now,target)){
            route.Plan(mesh,BotPoint.At(mover),target,cells,now);
            planned=target;
            plans.Add(t);
        }
        var before=BotRoute.Corrections;
        var contact=mover.WallContactSequence;
        route.Steer(mover,mesh,now,yaw);
        if(BotRoute.Corrections!=before){
            if(planned!=target||hits.Count==0)throw new InvalidOperationException("Stale or anticipatory correction");
            adjusted.Add(t+1);
        }
        mover.Move(1d/hz,world);
        if(!mover.Grounded||!world.CanOccupy(mover.X,mover.Z))throw new InvalidOperationException("Illegal footing");
        if(mover.WallContactSequence!=contact)hits.Add(t+1);
        if(gaze=="east"&&(name=="uninterrupted"||name=="both"&&lifetime==400&&gap==400))
            frames.Add(new{tick=t+1,mover.X,mover.Z,mover.Yaw,route.Cursor,mover.WallContactSequence});
        if(t>=orderEnds&&planned==target&&route.Arrived&&BotPoint.At(mover).Distance(target)<.5)break;
    }
    ordersTest.Add(new{enabled,hz,gaze,name,lifetime,gap,requested,plans,adjusted,hits,
        BotRoute.Sweeps,frames,arrived=t<hz*75,ticks=t+1,target,feet=BotPoint.At(mover)});
}
