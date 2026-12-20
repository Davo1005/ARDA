using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var pub = Path.GetFullPath(args[0]);
var opts = new JsonSerializerOptions(JsonSerializerDefaults.Web);
string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
var server = Hash(Path.Combine(pub, "PrismYard.Server.dll"));
if (Hash(typeof(Player).Assembly.Location) != server) throw new InvalidDataException("Wrong publication");
var world = new WorldCatalog(Path.Combine(pub, "wwwroot")).Get("cape-town");
var mesh = await BotNavigationMesh.Load(world);
var room = world.Rooms.Single(r => r.Id == "sailmakers-loft");
var goal = new BotPoint(room.X, room.Z);
var busy = new HashSet<int>();
int[] intervals = [3,100,36,100,5,43,2,56];
var actor = new Player("Visitor", "cyan", slot: 4);
actor.Respawn(world);
var route = new BotRoute();
route.Plan(mesh, BotPoint.At(actor), goal, busy, TimeSpan.Zero);
var cells = route.Cells.Select(mesh.Point).ToArray();
var plan = Convert.ToHexStringLower(SHA256.HashData(JsonSerializer.SerializeToUtf8Bytes(route.Cells)));
var spawn = BotPoint.At(actor);
var frames = new List<object>();
int ms = 0;
for (int tick = 0; !route.Arrived; tick++)
{
    int dt = intervals[tick % intervals.Length];
    var now = TimeSpan.FromMilliseconds(ms);
    if (ms > 30000 || route.NeedsPlan(now, goal)) throw new InvalidDataException("Unexpected plan");
    route.Steer(actor, mesh, now, null);
    actor.Move(dt / 1000d, world);
    if (!actor.Grounded || !world.CanOccupy(actor.X, actor.Z)) throw new InvalidDataException("Invalid footing");
    ms += dt;
    var (vx, vz) = actor.WalkVelocity;
    frames.Add(new {
        tick, ms, elapsedMs = ms, dt, route.Cursor, actor.X, actor.Y, actor.Z, actor.Yaw,
        actor.Grounded, actor.Crouching, actor.IsMoving, actor.Slot, actor.Model, vx, vz,
        speed = double.Hypot(vx, vz), contacts = actor.WallContactSequence
    });
}
File.WriteAllText(args[1], JsonSerializer.Serialize(new {
    server, world.MapRevision, intervals, plan, cells, goal, spawn, actor.Team, actor.Slot, actor.Model,
    ms, frames, radius = Arena.PlayerRadius, blocks = world.Blocks
}, opts));
