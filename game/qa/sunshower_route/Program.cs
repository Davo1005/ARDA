using System.Text.Json;
using PrismYard.Server;

if(args.Length!=2) throw new ArgumentException("Pass publication and output folder.");
var server = RoomDamageReplay.ServerHash(args[0]);
var world = new WorldCatalog(Path.Combine(args[0],"wwwroot")).Get("rain-gardens");
const string archive="game/verification/arda-worlds/afterrain/native/";
using var damage=JsonDocument.Parse(File.ReadAllBytes(archive+"damage.json"));
using var controls=JsonDocument.Parse(File.ReadAllBytes(archive+"after-pulses.json"));
var prior=controls.RootElement;
var headings=damage.RootElement.GetProperty("aims");
int[] selected=[15,16,99,100,101,102,103,104,105,108];
var seats=Enumerable.Range(1,8).SelectMany(i=>new[]{$"c{i}",$"a{i}"}).ToArray();
var seed=new StationaryDamageRoom(world,_=>"wayfinder");
var centre=Math.Atan2(seed["c6"].X-seed["a7"].X,seed["c6"].Z-seed["a7"].Z);
var crossX=Math.Cos(centre);
var crossZ=-Math.Sin(centre);
var b=world.Blocks[17];
var west=b.X-b.W/2;
var north=b.Z+b.D/2;
var series=new Dictionary<string,object>();
var frozen=new List<object>();
int accepted=0;
foreach (var model in new[]{"wayfinder","fitter"})
foreach (var stance in new[]{"SS","SC","CS","CC"})
{
    var sourceLow=stance[0]=='C';
    var targetLow=stance[1]=='C';
    // Calibrate static controls independently before replaying live movement.
    foreach(var delta in new[]{-550,-220,0,220,550})
    {
        var room=new StationaryDamageRoom(world,_=>model);
        var p=room["a7"]; var q=room["c6"];
        q.SetMovementInput(0,0,q.Yaw,targetLow,false);
        if(delta!=0)p.MoveByDevice(centre+Math.CopySign(Math.PI/2,delta),Math.Abs(delta)*.001,world);
        var hits=Enumerable.Range(0,109).Where(i=>Fire(room,i,sourceLow).Pulse).ToArray();
        var matches=prior.GetProperty("checks").EnumerateArray().Where(r=>
            r.GetProperty("s").GetString()=="a7"&&r.GetProperty("st").GetString()==stance&&
            r.GetProperty("model").GetString()==model&&r.GetProperty("delta").GetInt32()==delta).ToArray();
        if(matches.Length>0 && !matches.Single().GetProperty("yes").EnumerateArray().Select(v=>v.GetInt32()).SequenceEqual(hits))
            throw new InvalidDataException("Static recipient changed.");
        if(delta==0 && !hits.SequenceEqual(selected))throw new InvalidDataException("Origin changed.");
        frozen.Add(new {model,stance,delta,hits,matchedArchive=matches.Length==1});
    }
    foreach (var both in new[]{false,true})
    {
        var frames=new List<object>();
        var first=selected.ToDictionary(i=>i,i=>(int?)null);
        for(int tick=-6;tick<=22;tick++)
        {
            // Replay to an identical position in a fresh populated room. The
            // independent aim probes cannot disturb the next movement sample.
            var room = new StationaryDamageRoom(world,_=>model);
            var p=room["a7"]; var q=room["c6"];
            Walk(p,sourceLow,true);
            Walk(q,targetLow,both);
            var source=Pose(p,"a7");
            var target=Pose(q,"c6");
            var shots=new Dictionary<int,Trial>();
            if(tick>=0)foreach(var i in selected)
            {
                var trial=Fire(room,i,sourceLow);
                if (trial.Pulse) first[i]??=tick;
                if (tick==11)
                {
                    var control=prior.GetProperty("rows").GetProperty($"a7>c6/{stance}/{model}/{i}/0");
                    if (!trial.Pulse || Math.Abs(control.GetProperty("source").GetProperty("yaw").GetDouble()-trial.Yaw)>1e-10 ||
                        Math.Abs(control.GetProperty("gapMm").GetDouble()-trial.GapMm)>1e-5)
                        throw new InvalidDataException("Motion missed reference point.");
                }
                shots.Add(i,trial);
            }
            frames.Add(new {tick,offsetMm=tick>=0?(tick-11)*50:(int?)null,source,target,shots});

            void Walk(Player actor,bool low,bool moving)
            {
                var start=BotPoint.At(actor);
                var angle=actor.Yaw;
                if(moving)actor.MoveByDevice(centre-Math.PI/2,.7,world);
                var effort=moving?(low?1:.5):0;
                actor.SetMovementInput(effort*(crossX*Math.Sin(angle)+crossZ*Math.Cos(angle)),
                    effort*(crossX*Math.Cos(angle)-crossZ*Math.Sin(angle)),angle,low,false);
                for(int t=-6;t<tick;t++) actor.Move(1d/60,world);
                var shift=moving?(tick>=0?(tick-11)*.05:-.7+Math.Pow(tick+6,2)/240):0;
                if(!actor.Grounded || actor.Crouching!=low || actor.WallContactSequence!=0 || !world.CanOccupy(actor.X,actor.Z)
                   || Math.Abs(actor.X-start.X-crossX*shift)>1e-8 || Math.Abs(actor.Z-start.Z-crossZ*shift)>1e-8)
                    throw new InvalidDataException($"Invalid walk at {tick}.");
            }
        }
        var policy=both?"both":"solo";
        series.Add($"{model}/{stance}/{policy}",new {first,frames});
    }
}

Trial Fire(StationaryDamageRoom room,int i,bool low)
{
    var source=room["a7"];var target=room["c6"];
    var dx=target.X-source.X;var dz=target.Z-source.Z;
    var range=double.Hypot(dx,dz);
    var offset=headings[i].GetProperty("metres").GetDouble();
    var legacy=headings[i].GetProperty("sweep").GetString()=="legacy";
    var yaw=Math.Atan2(dx,dz)+(legacy?Math.Atan2(offset,range):Math.Asin(offset/range));
    var victim=room.FireAt(source,yaw,low);
    accepted++;
    var (u,v)=Math.SinCos(yaw);
    var gap=1000*(source.Z+(west-source.X)*v/u-north);
    if(victim is not (null or "c6") || (victim=="c6")!=world.PulseReaches(source,target))
        throw new InvalidDataException("Unexpected damage recipient.");
    return new(yaw,victim!=null,Math.Round(gap,6));
}
static object Pose(Player p,string id)=>new {
    id,p.Team,p.X,p.Y,p.Z,p.Yaw,modelId=p.Model,p.Crouching,p.IsMoving,p.TorsoY,p.Grounded,
    p.SpawnSequence,p.WallContactSequence,activeSlot=p.Loadout.ActiveSlot,pulseSequence=0
};
var output=new {
    world.MapRevision,serverSha256=server,accepted,selected,west,north,crossX,crossZ,
    seats=seats.ToDictionary(k=>k,k=>Pose(seed[k],k)),frozen,series
};
Directory.CreateDirectory(args[1]);
File.WriteAllText(Path.Combine(args[1],"native.json"),JsonSerializer.Serialize(output,new JsonSerializerOptions(JsonSerializerDefaults.Web))+"\n");
Console.WriteLine($"{world.MapRevision} {series.Count} walks, {accepted} shots.");
record Trial(double Yaw,bool Pulse,double GapMm);
