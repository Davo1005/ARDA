using System.Text.Json;
using PrismYard.Server;

if (args is not [var publication,var folder]) throw new ArgumentException("Pass PUBLICATION OUTPUT_DIRECTORY");
var serverSha256=RoomDamageReplay.ServerHash(publication);
var world=new WorldCatalog(Path.Combine(publication,"wwwroot")).Get("saffron-tideworks");
using var archive=JsonDocument.Parse(File.ReadAllBytes("game/verification/arda-worlds/loomlight/colour-cases.json"));
var selected=new[]{15,97,98,99,100};
var seed=new StationaryDamageRoom(world,_=>"wayfinder");
var ids=Enumerable.Range(1,8).SelectMany(i=>new[]{$"c{i}",$"a{i}"});
var home=ids.ToDictionary(id=>id,id=>Pose(seed[id],id));
var dx=seed["c5"].X-seed["a7"].X;
var dz=seed["c5"].Z-seed["a7"].Z;
var centre=Math.Atan2(dx,dz);
var reverse=Math.Atan2(-dx,-dz);
var crossX=Math.Cos(centre);
var crossZ=-Math.Sin(centre);
int accepted=0;
var tracks=new List<object>();
foreach (var posture in new[]{"SS","CS"})
for(int phase=0;phase<50;phase++)
{
    var frames=new List<object>();
    for(int tick=-6;tick<=22;tick++)
    {
        int offsetMm=(tick-11)*50+phase;
        if(offsetMm>550)break;
        var all=Prepare(false);
        var a7=Pose(all["a7"],"a7");
        var c5=Pose(all["c5"],"c5");
        var shots=new Dictionary<string,object>();
        if(tick>=0)
        {
            var no5=Prepare(true);
            foreach(var aim in selected)
            {
                var yaw=archive.RootElement.GetProperty("cases").GetProperty($"a7>c5/{posture}/{aim}").GetProperty("yawRadians").GetDouble();
                Shoot("a7","c5",posture,yaw,aim,all,no5);
                // The reversed observer aims at the same physical side of the
                // other player's cylinder. Its local angular correction flips.
                Shoot("c5","a7",posture=="CS"?"SC":"SS",reverse-(yaw-centre),aim,all,no5);
            }
        }
        frames.Add(new {tick,offsetMm=tick<0?(int?)null:offsetMm,a7,c5,shots});

        StationaryDamageRoom Prepare(bool omit)
        {
            var room=new StationaryDamageRoom(world,_=>"wayfinder");
            if(omit)room.OmitBeforeFirstShot("a5");
            Walk(room["a7"],posture=="CS");
            Walk(room["c5"],false);
            return room;
        }
        void Walk(Player p,bool low)
        {
            var start=BotPoint.At(p);
            var angle=p.Yaw;
            // Change the starting point by up to 49 mm. Keep the acceleration,
            // speed and timestep of the original Skiff crossing.
            var startMetres=.7-phase/1000d;
            p.MoveByDevice(centre-Math.PI/2,startMetres,world);
            var effort=low?1:.5;
            p.SetMovementInput(effort*(crossX*Math.Sin(angle)+crossZ*Math.Cos(angle)),
                               effort*(crossX*Math.Cos(angle)-crossZ*Math.Sin(angle)),angle,low,false);
            for(int t=-6;t<tick;t++) p.Move(1d/60,world);
            double shift=tick<0?-startMetres+Math.Pow(tick+6,2)/240:offsetMm/1000d;
            if(!p.Grounded || p.Crouching!=low || p.WallContactSequence!=0 || !world.CanOccupy(p.X,p.Z) ||
               Math.Abs(p.X-start.X-crossX*shift)>1e-8 || Math.Abs(p.Z-start.Z-crossZ*shift)>1e-8)
                throw new InvalidDataException($"Wrong movement at {phase}/{tick}");
        }
        void Shoot(string from,string to,string stance,double yaw,int aim,
                   StationaryDamageRoom full,StationaryDamageRoom without)
        {
            var p=full[from];
            var q=full[to];
            var victim=full.FireAt(p,yaw,stance[0]=='C');
            var withoutA5=without.FireAt(without[from],yaw,stance[0]=='C');
            accepted+=2;
            var (u,v)=Math.SinCos(yaw);
            if(!Arena.TryTargetDistance(p,q,u,v,out var distance,out var along))
                throw new InvalidDataException("Missed target cylinder");
            var hit=world.TracePulse(p.X,p.TorsoY,p.Z,u,v,(q.TorsoY-p.TorsoY)/along,distance);
            var pulse=world.PulseReaches(p,q);
            if(pulse!=!hit.HasValue || pulse!=world.PulseReaches(without[from],without[to]))
                throw new InvalidDataException("Geometry and direct pulse differ");
            string? Expected(StationaryDamageRoom room,bool omit)=>ids.Where(id=>id[0]==to[0] && (!omit||id!="a5"))
                .Where(id=>world.PulseReaches(room[from],room[id]))
                .MinBy(id=>(room[id].X-p.X)*u+(room[id].Z-p.Z)*v);
            if(victim!=Expected(full,false) || withoutA5!=Expected(without,true))
                throw new InvalidDataException("Unexpected damage recipient");
            int? block=null;
            if(hit is {} clipped)
            {
                var x=p.X+u*clipped.Distance;
                var z=p.Z+v*clipped.Distance;
                foreach(int k in new[]{19,20})
                {
                    var b=world.Blocks[k];
                    if(Math.Abs(x-b.X)<=b.W/2+1e-7 && Math.Abs(z-b.Z)<=b.D/2+1e-7 && clipped.Y<=b.H+1e-7)
                        block=k;
                }
                block??=-1;
            }
            var key=$"{from}>{to}/{stance}/{aim}";
            shots.Add(key,new {yaw,victim,withoutA5,pulse,distance,block,stop=hit?.Distance});
        }
    }
    tracks.Add(new {posture,phase,frames});
}
if(accepted!=44040)throw new InvalidDataException("Incorrect count");
static object Pose(Player p,string id)=>new {
    id,p.Team,p.X,p.Y,p.Z,p.Yaw,modelId=p.Model,p.Crouching,p.IsMoving,p.TorsoY,p.Grounded,
    p.SpawnSequence,p.WallContactSequence,p.Loadout.ActiveSlot,pulseSequence=p.Loadout.PulseSequence
};
Directory.CreateDirectory(folder);
var report=new {world.MapRevision,serverSha256,accepted,crossX,crossZ,home,tracks};
File.WriteAllText(Path.Combine(folder,"native.json"),JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"{world.MapRevision}: {accepted} accepted shots.");
