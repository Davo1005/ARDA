using System.Runtime.CompilerServices;
using System.Text.Json;
using PrismYard.Server;

if (args is not [var publication, var directory, var phase] || phase is not ("before" or "after"))
    throw new ArgumentException("Expected PUBLICATION LEDGER_DIRECTORY before|after.");
await OpeningRaces.FullRoster(Path.GetFullPath(publication), Path.GetFullPath(directory), phase);

internal static partial class OpeningRaces
{
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "forward")]
    private static extern ref double Forward(Player p);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "strafe")]
    private static extern ref double Strafe(Player p);

    private record Command(double Forward, double Strafe, double Yaw)
    {
        internal void Move(Player p, WorldDefinition world)
        {
            p.SetInput(Forward, Strafe, Yaw);
            p.Move(1d / Rate, world);
        }
    }

    private static object Pose(string id, Player p, bool frozen)
    {
        if (p.Model != "fitter" || p.Loadout.ActiveSlot != 19 || p.Crouching || !p.Grounded)
            throw new InvalidDataException("Room setup changed.");
        return new {
            id, p.Team, seat=p.Slot+1, modelId=p.Model, p.X, p.Y, p.Z, p.Yaw, p.TorsoY,
            p.Crouching, p.Grounded, p.Sprinting, isMoving=!frozen && p.IsMoving, frozen,
            p.Loadout.ActiveSlot, p.Loadout.DeviceKey, p.ActiveSkinId, p.SpawnSequence,
            p.WallContactSequence, p.Loadout.PulseSequence
        };
    }

    // The same horizontal bearing selects a separate vertical slope for each
    // eligible torso. Geometry and actual damage stay independent checks.
    private record PathProbe(double Along, double Lateral, bool InRadius, double? FirstContact,
        double Slope, double? ShelfEnter, double? ShelfExit, double? EntryHeight,
        double? ExitHeight, double? ObstructionDistance, bool Reaches);

    private static PathProbe Inspect(WorldDefinition world, Player source, Player target, double yaw)
    {
        var (dx,dz)=Math.SinCos(yaw);
        bool candidate=Arena.TryTargetDistance(source,target,dx,dz,out var touch,out var along);
        double lateral=(target.X-source.X)*dz-(target.Z-source.Z)*dx;
        if (along<=0) throw new InvalidDataException("Target behind shooter in edge test.");
        double slope=(target.TorsoY-source.TorsoY)/along;
        var shelf=world.Blocks[18];
        var entry=0d;
        var exit=along;
        bool inside=Arena.ClipToAxis(source.X,dx,shelf.X-shelf.W/2,shelf.X+shelf.W/2,ref entry,ref exit) &&
                    Arena.ClipToAxis(source.Z,dz,shelf.Z-shelf.D/2,shelf.Z+shelf.D/2,ref entry,ref exit);
        var block=candidate ? world.TracePulse(source.X,source.TorsoY,source.Z,dx,dz,slope,touch) : null;
        return new(along,lateral,candidate,candidate?touch:null,slope,
            inside?entry:null,inside?exit:null,inside?source.TorsoY+slope*entry:null,
            inside?source.TorsoY+slope*exit:null,block?.Distance,candidate && block==null);
    }

    private static object Exclusions(WorldDefinition world, List<(Command? C,Command? A)> tape,
        StationaryDamageRoom reference, string policy, int tick, JsonElement row)
    {
        var a=reference["a2"];
        var c=reference["c5"];
        var yaw=Math.Atan2(c.X-a.X,c.Z-a.Z);
        var probes=Enumerable.Range(1,8).Select(i=>"c"+i)
            .ToDictionary(id=>id,id=>Inspect(world,a,reference[id],yaw));
        var ordered=probes.Where(entry=>entry.Value.Reaches)
            .OrderBy(entry=>entry.Value.Along).Select(entry=>entry.Key).ToArray();
        string? Predict(params string[] omitted)=>ordered.Except(omitted).FirstOrDefault();
        var near=probes["c5"];
        var far=probes["c7"];
        string? Shoot(bool remove5,bool remove7)
        {
            var room=new StationaryDamageRoom(world,_=>"fitter");
            foreach (var item in tape)
            {
                item.C?.Move(room["c5"],world);
                item.A?.Move(room["a2"],world);
            }
            if (remove5) room.OmitBeforeFirstShot("c5");
            if (remove7) room.OmitBeforeFirstShot("c7");
            return room.FireAt(room["a2"],yaw,false);
        }
        var full=Shoot(false,false);
        var withoutC5=Shoot(true,false);
        var withoutC7=Shoot(false,true);
        var neither=Shoot(true,true);
        if (near.Along>=far.Along || full!=row.GetProperty("occupied").GetProperty("amberRecipient").GetString() ||
            full!=Predict() || withoutC5!=Predict("c5") ||
            withoutC7!=Predict("c7") || neither!=Predict("c5","c7"))
            throw new InvalidDataException($"Damage/geometry mismatch at {policy} {tick}");
        return new {policy,tick,yaw,c5=near,c6=probes["c6"],c7=far,ordered,full,withoutC5,withoutC7,neither};
    }

    internal static async Task FullRoster(string publication, string directory, string phase)
    {
        var serverSha256=RoomDamageReplay.ServerHash(publication);
        var world=new WorldCatalog(Path.Combine(publication,"wwwroot")).Get("salt-archive");
        var mesh=await BotNavigationMesh.Load(world);
        var deck=world.Frontline!.WalkSurfaces.Single(s=>s.StartY==s.EndY && s.StartY>0);
        var options=new JsonSerializerOptions(JsonSerializerDefaults.Web);
        using var receipt=JsonDocument.Parse(File.ReadAllBytes(Path.Combine(directory, phase+"-reopening.json")));
        var root=receipt.RootElement;
        if (root.GetProperty("mapRevision").GetString()!=world.MapRevision ||
            root.GetProperty("serverSha256").GetString()!=serverSha256 ||
            root.GetProperty("acceptedShots").GetInt32()!=944)
            throw new InvalidDataException("Unmatched Wellmark replay.");
        var ids=Enumerable.Range(1,8).SelectMany(i=>new[]{$"c{i}",$"a{i}"}).ToArray();
        var policies=new Dictionary<string,object>();
        var controls=new List<object>();
        static double Aim(Player p,Player q)=>Math.Atan2(q.X-p.X,q.Z-p.Z);
        foreach (var policy in new[]{"contact","parked","release"})
        {
            var signed=root.GetProperty("samples").EnumerateArray().Where(r=>
                r.GetProperty("cyan").GetInt32()==5 && r.GetProperty("amber").GetInt32()==2 &&
                r.GetProperty("marks").GetString()=="BA" && r.GetProperty("policy").GetString()==policy)
                .ToDictionary(r=>r.GetProperty("tick").GetInt32());
            if (signed.Count!=64) throw new InvalidDataException("Missing C5/A2 snapshots.");
            var c=new Racer(world,deck,"cyan",4,false);
            var a=new Racer(world,deck,"amber",1,true);
            var room=new StationaryDamageRoom(world,_=>"fitter");
            var samples=new List<object>();
            var tape=new List<(Command?,Command?)>();
            for(int tick=0;tick<=320;tick++)
            {
                Command? Step(Racer racer,string id)
                {
                    if(tick==0 || policy=="parked" && racer.Entered.HasValue) return null;
                    var body=racer.Body;
                    if(policy=="release" && racer==a && tick>239)
                        new Command(0,0,body.Yaw).Move(body,world);
                    else racer.Move(world,mesh,deck,tick);
                    var cmd=new Command(Forward(body),Strafe(body),body.Yaw);
                    cmd.Move(room[id],world);
                    var player=room[id];
                    if((body.X,body.Y,body.Z,body.Yaw)!=(player.X,player.Y,player.Z,player.Yaw))
                        throw new InvalidDataException("Input replay changed the physical pose.");
                    return cmd;
                }
                var c5=Step(c,"c5");
                var a2=Step(a,"a2");
                if(tick>=239 && a.Entered!=239) throw new InvalidDataException("A2 deck arrival moved.");
                var players=ids.ToDictionary(id=>id,id=>Pose(id,room[id],tick>0 &&
                    (id=="a2" && a2==null || id=="c5" && c5==null)));
                var aim=new {c5=Aim(room["c5"],room["a2"]),a2=Aim(room["a2"],room["c5"]),c7=Aim(room["c7"],room["a2"])};
                var hit=signed.TryGetValue(tick,out var row);
                tape.Add((c5,a2));
                if(tick>=304) controls.Add(Exclusions(world,tape,room,policy,tick,row));
                if(hit && (row.GetProperty("amberX").GetDouble()!=room["a2"].X ||
                    row.GetProperty("amberY").GetDouble()!=room["a2"].Y || row.GetProperty("amberZ").GetDouble()!=room["a2"].Z))
                    throw new InvalidDataException("A2 differs from the shot replay.");
                samples.Add(new {tick,players,aim,commands=new {c5,a2},
                    duel=hit?(JsonElement?)row.GetProperty("duel"):null,
                    occupied=hit?(JsonElement?)row.GetProperty("occupied"):null,
                    eastMarginMm=hit?(JsonElement?)row.GetProperty("eastMarginMm"):null});
            }
            policies.Add(policy,new {samples});
        }
        var poses=JsonSerializer.SerializeToElement(policies,options);
        if(phase=="after")
        {
            using var baseline=JsonDocument.Parse(File.ReadAllBytes(Path.Combine(directory,"before-poses.json")));
            if(!JsonElement.DeepEquals(baseline.RootElement.GetProperty("policies"),poses))
                throw new InvalidDataException("Full-roster pose, inputs or recipients changed.");
        }
        var interventions=JsonSerializer.SerializeToElement(controls,options);
        if(phase=="after")
        {
            using var baseline=JsonDocument.Parse(File.ReadAllBytes(Path.Combine(directory,"before-exclusions.json")));
            if(!JsonElement.DeepEquals(baseline.RootElement.GetProperty("controls"),interventions))
                throw new InvalidDataException("Independent C7 controls changed.");
        }
        var proof=new {world.Key,world.MapRevision,serverSha256,tickRate=Rate,shelf=world.Blocks[18],
            radius=Arena.PlayerRadius,shots=controls.Count*4,controls=interventions};
        File.WriteAllText(Path.Combine(directory,phase+"-exclusions.json"),JsonSerializer.Serialize(proof,options));
        var output=new {world.Key,world.MapRevision,serverSha256,tickRate=Rate,policies=poses};
        File.WriteAllText(Path.Combine(directory,phase+"-poses.json"),JsonSerializer.Serialize(output,options));
        Console.WriteLine($"{phase}: 3 × 321 frames × 16 live seats, 192 signed shot snapshots.");
    }
}
