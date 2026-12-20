// Stand or crouch at the signed feet. No motion step is taken between
// changing stance and sampling the occupied room.
using System.Text.Json;
using PrismYard.Server;

if(args is not [var publication,var dir,var phase])throw new ArgumentException("publication, ledgers, phase");
var serverSha256=RoomDamageReplay.ServerHash(publication);
var world=new WorldCatalog(Path.Combine(publication,"wwwroot")).Get("salt-archive");
using var source=JsonDocument.Parse(File.ReadAllBytes(Path.Combine(dir,phase+"-poses.json")));
var header=source.RootElement;
if(header.GetProperty("mapRevision").GetString()!=world.MapRevision||
   header.GetProperty("serverSha256").GetString()!=serverSha256)throw new InvalidDataException("Wrong build");
var samples=header.GetProperty("policies").GetProperty("contact").GetProperty("samples");
var rows=new List<object>();
foreach(var model in new[]{"fitter","wayfinder","signal"})
for(int tick=10;tick<=16;tick++){
    StationaryDamageRoom Stage(bool omit){
        var r=new StationaryDamageRoom(world,_=>model);
        foreach(string id in new[]{"a2","c5"}){
            var p=r[id];
            for(int i=1;i<=tick;i++){
                var q=samples[i].GetProperty("commands").GetProperty(id);
                p.SetInput(q.GetProperty("forward").GetDouble(),q.GetProperty("strafe").GetDouble(),q.GetProperty("yaw").GetDouble());
                p.Move(1d/60,world);
            }
        }
        foreach(var s in samples[tick].GetProperty("players").EnumerateObject()){
            var p=r[s.Name];
            if(p.X!=s.Value.GetProperty("x").GetDouble()||p.Z!=s.Value.GetProperty("z").GetDouble()||
               p.Y!=s.Value.GetProperty("y").GetDouble()||p.Yaw!=s.Value.GetProperty("yaw").GetDouble())throw new InvalidDataException("Changed feet");
        }
        if(omit)r.OmitBeforeFirstShot("c2");
        return r;
    }
    var live=Stage(false);
    var control=Stage(true);
    StationaryDamageRoom Duel(string target){
        var d=Stage(false);
        foreach(var s in samples[tick].GetProperty("players").EnumerateObject())
            if(s.Name!="a2"&&s.Name!=target)d.OmitBeforeFirstShot(s.Name);
        return d;
    }
    var aimed=Duel("c5");
    var direct=Duel("c2");
    foreach(var stance in new[]{"SSS","SSC","SCS","SCC","CSS","CSC","CCS","CCC"}){
        bool Low(string id)=>stance[id switch{"a2"=>0,"c2"=>1,"c5"=>2,_=>throw new ArgumentException(id)}]=='C';
        foreach(var id in new[]{"a2","c2","c5"}){
            live[id].SetMovementInput(0,0,live[id].Yaw,Low(id),false);
            if(id!="c2")control[id].SetMovementInput(0,0,control[id].Yaw,Low(id),false);
        }
        foreach(var (origin,aim) in new[]{("a2","c5"),("c5","a2"),("a2","c2"),("c2","a2")}){
            var a=live[origin];
            var q=live[aim];
            var yaw=Math.Atan2(q.X-a.X,q.Z-a.Z);
            var (dx,dz)=Math.SinCos(yaw);
            var candidates=new Dictionary<string,object>();
            var expected=new List<(double along,string who)>();
            foreach(var name in Enumerable.Range(1,8).Select(i=>(a.Team=="cyan"?"a":"c")+i)){
                var t=live[name];
                if(!Arena.TryTargetDistance(a,t,dx,dz,out var entry,out var along))continue;
                double side=(t.X-a.X)*dz-(t.Z-a.Z)*dx;
                var slope=(t.TorsoY-a.TorsoY)/along;
                var hit=world.TracePulse(a.X,a.TorsoY,a.Z,dx,dz,slope,entry);
                if(!hit.HasValue)expected.Add((along,name));
                int? solid=null;
                if(hit.HasValue){
                    for(int j=0;j<world.Blocks.Count;j++)
                        if(Arena.PulseBlockEntry(a.X,a.Z,dx,dz,entry,world.Blocks[j]) is {} at&&Math.Abs(at-hit.Value.Distance)<1e-7){solid=j;break;}
                }
                candidates[name]=new {along,side,entry,slope,contact=hit,solid};
            }
            string? Predict(bool remove)=>expected.Where(v=>!remove||v.who!="c2").OrderBy(v=>v.along).Select(v=>v.who).FirstOrDefault();
            var recipient=live.FireAt(a,yaw,Low(origin));
            var repeat=origin!="c2"&&aim!="c2";
            var withoutC2=repeat?control.FireAt(control[origin],yaw,Low(origin)):null;
            if(recipient!=Predict(false)||repeat&&withoutC2!=Predict(true))throw new InvalidDataException("Geometry and damage differ");
            var pair=repeat?aimed:direct;
            pair[aim].SetMovementInput(0,0,pair[aim].Yaw,Low(aim),false);
            var duel=pair.FireAt(pair[origin],yaw,Low(origin));
            if(duel!=(expected.Any(e=>e.who==aim)?aim:null))throw new InvalidDataException("Unexpected duel result");
            rows.Add(new{model,tick,stance,origin,aim,yaw,candidates,recipient,repeat,withoutC2,duel});
        }
    }
}
var result=new {serverSha256,world.MapRevision,stanceOrder=new[]{"a2","c2","c5"},rows};
File.WriteAllText(Path.Combine(dir,phase+"-impact.json"),JsonSerializer.Serialize(result,new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"Accepted {rows.Count} full-room shots and {rows.Count/2} omission controls.");
