using System.Text.Json;
using PrismYard.Server;

// Repeat a narrow clearance beside the deck on both axes. These transposed
// fixtures are synthetic, separate from the real 16 departures in Goldspoke.
if (args is not [var game, var output]) throw new ArgumentException("publication and output");
var root = Path.Combine(game, "wwwroot");
var live = new WorldCatalog(root).Get("montreal");
var rows = new List<object>();
var free = new HashSet<int>();
foreach (var swap in new[] { false, true })
{
    BotPoint Transform(double x, double z) => swap ? new(z, x) : new(x, z);
    var blocks = live.Blocks.Select(b => swap ? new ArenaBlock(b.Z,b.X,b.D,b.W,b.H) : b).ToArray();
    var deck = live.WalkSurfaces.Select(s => swap
        ? new WalkSurface(s.Z,s.X,s.Depth,s.Width,s.Axis=="x"?"z":"x",s.StartY,s.EndY) : s).ToArray();
    if (deck.Count(s => (swap?s.Z:s.X)==15.75) != 3) throw new Exception("Deck fixture changed");
    // The movement grid does not depend on team seats. Build the grid once
    // per axis and only change the spawn tables in each set of eight.
    var starts = Enumerable.Range(-74,149).Select(mm => Transform(17.2+mm/1000d,-14))
        .Select(p=>new WorldSpawn(p.X,p.Z,0)).Chunk(8)
        .Select(group=>new WorldDefinition(root,live.Key,live.Name,live.MapId,live.HalfSize,
            blocks,group,group,null,deck)).ToArray();
    var world = starts[0];
    var mesh = await BotNavigationMesh.Load(world);
    var goal = Transform(17.475, -8);
    foreach (var hz in new[]{20,60})
    foreach (var drift in new[]{-1,0,1})
    for (int mm=-74;mm<=74;mm++)
    {
        // A 5 ms input pulse contributes up to 0.75 mm of lateral travel.
        var start = Transform(17.2+mm/1000d,-14);
        var bot = new Player("Clearance","cyan",slot:(mm+74)%8);
        bot.Respawn(starts[(mm+74)/8]);
        if(BotPoint.At(bot)!=start)throw new Exception("Wrong origin");
        if(drift!=0){
            bot.SetInput(drift,0,swap ? 0 : Math.PI/2);
            bot.Move(.005,world);
        }
        var from = BotPoint.At(bot);
        var route = new BotRoute();
        route.Plan(mesh,from,goal,free,TimeSpan.Zero);
        var cells = route.Cells.ToArray();
        if(cells.Length<3 || from.Distance(mesh.Point(cells[0]))>=BotRoute.ArrivalRadius)
            throw new Exception($"Start missed its cell {from} {mm} {cells.Length}");
        int cursor=0, tick=0, contacts=bot.WallContactSequence;
        for(;tick<hz*18;tick++)
        {
            route.Steer(bot,mesh,TimeSpan.FromSeconds((double)tick/hz),null);
            if(tick==0) cursor=route.Cursor;
            bot.Move(1d/hz,world);
            if(!bot.Grounded || !world.CanOccupy(bot.X,bot.Z))throw new Exception("Bad step");
            if(route.Arrived || route.Cells.Count==0)break;
        }
        // A cleared route ends this single-plan test. Never score its tick as an arrival.
        rows.Add(new {axis=swap?"x":"z",hz,drift,mm,cursor,tick,
            contacts=bot.WallContactSequence-contacts,arrived=route.Arrived,
            distance=Math.Round(BotPoint.At(bot).Distance(mesh.Point(cells[^1])),6)});
    }
}
File.WriteAllText(output,JsonSerializer.Serialize(rows));
Console.WriteLine($"{rows.Count} deck departures measured");
