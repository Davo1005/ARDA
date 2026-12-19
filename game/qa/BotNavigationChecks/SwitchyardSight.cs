using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class SwitchyardSight
{
    private const int Rate=60;
    private static readonly int[] LeadSeat = [0];
    private static readonly int[] LeadAndRearSeats = [0,7];
    private static double R(double x)=>Math.Round(x,4);
    private static Player Spawn(WorldDefinition world,string team,int slot,bool crouch)
    {
        var body=new Player("Opening observer",team,slot:slot);
        body.Respawn(world);
        body.SetMovementInput(0,0,body.Yaw,crouch,false);
        Check(world,body);return body;
    }

    private static void Check(WorldDefinition world,Player body)
    {
        if(!double.IsFinite(body.X+body.Z+body.Y) || !body.Grounded || !world.CanOccupy(body.X,body.Z) ||
            Math.Abs(body.X)>world.HalfSize-Arena.PlayerRadius+1e-8 || Math.Abs(body.Z)>world.HalfSize-Arena.PlayerRadius+1e-8)
            throw new InvalidDataException($"Invalid {body.Team} footing at {BotPoint.At(body)}.");
    }

    private readonly record struct Ray(bool TorsoVisible,bool PulseReaches,double Range,double? FirstHit);
    private static Ray Observe(WorldDefinition world,BotNavigationMesh mesh,Player a,Player b)
    {
        var from=BotPoint.At(a);var to=BotPoint.At(b);
        var dx=to.X-from.X;var dz=to.Z-from.Z;var range=double.Hypot(dx,dz);
        a.SetMovementInput(0,0,Math.Atan2(dx,dz),a.Crouching,false);
        var pulse=world.PulseReaches(a,b);
        var contact=range==0?null:world.TracePulse(a.X,a.TorsoY,a.Z,dx/range,dz/range,(b.TorsoY-a.TorsoY)/range,range);
        return new(mesh.Visible(from,to,a.TorsoY,b.TorsoY),pulse,R(range),contact.HasValue?R(contact.Value.Distance):null);
    }

    // BotRoute selects movement input through SetInput, which resets crouch.
    // Preserve its exact two analog components when testing the crouched gait.
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="forward")] private static extern ref double Forward(Player p);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="strafe")] private static extern ref double Strafe(Player p);
    private sealed class Runner(WorldDefinition world,Player body,BotPoint mark,bool crouch)
    {
        private readonly BotRoute route=new();
        internal int? DeckTick {get;private set;}
        internal double Metres {get;private set;}
        internal void Step(BotNavigationMesh mesh,WalkSurface deck,int tick)
        {
            var previous=BotPoint.At(body);var now=TimeSpan.FromSeconds((tick-1d)/Rate);
            if(route.NeedsPlan(now,mark))
            {
                route.Plan(mesh,previous,mark,new HashSet<int>(),now);
                if(route.Cells.Count==0)throw new InvalidDataException("Deck mark is unreachable.");
            }
            route.Steer(body,mesh,now,null);
            if(crouch)body.SetMovementInput(Forward(body),Strafe(body),body.Yaw,true,false);
            body.Move(1d/Rate,world);Check(world,body);
            if(body.Crouching!=crouch)throw new InvalidDataException("Walker changed stance.");
            Metres+=previous.Distance(BotPoint.At(body));
            if(deck.Contains(body.X,body.Z) && Math.Abs(body.Y-deck.StartY)<1e-7)DeckTick??=tick;
        }
    }

    private sealed class Opening
    {
        private sealed record Change(int Tick,Ray Ray,BotPoint Observer,BotPoint Target,double Travel);
        private readonly List<Change> changes=[];
        internal void Sample(int tick,Ray ray,Player a,Player b,double metres)
        {
            if(changes.Count==0 || changes[^1].Ray.PulseReaches!=ray.PulseReaches || changes[^1].Ray.TorsoVisible!=ray.TorsoVisible)
                changes.Add(new(tick,ray,BotPoint.At(a),BotPoint.At(b),R(metres)));
        }
        internal object Report(int end)
        {
            var initial=changes[0];
            var hidden=changes.FirstOrDefault(c=>!c.Ray.PulseReaches);
            var visible=changes.FirstOrDefault(c=>c.Ray.PulseReaches);
            var duration=initial.Ray.PulseReaches?(hidden?.Tick??end):0;
            return new{tickZero=initial,firstReachableTick=visible?.Tick,firstScreenedTick=hidden?.Tick,
                initialExposureTicks=duration,initialExposureSeconds=R(duration/(double)Rate),
                exposureContinuedAtEnd=initial.Ray.PulseReaches&&hidden==null,changes};
        }
    }

    private static object Pair(WorldDefinition world,BotNavigationMesh mesh,WalkSurface deck,int ci,int ai,bool cc,bool ac,bool cyanAtA)
    {
        var c=Spawn(world,"cyan",ci,cc);var a=Spawn(world,"amber",ai,ac);
        BotPoint Mark(bool atA)=>new(deck.X+(deck.Axis=="x"?deck.Width:0)*(atA?-.25:.25),
            deck.Z+(deck.Axis=="z"?deck.Depth:0)*(atA?-.25:.25));
        var cr=new Runner(world,c,Mark(cyanAtA),cc);var ar=new Runner(world,a,Mark(!cyanAtA),ac);
        var cyan=new Opening();var amber=new Opening();
        for(int tick=0;tick<=90*Rate;tick++)
        {
            if(tick>0){cr.Step(mesh,deck,tick);ar.Step(mesh,deck,tick);}
            cyan.Sample(tick,Observe(world,mesh,c,a),c,a,cr.Metres);
            amber.Sample(tick,Observe(world,mesh,a,c),a,c,ar.Metres);
            if(cr.DeckTick.HasValue&&ar.DeckTick.HasValue)
                return new{cyanSeat=ci+1,amberSeat=ai+1,cyanCrouched=cc,amberCrouched=ac,cyanMark=cyanAtA?"A":"B",
                    cyanArrival=cr.DeckTick,amberArrival=ar.DeckTick,endTick=tick,cyanToAmber=cyan.Report(tick),amberToCyan=amber.Report(tick)};
        }
        throw new InvalidDataException($"A {world.Key} walker failed to reach its deck mark in 90 s.");
    }

    private readonly record struct Candidate(int Block,BotPoint Feet,double Distance);
    private static object Shelter(WorldDefinition world,BotNavigationMesh mesh,Player defender,Player enemy)
    {
        var start=BotPoint.At(defender);var stance=defender.Crouching;
        var lower=int.MaxValue;double nearestFace=double.PositiveInfinity;
        var candidates=new List<Candidate>();
        for(int i=0;i<world.Blocks.Count;i++)
        {
            var b=world.Blocks[i];
            var face=double.Hypot(Math.Max(0,Math.Abs(start.X-b.X)-b.W/2),Math.Max(0,Math.Abs(start.Z-b.Z)-b.D/2));
            if(face<nearestFace){nearestFace=face;lower=i;}
            foreach(var crossX in new[]{false,true})foreach(var sign in new[]{-1,1})
            {
                var along=crossX?b.D:b.W;var normal=crossX?b.W:b.D;
                var count=(int)Math.Ceiling(along/.1);
                for(int j=0;j<=count;j++)
                {
                    var offset=along*((double)j/count-.5);
                    var back=sign*(normal/2+Arena.PlayerRadius+.025);
                    var p=new BotPoint(b.X+(crossX?back:offset),b.Z+(crossX?offset:back));
                    if(!world.CanOccupy(p.X,p.Z))continue;
                    var range=p.Distance(BotPoint.At(enemy));if(range==0)continue;
                    var dx=(enemy.X-p.X)/range;var dz=(enemy.Z-p.Z)/range;
                    var y=world.GroundHeight(p.X,p.Z)+defender.TorsoHeight;
                    var expected=Arena.PulseBlockEntry(p.X,p.Z,dx,dz,range,b);
                    var hit=world.TracePulse(p.X,y,p.Z,dx,dz,(enemy.TorsoY-y)/range,range);
                    if(expected.HasValue&&hit.HasValue&&Math.Abs(expected.Value-hit.Value.Distance)<.001)
                        candidates.Add(new(i,p,start.Distance(p)));
                }
            }
        }
        double best=double.PositiveInfinity;object? cover=null;
        foreach(var spot in candidates.OrderBy(p=>p.Distance))
        {
            if(spot.Distance>=best+.002)break;
            var direct=mesh.CanWalk(start,spot.Feet);
            if(!direct)
            {
                var path=mesh.Plan(start,spot.Feet,new HashSet<int>());
                if(path.Count==0||!mesh.CanWalk(mesh.Point(path[^1]),spot.Feet))continue;
            }
            var actor=Spawn(world,defender.Team,defender.Slot,stance);
            var walker=new PublishedRouteWalker(world,mesh,actor,stance);
            walker.Walk(spot.Feet,approach:!direct);Check(world,actor);
            var ray=Observe(world,mesh,enemy,actor);
            if(ray.PulseReaches||walker.Metres>=best)continue;
            best=walker.Metres;
            cover=new{blockIndex=spot.Block,solid=world.Blocks[spot.Block],feet=BotPoint.At(actor),straightMetres=R(spot.Distance),
                walkedMetres=R(best),ticks=walker.Ticks,firstPulseContact=ray.FirstHit};
        }
        if(cover==null)throw new InvalidDataException("No reachable sheltered cover for "+defender.Team);
        return new{team=defender.Team,seat=defender.Slot+1,crouched=stance,opposingSeat=enemy.Slot+1,opposingCrouched=enemy.Crouching,
            start,nearestSolid=new{blockIndex=lower,solid=world.Blocks[lower],faceMetres=R(nearestFace)},shelter=cover};
    }

    internal static Task Write(string publication,string output) => Measure(publication,output,"depot",LeadAndRearSeats,LeadAndRearSeats);
    internal static Task WriteCoil(string publication,string output) => Measure(publication,output,"tokyo",LeadSeat,LeadAndRearSeats);
    internal static Task WriteBreakwater(string publication,string output) => Measure(publication,output,"harbor",LeadSeat,LeadSeat);
    internal static Task WriteOpal(string publication,string output) => Measure(publication,output,"opal-viaduct",LeadSeat,LeadSeat);
    internal static Task WriteResonance(string publication,string output) => Measure(publication,output,"rio-de-janeiro",LeadSeat,LeadSeat);

    private static async Task Measure(string publication,string output,string key,int[] cyanSlots,int[] amberSlots)
    {
        static string Hash(string path)=>Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
        var sha=Hash(Path.Combine(publication,"PrismYard.Server.dll"));
        if(sha!=Hash(typeof(Player).Assembly.Location))throw new InvalidDataException("Load this publication's server DLL.");
        var web=Path.Combine(publication,"wwwroot");var world=new WorldCatalog(web).Get(key);
        var mesh=await BotNavigationMesh.Load(world);var deck=world.Frontline!.WalkSurfaces.Single(s=>s.StartY>0&&s.StartY==s.EndY);
        var motion=new List<object>();var shelters=new List<object>();
        foreach(var ci in cyanSlots)foreach(var ai in amberSlots)foreach(var cc in new[]{false,true})foreach(var ac in new[]{false,true})
        {
            foreach(var atA in new[]{true,false})motion.Add(Pair(world,mesh,deck,ci,ai,cc,ac,atA));
            var c=Spawn(world,"cyan",ci,cc);var a=Spawn(world,"amber",ai,ac);
            shelters.Add(Shelter(world,mesh,c,a));shelters.Add(Shelter(world,mesh,a,c));
        }
        var report=new{world=world.Key,revision=world.MapRevision,serverSha256=sha,layoutSha256=Hash(Path.Combine(web,"assets","frontlines.json")),tickRate=Rate,
            method="Native grounded BotRoute steering to opposite quarter-deck marks, repeated after swapping marks. Each direction is aimed before sampling. Records extend through both first deck entries. Initial exposure ends on the first blocked aimed pulse tick. Shelter trials keep the opponent at spawn and sample all solid faces at <=10 cm spacing, 2.5 cm beyond player-radius clearance. The shortest successfully walked route to an adjacent point screened by that solid is reported.",motion,shelters};
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true,NewLine="\n"})+"\n");
        Console.WriteLine($"{world.Key}: {motion.Count} paired motion traces, {shelters.Count} shelter walks.");
    }
}
