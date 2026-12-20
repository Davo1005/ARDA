using System.Text.Json;
using PrismYard.Server;
using System.Runtime.CompilerServices;

if (args is not [var publication, var output, var staticOutput]) throw new ArgumentException("Expected PUBLICATION MOTION_JSON STATIC_JSON");
var server = RoomDamageReplay.ServerHash(publication);
var world = new WorldCatalog(Path.Combine(publication,"wwwroot")).Get("cinder-library");
using var archive = JsonDocument.Parse(File.ReadAllBytes("game/verification/arda-worlds/errata/edges.json"));
var headings = archive.RootElement.GetProperty("aims");
int[] selected = [13,14,15,94];
var seats = Enumerable.Range(1,8).SelectMany(i => new[] { $"c{i}", $"a{i}" });
var seed = new StationaryDamageRoom(world, _ => "wayfinder");
var centre = Math.Atan2(seed["c5"].X-seed["a7"].X,seed["c5"].Z-seed["a7"].Z);
var crossX = Math.Cos(centre);
var crossZ = -Math.Sin(centre);
var cfg = new JsonSerializerOptions(JsonSerializerDefaults.Web);
double Heading(Player p, Player q, int index)
{
    var dx = q.X-p.X;
    var dz = q.Z-p.Z;
    double range = double.Hypot(dx,dz);
    var aim = headings[index];
    var offset = aim.GetProperty("offset").GetDouble();
    return Math.Atan2(dx,dz) + (aim.GetProperty("chord").GetBoolean()
        ? Math.Asin(offset/range) : Math.Atan2(offset,range));
}

// Loomlight used each damaging Errata heading, three rigs and a duel for
// fully obscured witnesses, and seven sets of negative controls.
var root = archive.RootElement;
var hits = root.GetProperty("editions").GetProperty("after").GetProperty("denseHits");
var indices = root.GetProperty("masks").GetProperty("after").GetProperty("dense").GetProperty("360");
var atlas = root.GetProperty("maskAtlas");
var trials = new List<object>();
int received = 0;
void Trial(string id, bool candidate, bool focus)
{
    var fields = id.Split('/');
    string sh = fields[0][..2], aim = fields[0][3..], stance = fields[1];
    foreach (var model in focus ? new[]{"wayfinder","fitter","signal"} : new[]{"wayfinder"})
    foreach (var fixture in focus ? new[]{"occupied","duel"} : new[]{"occupied"})
    {
        var room = new GameRoom("library",world,8);
        var roster = seats.ToDictionary(k=>k,k=>room.TryJoin(k,k==sh || k==aim ? model : "wayfinder")!);
        var p = roster[sh];
        var q = roster[aim];
        if (fixture == "duel") Access.Players(room).RemoveAll(v=>v!=p && v!=q);
        var yaw = Heading(p,q,int.Parse(fields[2]));
        p.SetMovementInput(0,0,yaw,stance[0]=='C',false);
        q.SetMovementInput(0,0,q.Yaw,stance[1]=='C',false);
        int Health(Player v) => v.Loadout.Hp + v.Loadout.Armor;
        var prior = roster.Values.ToDictionary(v=>v,Health);
        int counter = p.Loadout.PulseSequence;
        room.Apply(p,new ClientCommand("pulse",null,null,null));
        if (p.Loadout.PulseSequence!=counter+1) throw new InvalidDataException("Unaccepted stationary shot");
        var hurt = roster.Values.SingleOrDefault(v=>Health(v)!=prior[v]);
        string? actualRecipient = hurt?.Name;
        int damage = hurt==null ? 0 : prior[hurt]-Health(hurt);
        if (actualRecipient != (candidate ? aim : null))
            throw new InvalidDataException($"Changed hit {id} {model} {fixture}");
        if (hurt!=null) received++;
        trials.Add(new {id,fixture,model,actualRecipient,damage,yaw});
    }
}
foreach (var id in hits.EnumerateObject())
{
    var mask = indices.GetProperty(id.Name).EnumerateObject().Single().Value.GetInt32();
    Trial(id.Name,true,atlas[mask].GetProperty("visible").GetInt32()==0);
}
foreach (var pair in new[] {"c5>a7","a6>c8","c8>a6","a6>c7","c7>a6","c1>a1","a1>c1"})
foreach (var aim in new[] {2,8,14,16})
foreach (var stance in new[] {"SS","CS"})
    Trial($"{pair}/{stance}/{aim}",false,pair=="c5>a7");
if (received!=540 || trials.Count!=636) throw new InvalidDataException("Changed Loomlight stationary controls.");
var stationary = new {
    revision=world.MapRevision,serverSha256=server,
    poses=seats.ToDictionary(k=>k,k=>new { seed[k].X,seed[k].Y,seed[k].Z,seed[k].Yaw }), trials
};
File.WriteAllText(staticOutput,JsonSerializer.Serialize(stationary,cfg));

