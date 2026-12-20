using PrismYard.Server;
using System.Text.Json;
using System.Security.Cryptography;

if (args.Length is < 2 or > 3) throw new ArgumentException("Pass the publication, output file and optional damage receipt.");
var package = Path.GetFullPath(args[0]);
var serverSha256 = RoomDamageReplay.ServerHash(package);
var world = new WorldCatalog(Path.Combine(package,"wwwroot")).Get("rain-gardens");
var mesh = await BotNavigationMesh.Load(world);
var archive = File.ReadAllBytes(args.Length == 3 ? args[2] : "game/verification/arda-worlds/rainfold/native/damage.json");
using var audit = JsonDocument.Parse(archive);
var ledger = audit.RootElement.GetProperty("after");
// Rebuilding the same map on another machine can change the assembly hash.
if (ledger.GetProperty("mapRevision").GetString()!=world.MapRevision)
    throw new InvalidDataException("Use the map revision matching the damage receipt.");
var headings = audit.RootElement.GetProperty("aims").EnumerateArray().ToArray();
var expected = new Dictionary<string,string>();
foreach (var hit in ledger.GetProperty("damage").EnumerateArray())
{
    var p = hit.GetProperty("pose");
    var shooter = p.GetProperty("shooter").GetString();
    var target = p.GetProperty("target").GetString();
    var model = p.GetProperty("shooterModel").GetString();
    if (!hit.GetProperty("fixture").GetString()!.StartsWith("uniform")) continue;
    var stance = (p.GetProperty("shooterCrouched").GetBoolean()?"C":"S")+(p.GetProperty("targetCrouched").GetBoolean()?"C":"S");
    foreach (var i in hit.GetProperty("aimIndices").EnumerateArray())
        expected.Add($"{shooter}>{target}/{stance}/{model}/{i.GetInt32()}/0",hit.GetProperty("victim").GetString()!);
}
var seats = Enumerable.Range(1,8).SelectMany(i=>new[]{$"a{i}",$"c{i}"}).ToArray();
var setup = new StationaryDamageRoom(world,_=>"wayfinder");
var rows = new Dictionary<string,object>();
var checks = new List<object>();
foreach (var (s,t,block) in new[]{("a6","c4",16),("c4","a6",16),("a7","c6",17)})
foreach (var model in new[]{"wayfinder","fitter"})
foreach (var st in new[]{"SS","SC","CS","CC"})
foreach (int delta in new[]{0,-550,-220,220,550})
{
    if (delta!=0 && (model!="wayfinder" || s=="c4")) continue;
    var full = Room(false,false);
    var omit = Room(true,false);
    var duel = Room(false,true);
    var p=full[s]; var q=full[t];
    var dx=q.X-p.X; var dz=q.Z-p.Z;
    var range=double.Hypot(dx,dz);
    var centre=Math.Atan2(dx,dz);
    var yes=new List<int>();
    for (int i=0;i<headings.Length;i++)
    {
        var offset=headings[i].GetProperty("metres").GetDouble();
        var legacy=headings[i].GetProperty("sweep").GetString()=="legacy";
        var yaw=centre+(legacy?Math.Atan2(offset,range):Math.Asin(offset/range));
        string key=$"{s}>{t}/{st}/{model}/{i}/{delta}";
        string? Fire(StationaryDamageRoom room) => room.FireAt(room[s],yaw,st[0]=='C');
        var victim=Fire(full); var noA3Victim=Fire(omit); var duelVictim=Fire(duel);
        if (delta==0 && victim!=expected.GetValueOrDefault(key))
            throw new InvalidDataException($"Rainfold damage mismatch {key}");
        if (victim!=noA3Victim || victim!=duelVictim || (victim!=null && victim!=t))
            throw new InvalidDataException($"Unexpected occupant changed hit {key}");
        if (victim!=null) yes.Add(i);
        var (u,v)=Math.SinCos(yaw);
        bool within=Arena.TryTargetDistance(p,q,u,v,out var entry,out var along);
        var slope=(q.TorsoY-p.TorsoY)/along;
        var hit=world.TracePulse(p.X,p.TorsoY,p.Z,u,v,slope,within?entry:range);
        if ((within && hit==null)!=(victim!=null)) throw new InvalidDataException("Trace mismatch "+key);
        if (delta!=0 && i!=(s=="a6"?35:101)) continue;
        if (delta==0 && victim==null && i is not (8 or 15 or 16 or 17 or 36 or 98 or 106)) continue;
        var obstacle=world.Blocks[block];
        var sign=block==16?1:-1;
        double x=obstacle.X+sign*obstacle.W/2, z=obstacle.Z-sign*obstacle.D/2;
        var gapMm=1000*sign*(z-(p.Z+(x-p.X)*v/u));
        var ally=full["a3"];
        rows.Add(key,new {
            source=Pose(p,s),target=Pose(q,t),block,gapMm=Round(gapMm),victim,noA3Victim,duelVictim,
            offsetMm=1000*offset,legacy,within,entry=within?entry:(double?)null,along,slope,
            targetOffsetMm=Round(1000*(dx*v-dz*u)),
            allyOffsetMm=Round(1000*((ally.X-p.X)*v-(ally.Z-p.Z)*u)),stop=hit?.Distance
        });
    }
    checks.Add(new {s,t,model,st,delta,yes});
    StationaryDamageRoom Room(bool noA3,bool isolated)
    {
        var room=new StationaryDamageRoom(world,_=>model);
        if (noA3) room.OmitBeforeFirstShot("a3");
        if (isolated) foreach(var seat in seats) if(seat!=s && seat!=t) room.OmitBeforeFirstShot(seat);
        var shooter=room[s]; var target=room[t];
        if (delta!=0)
        {
            var angle=Math.Atan2(target.X-shooter.X,target.Z-shooter.Z);
            var ox=shooter.X;var oz=shooter.Z;
            shooter.MoveByDevice(angle+Math.CopySign(Math.PI/2,delta),Math.Abs(delta)*.001,world);
            if (Math.Abs(shooter.X-ox-.001*delta*Math.Cos(angle))>1e-7 ||
                Math.Abs(shooter.Z-oz+.001*delta*Math.Sin(angle))>1e-7) throw new InvalidDataException("Sidestep clipped");
        }
        target.SetMovementInput(0,0,target.Yaw,st[1]=='C',false);
        return room;
    }
}
// Use a ten-millimetre safety margin on the walking lanes. Separately
// query the exact collision boundary to one millimetre on either side.
var walks = new List<object>();
foreach (int id in new[] {16,17})
{
    var b = world.Blocks[id];
    int sign = id==16 ? 1 : -1;
    var corner = new BotPoint(b.X+sign*(b.W/2+Arena.PlayerRadius),b.Z-sign*(b.D/2+Arena.PlayerRadius));
    BotPoint Local(double x,double z) => new(corner.X+x*sign,corner.Z-z*sign);
    bool Clear(double x,double z) => world.CanOccupy(Local(x,z).X,Local(x,z).Z);
    if (Clear(-.001,-.50) || Clear(-.50,-.001) || !Clear(.001,-.50) || !Clear(-.50,.001))
        throw new InvalidDataException("Corner clearance no longer matches the player radius.");
    var path = new[]{Local(-.85,.01),Local(.01,.01),Local(.01,-.85)};
    var trials = new List<object>();
    foreach (string team in new[]{"cyan","amber"})
    foreach (bool crouch in new[]{false,true})
    for(int slot=0;slot<8;slot++)
    {
        var visitor = new Player("Corner check",team,slot:slot);
        visitor.Respawn(world);
        var origin = BotPoint.At(visitor);
        var walker = new PublishedRouteWalker(world,mesh,visitor,crouch);
        walker.Walk(path[0],approach:true);
        int at = walker.Ticks;
        foreach (var p in path.Skip(1).Concat(path.Reverse().Skip(1))) walker.Walk(p);
        var bothWays = walker.Ticks-at;
        walker.Walk(origin,approach:true);
        trials.Add(new {team,seat=slot+1,crouch,bothWays,totalTicks=walker.Ticks,
            returnError=Round(origin.Distance(BotPoint.At(visitor))),replans=walker.Replans.Count});
    }
    walks.Add(new {id,corner,path,trials});
}
var result=new {
    world.MapRevision,serverSha256,archiveSha256=Convert.ToHexStringLower(SHA256.HashData(archive)),
    seats=seats.ToDictionary(id=>id,id=>Pose(setup[id],id)),radius=Arena.PlayerRadius,
    method="Uniform spawn rooms, then A3 removed and isolated pair preserving original seats. All three give identical victim lists. Sidesteps move only the source with native collision in the direction perpendicular to the original centre, then recompute aim. Stance is shooter first. C = crouched and S = standing.",
    schema="Row key shooter>target/stance/model/aimIndex/shiftMm. Positive gap clears the indicated corner in Z at its outer X. Offsets are signed lateral distances relative to the ray. Checks list every successful heading index of 109 per roster. Rows include all static hits, selected controls and the shifted examples.",
    walks,checks,acceptedShots=3*checks.Count*headings.Length,rows
};
Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(args[1]))!);
File.WriteAllText(args[1],JsonSerializer.Serialize(result,new JsonSerializerOptions(JsonSerializerDefaults.Web))+"\n");
Console.WriteLine($"Rain Gardens: {checks.Count} angle sets, {result.acceptedShots} actual shots and {rows.Count} diagnostic rows.");
static object Pose(Player p,string id) => new {id,p.Team,modelId=p.Model,p.X,p.Y,p.Z,p.Yaw,p.TorsoY,p.Crouching,activeSlot=p.Loadout.ActiveSlot};
static double Round(double n) => Math.Round(n,6);
