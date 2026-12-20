using System.Diagnostics;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

// Measure unmodified Steer on the same first destinations as Goldspoke,
// then ordinary turns along the open aisle on the far side of the deck.
if(args is not [var game,var output]) throw new ArgumentException("Publication, output");
static string Hash(string p)=>Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(p)));
var server=Hash(Path.Combine(game,"PrismYard.Server.dll"));
if(server!=Hash(typeof(Player).Assembly.Location))throw new Exception("Wrong server");
var world=new WorldCatalog(Path.Combine(game,"wwwroot")).Get("montreal");
var mesh=await BotNavigationMesh.Load(world);
var targets=new BotPoint[]{new(17.47,-14.05),new(17.475,-8),new(17.2,-2),new(17.6,-8)};
var busy=new HashSet<int>();
var trials=new List<object>();
for(int batch=-4;batch<11;batch++)
{
    var elapsed=new long[targets.Length];
    var samples=new int[targets.Length];
    var contacts=new int[targets.Length];
    var corners=new int[targets.Length];
    foreach(var team in new[]{"cyan","amber"})
    for(int i=0;i<8;i++)
    {
        var bot=new Player("East lane",team,slot:i);
        bot.Respawn(world);
        for(int j=0;j<targets.Length;j++)
        {
            var route=new BotRoute();
            route.Plan(mesh,BotPoint.At(bot),targets[j],busy,TimeSpan.Zero);
            int walls=bot.WallContactSequence;
            for(int t=0;t<7200&&!route.Arrived;t++)
            {
                var clock=TimeSpan.FromSeconds(t/60d);
                long start=Stopwatch.GetTimestamp();
                route.Steer(bot,mesh,clock,null);
                elapsed[j]+=Stopwatch.GetTimestamp()-start;
                if(t==0 && route.Cursor>1 && route.Cursor+1<route.Cells.Count)corners[j]++;
                samples[j]++;
                bot.Move(1d/60,world);
            }
            if(!route.Arrived)throw new Exception("Replan required");
            contacts[j]+=bot.WallContactSequence-walls;
        }
    }
    if(batch>=0)trials.Add(new{elapsed,samples,contacts,corners});
}
File.WriteAllText(output,JsonSerializer.Serialize(new{server,frequency=Stopwatch.Frequency,trials}));