var frames = new List<object>();
int accepted = 0;
foreach (var stance in new[] { "SS", "CS", "SC", "CC" })
for (int tick = -6; tick <= 22; tick++)
{
    var room = new StationaryDamageRoom(world, _ => "wayfinder");
    var p = room["a7"];
    var q = room["c5"];
    Walk(p, stance[0]=='C');
    Walk(q, stance[1]=='C');
    var source = Pose(p,"a7");
    var target = Pose(q,"c5");
    var shots = new Dictionary<int,object>();
    if (tick >= 0)
    foreach (var aim in selected)
    {
        var yaw = Heading(p,q,aim);
        var victim = room.FireAt(p,yaw,stance[0]=='C');
        var pulse = world.PulseReaches(p,q);
        if (tick == 11 && (victim == "c5") != hits.TryGetProperty($"a7>c5/{stance}/{aim}",out _))
            throw new InvalidDataException($"Origin damage changed for {stance}/{aim}");
        // Trace only up to the target cylinder. A farther wall cannot affect the shot.
        var (ux,uz) = Math.SinCos(yaw);
        if (!Arena.TryTargetDistance(p,q,ux,uz,out var entry,out var along))
            throw new InvalidDataException("Signed aim no longer crosses C5.");
        var hit = world.TracePulse(p.X,p.TorsoY,p.Z,ux,uz,(q.TorsoY-p.TorsoY)/along,entry);
        if (pulse != !hit.HasValue || (victim=="c5") != pulse || victim is not (null or "c5"))
            throw new InvalidDataException("Damage, direct pulse and finite trace diverged.");
        object? stop = null;
        if (hit is { } h)
        {
            double x = p.X+ux*h.Distance, z = p.Z+uz*h.Distance;
            var blocks = world.Blocks.Select((b,i)=>(b,i)).Where(t=>
                Math.Abs(x-t.b.X)<=t.b.W/2+1e-7 && Math.Abs(z-t.b.Z)<=t.b.D/2+1e-7 &&
                (Math.Abs(Math.Abs(x-t.b.X)-t.b.W/2)<1e-7 || Math.Abs(Math.Abs(z-t.b.Z)-t.b.D/2)<1e-7))
                .Select(t=>t.i).ToArray();
            stop = new { x,h.Y,z,blocks };
        }
        accepted++;
        shots.Add(aim,new { yaw,victim,pulse,stop });
    }
    frames.Add(new { stance,tick,source,target,shots });

    void Walk(Player actor, bool low)
    {
        var start = BotPoint.At(actor);
        var angle = actor.Yaw;
        // Integrate six real acceleration ticks before the measured 3 m/s pass.
        actor.MoveByDevice(centre-Math.PI/2,.7,world);
        var effort = low ? 1 : .5;
        actor.SetMovementInput(effort*(crossX*Math.Sin(angle)+crossZ*Math.Cos(angle)),
            effort*(crossX*Math.Cos(angle)-crossZ*Math.Sin(angle)),angle,low,false);
        for (int t=-6; t<tick; t++) actor.Move(1d/60,world);
        var shift = tick>=0 ? (tick-11)*.05 : -.7+Math.Pow(tick+6,2)/240;
        if (!actor.Grounded || actor.Crouching!=low || actor.WallContactSequence!=0 || !world.CanOccupy(actor.X,actor.Z)
            || Math.Abs(actor.X-start.X-crossX*shift)>1e-8 || Math.Abs(actor.Z-start.Z-crossZ*shift)>1e-8)
            throw new InvalidDataException($"Invalid walk at {tick}, {actor.Team}, ({actor.X}, {actor.Z}).");
    }
}
static object Pose(Player p,string id) => new {
    id,p.Team,p.X,p.Y,p.Z,p.Yaw,modelId=p.Model,p.Crouching,p.IsMoving,p.TorsoY,p.Grounded,
    p.SpawnSequence,p.WallContactSequence,activeSlot=p.Loadout.ActiveSlot,pulseSequence=0
};
var data = new {
    world.MapRevision, serverSha256=server, accepted, selected, crossX, crossZ,
    seats=seats.ToDictionary(k=>k,k=>Pose(seed[k],k)),frames
};
File.WriteAllText(output,JsonSerializer.Serialize(data,new JsonSerializerOptions(JsonSerializerDefaults.Web))+"\n");
Console.WriteLine($"{world.MapRevision} {frames.Count} frames, {accepted} accepted shots.");

internal static class Access
{
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="players")]
    internal static extern ref List<Player> Players(GameRoom room);
}
