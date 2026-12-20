using System.Text.Json;
using PrismYard.Server;

if (args is not [var publication, var output]) throw new ArgumentException("Expected PUBLICATION OUTPUT_JSON");
var server = RoomDamageReplay.ServerHash(publication);
var world = new WorldCatalog(Path.Combine(publication,"wwwroot")).Get("saffron-tideworks");
using var archive = JsonDocument.Parse(File.ReadAllBytes("game/verification/arda-worlds/loomlight/colour-cases.json"));
var headings = archive.RootElement.GetProperty("cases");
int[] selected = [15,97,98,99,100];
var seats = Enumerable.Range(1,8).SelectMany(i => new[] { $"c{i}", $"a{i}" });
var seed = new StationaryDamageRoom(world, _ => "wayfinder");
var centre = Math.Atan2(seed["c5"].X-seed["a7"].X,seed["c5"].Z-seed["a7"].Z);
var crossX = Math.Cos(centre);
var crossZ = -Math.Sin(centre);
var frames = new List<object>();
int accepted = 0;
foreach (var stance in new[] { "SS", "CS" })
for (int tick = -6; tick <= 22; tick++)
{
    var room = new StationaryDamageRoom(world, _ => "wayfinder");
    var p = room["a7"];
    var q = room["c5"];
    Walk(p, stance[0]=='C');
    Walk(q, false);
    var source = Pose(p,"a7");
    var target = Pose(q,"c5");
    var shots = new Dictionary<int,object>();
    if (tick >= 0)
    foreach (var aim in selected)
    {
        var signed = headings.GetProperty($"a7>c5/{stance}/{aim}");
        var yaw = signed.GetProperty("yawRadians").GetDouble();
        var victim = room.FireAt(p,yaw,stance[0]=='C');
        var pulse = world.PulseReaches(p,q);
        if (tick == 11 && victim != signed.GetProperty("actualRecipient").GetString())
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
