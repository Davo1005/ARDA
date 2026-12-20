using System.Text.Json;
using PrismYard.Server;

// Keep the server's full roster and aim rules. The candidate visuals are
// added in memory to the JS scene only, never to a server package.
if (args is not [var publication, var output]) throw new ArgumentException("Expected PUBLICATION OUTPUT_JSON");
var map = new WorldCatalog(Path.Combine(publication,"wwwroot")).Get("saffron-tideworks");
var source = "game/verification/arda-worlds/loomlight/";
using var reference = JsonDocument.Parse(File.ReadAllBytes(source+"colour-cases.json"));
using var negatives = JsonDocument.Parse(File.ReadAllBytes(source+"saffron-controls.json"));
using var depth = JsonDocument.Parse(File.ReadAllBytes(source+"saffron-depth.json"));
var aims = depth.RootElement.GetProperty("aims");
var hits = reference.RootElement.GetProperty("cases");
var blocked = negatives.RootElement.GetProperty("all44BlockedA4ToC3");
var trials = new List<object>();
var seats = Enumerable.Range(1,8).SelectMany(i=>new[]{$"c{i}",$"a{i}"});
foreach (var key in hits.EnumerateObject().Select(p=>p.Name).Concat(blocked.EnumerateArray().Select(p=>p.GetString()!)))
{
    var fields = key.Split('/');
    var angle = aims[int.Parse(fields[2])];
    var room = new GameRoom("ferrules",map,8);
    var roster = seats.ToDictionary(k=>k,k=>room.TryJoin(k,"wayfinder")!);
    var p = roster[fields[0][..2]];
    var q = roster[fields[0][3..]];
    foreach (var player in roster.Values)
    {
        var origin = depth.RootElement.GetProperty("poses").GetProperty(player.Name);
        if (player.X!=origin.GetProperty("x").GetDouble() || player.Z!=origin.GetProperty("z").GetDouble())
            throw new InvalidDataException($"Changed seat {player.Name}");
    }
    var dx = q.X-p.X;
    var dz = q.Z-p.Z;
    var offset = angle.GetProperty("offset").GetDouble();
    var range = double.Hypot(dx,dz);
    var yaw = Math.Atan2(dx,dz)+(angle.GetProperty("chord").GetBoolean()
        ? Math.Asin(offset/range) : Math.Atan2(offset,range));
    var expected = hits.TryGetProperty(key,out var saved);
    if (expected)
    {
        var old = saved.GetProperty("yawRadians").GetDouble();
        if (Math.Abs(old-yaw)>1e-12) throw new InvalidDataException(key);
        yaw = old;
    }
    p.SetMovementInput(0,0,yaw,fields[1][0]=='C',false);
    q.SetMovementInput(0,0,q.Yaw,fields[1][1]=='C',false);
    int Total(Player player)=>player.Loadout.Hp+player.Loadout.Armor;
    var before = roster.Values.ToDictionary(v=>v,Total);
    var seq = p.Loadout.PulseSequence;
    room.Apply(p,new ClientCommand("pulse",null,null,null));
    var hurt = roster.Values.SingleOrDefault(v=>Total(v)!=before[v]);
    var damage = hurt==null?0:before[hurt]-Total(hurt);
    if (p.Loadout.PulseSequence!=seq+1 || hurt!=(expected?q:null)
        || expected && saved.GetProperty("damageInRecordedShot").GetInt32()!=damage)
        throw new InvalidDataException(key);
    trials.Add(new {id=key,actualRecipient=hurt?.Name,damage,yaw});
}
var sample = new {revision=map.MapRevision,poses=depth.RootElement.GetProperty("poses"),trials};
File.WriteAllBytes(output,JsonSerializer.SerializeToUtf8Bytes(sample));
Console.WriteLine($"{trials.Count} signed stationary controls passed.");
