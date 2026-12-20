// This is the entry point for an isolated build from copies of server sources.
// All experiments run in memory. No hosts, sockets or requests are created.
using System.Diagnostics;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var world = new WorldCatalog(Path.Combine(args[0],"wwwroot")).Get("salt-archive");
var mesh = await BotNavigationMesh.Load(world);
var bench = args[2]=="bench";
var rooms = new List<object>();
var paths = new List<object>();
var process=Process.GetCurrentProcess();
if(!bench)
foreach(bool enabled in new[]{false,true})
foreach(int hz in new[]{20,60})
foreach(string mode in new[]{"steady","busy","avoid","reverse","reverseBusy","reverseAvoid","oscillate","late","switchBack"})
foreach(string team in new[]{"amber","cyan"})
for(int seat=0;seat<8;seat++)
{
    BotRoute.Enabled=enabled;
    BotRoute.Sweeps=BotRoute.Corrections=0;
    var mover=new Player("Page",team,slot:seat);
    mover.Respawn(world);
    var route=new BotRoute();
    BotPoint first=new(30.5,-2.85),second=new(18,5), third=new(34.8,-6.15);
    var start=BotPoint.At(mover);
    var seed=mesh.Plan(start,first,new HashSet<int>());
    var mark=seed[Math.Min(8,seed.Count-2)];
    var cells=new HashSet<int>();
    if(mode.EndsWith("Busy")||mode=="busy")cells.Add(mark);
    var avoided=mode=="avoid"||mode.EndsWith("Avoid");
    if(avoided)route.avoid=mark;
    int interval=mode=="late"?hz:hz*2/5;
    int swaps=mode=="oscillate"?10:mode is "reverse" or "reverseBusy" or "reverseAvoid" or "late"?4:mode=="switchBack"?2:0;
    bool kept=false;
    var frames=new List<object>();
    var orders=new List<int>();
    int t=0;
    using var path=new MemoryStream();
    using var writer=new BinaryWriter(path);
    for(;t<hz*75;t++){
        int n=Math.Min(swaps,t/interval);
        var goal=n%2==0?first:mode=="oscillate"?third:second;
        var now=TimeSpan.FromSeconds((double)t/hz);
        if(t%interval==0 && route.NeedsPlan(now,goal)){
            if(avoided)route.avoid=mark;
            route.Plan(mesh,BotPoint.At(mover),goal,cells,now);
            if(t==0)kept=route.Cells.Contains(mark);
            orders.Add(t);
            writer.Write(t);foreach(int id in route.Cells)writer.Write(id);
        }
        var applied=BotRoute.Corrections;
        route.Steer(mover,mesh,now,mode=="switchBack"?Math.PI/2:null);
        mover.Move(1d/hz,world);
        if(team=="amber"&&seat==0&&mode=="switchBack")
            frames.Add(new{tick=t+1,mover.X,mover.Z,mover.Yaw,mover.WallContactSequence,
                route.Cursor,next=route.Cursor<route.Cells.Count?(BotPoint?)mesh.Point(route.Cells[route.Cursor]):null,
                adjusted=applied!=BotRoute.Corrections});
        if(!mover.Grounded||!world.CanOccupy(mover.X,mover.Z))throw new InvalidDataException("Footing");
        writer.Write(mover.X);writer.Write(mover.Z);writer.Write(mover.Yaw);writer.Write(route.Cursor);
        if(n==swaps&&route.Arrived&&BotPoint.At(mover).Distance(first)<.5)break;
    }
    paths.Add(new{enabled,hz,mode,team,seat=seat+1,mark,kept,swaps,orders,ticks=t+1,
        gap=BotPoint.At(mover).Distance(first),arrived=t<hz*75,mover.WallContactSequence,
        BotRoute.Sweeps,BotRoute.Corrections,frames,trace=Convert.ToHexStringLower(SHA256.HashData(path.ToArray()))});
}
foreach(int hz in new[]{20,60})
foreach(bool pings in new[]{false,true})
for(int order=bench?-4:0; order<(bench?24:2);order++)
{
    BotRoute.Enabled=(order&3) is 1 or 2;
    BotRoute.Sweeps=BotRoute.Corrections=0;
    var room=new GameRoom("Salt pilot",world,8);
    var host=room.TryJoin("Host")!;
    room.SetUpTest();
    long start=Stopwatch.GetTimestamp();
    var cpu=process.TotalProcessorTime;
    long storage=GC.GetAllocatedBytesForCurrentThread();
    var result=room.TestSteps(hz,pings,bench?5:12);
    long bytes=GC.GetAllocatedBytesForCurrentThread()-storage;
    var cpuMs=(process.TotalProcessorTime-cpu).TotalMilliseconds;
    var ms=Stopwatch.GetElapsedTime(start).TotalMilliseconds;
    if(order>=0)rooms.Add(new{hz,pings,order,BotRoute.Enabled,ms,cpuMs,bytes,BotRoute.Sweeps,BotRoute.Corrections,result});
}
var options=new JsonSerializerOptions(JsonSerializerDefaults.Web);
File.WriteAllText(Path.Combine(args[1],args[2]+".json"),JsonSerializer.Serialize(new{world.MapRevision,paths,rooms},options));
Console.WriteLine($"Rooms {rooms.Count} walks {paths.Count}.");
namespace PrismYard.Server {
internal sealed partial class GameRoom {
    internal void SetUpTest(){
        clock.Reset();
        AddConsoleBots(15);
        if(players.Count!=16||consoleBots.Count!=15||phase!="playing")throw new InvalidDataException("Full room");
    }
    internal object TestSteps(int hz,bool pings,int limit){
        var amber=players.First(x=>x.Team=="amber"&&x.Slot==7);
        var host=players.First(x=>x.Team=="cyan"&&x.Slot==0);
        int updates=0,frames=0;
        for(int i=1;i<=hz*limit;i++){
            var now=TimeSpan.FromSeconds((double)i/hz);
            if(pings && (i-1)%(hz*3/5)==0){
                var (x,z)=(updates++%2)==0?(30.5,-2.85):(18d,5d);
                teamPings[amber]=new(Guid.Empty,x,z,now);
                teamPings[host]=new(Guid.Empty,x,z,now);
            }
            Elapsed(clock)=i*Stopwatch.Frequency/hz;
            AdvanceGame();
            frames++;
            if(phase!="playing")break;
        }
        return new{updates,frames,cyanScore,amberScore,players=players.Select(p=>new{
            p.Team,p.Slot,p.X,p.Y,p.Z,p.Yaw,p.SpawnSequence,p.WallContactSequence,
            p.Loadout.PulseSequence,p.Loadout.Hp,p.Loadout.Armor}).ToArray()};
    }
    [System.Runtime.CompilerServices.UnsafeAccessor(System.Runtime.CompilerServices.UnsafeAccessorKind.Field,Name="_elapsed")]
    private static extern ref long Elapsed(Stopwatch clock);
}
}
