// Inserted into a scratch copy of nutfall_routes.cs by gatefoil_routes.py.
// Compare path shape as well as arrival time. Record actual steering changes
// separately from the 0.4 m navigation grid.
async Task<object> Tracks(WorldDefinition w){
    var nav=await BotNavigationMesh.Load(w);
    var paths=new Dictionary<string,object>();
    foreach(string side in new[]{"cyan","amber"})for(int i=0;i<8;i++)
    foreach(var goal in new[]{new BotPoint(-3.5,-.625),new BotPoint(-3.5,.625),new BotPoint(48.75,-5.05)}){
        var p=new Player("Rider",side,slot:i);p.Respawn(w);
        var route=new BotRoute();
        var stream=new MemoryStream();
        using var writer=new BinaryWriter(stream);
        int entered=0,plans=0,tick=0;
        var grid=new List<BotPoint>();
        var turns=new List<object>();
        for(;tick<2400;tick++){
            var now=TimeSpan.FromSeconds(tick/60d);
            if(route.NeedsPlan(now,goal)){
                route.Plan(nav,BotPoint.At(p),goal,new HashSet<int>(),now);
                plans++;
                grid.AddRange(route.Cells.Select(nav.Point));
            }
            var previous=route.Cursor;
            route.Steer(p,nav,now,null);
            if(tick==0||previous!=route.Cursor){
                var aim=route.Cursor<route.Cells.Count?nav.Point(route.Cells[route.Cursor]):(BotPoint?)null;
                turns.Add(new{tick=tick+1,feet=BotPoint.At(p),route.Cursor,aim,p.Yaw});
            }
            p.Move(1d/60,w);
            writer.Write(p.X);writer.Write(p.Y);writer.Write(p.Z);writer.Write(p.Yaw);
            if(entered==0&&Math.Abs(p.Y-1.1)<1e-7)entered=tick+1;
            if(route.Arrived)break;
        }
        var label=goal.X>0?"door":goal.Z<0?"a":"b";
        paths[Id(p)+"/"+label]=new{ticks=tick+1,plans,entered,p.WallContactSequence,route.Arrived,
            error=BotPoint.At(p).Distance(goal),sha256=Convert.ToHexStringLower(SHA256.HashData(stream.ToArray())),grid,turns};
    }
    return paths;
}
