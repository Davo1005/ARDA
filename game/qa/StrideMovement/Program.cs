using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if (args.Length is < 2 or > 3)
{
    throw new ArgumentException("Expected a published server directory and an output JSON path.");
}

var publication = args[0];
var output = args[1];
var web = args.Length == 3 ? args[2] : Path.Combine(publication, "wwwroot");
string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
var server = Hash(Path.Combine(publication, "PrismYard.Server.dll"));
Require(server == Hash(typeof(Player).Assembly.Location), "The test loaded a different server assembly.");

var schedules = new Dictionary<string, double[]>();
foreach (var hz in new[] { 10, 20, 30, 45, 60, 90, 120, 144, 240 })
{
    schedules.Add(hz.ToString(), [1d / hz]);
}
schedules.Add("mixed", [.013, .043, .007, .084, .035, .018]);

var flat = Course(new(0, 0, 0));
var drop = Course(new(0, 0, 0), surfaces: [new(0, 0, 8, 4.78, "z", 1.10, 1.10)]);
var stair = Course(new(0, 0, 0), surfaces:
[
    new(0, 0, 8, 4.78, "z", 1.10, 1.10), new(0, 4.39, 8, 4, "z", .92, .92)
]);
var corner = Course(new(0, 0, 0), walls:
[
    new(0, 1.5, 10, .1, 3), new(3.5, 0, .1, 10, 3)
]);

var low = Course(new(0, 0, 0), [new(0, 4.5, 4, .05, .275)], [new(0, 0, 20, 20, "z", 0, 0)]);
var high = Course(new(0, 0, 0), [new(0, 4.5, 4, .05, .41)], [new(0, 0, 20, 20, "z", 0, 0)]);

var results = new Dictionary<string, object>();
foreach (var (label, ticks) in schedules)
{
    results[label] = new
    {
        paces = Paces(ticks),
        impact = Corner(ticks),
        air = Jump(ticks),
        lip = Ledge(ticks),
        lowBarrier = Hurdle(low, ticks),
        highBarrier = Hurdle(high, ticks)
    };
}

var catalog = new WorldCatalog(web);
Require(catalog.Worlds.Count == 24, "Expected the complete 24-sector publication.");
var sectors = catalog.Worlds.Select(ExerciseWorld).ToArray();
var report = new { server, results, sectors };
File.WriteAllBytes(output, JsonSerializer.SerializeToUtf8Bytes(report, new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"Passed {results.Count} schedules and {sectors.Length} sectors using {server[..12]}.");

static void Require(bool condition, string message)
{
    if (!condition)
    {
        throw new InvalidOperationException(message);
    }
}

static void Close(double actual, double expected, string message, double tolerance = 1e-7) =>
    Require(Math.Abs(actual - expected) <= tolerance, $"{message}: wanted {expected:R}, got {actual:R}.");

WorldDefinition Course(WorldSpawn start, IReadOnlyList<ArenaBlock>? walls = null,
    IReadOnlyList<WalkSurface>? surfaces = null, double halfSize = 50) =>
    new(web, "depot", "Fixture", "qa-course", halfSize, walls ?? [], [start], [start], null, surfaces);

static Player Spawn(WorldDefinition world, string team = "cyan", int slot = 0)
{
    var actor = new Player("Runner", team, slot: slot);
    actor.Respawn(world);
    return actor;
}

static void Advance(WorldDefinition world, Player player, double[] ticks, double duration,
    Action<Player>? check = null)
{
    var remaining = duration;
    for (int i = 0; remaining > 1e-12; i++)
    {
        double dt = Math.Min(ticks[i % ticks.Length], remaining);
        player.Move(dt, world);
        remaining -= dt;
        check?.Invoke(player);
    }
}

object Paces(double[] ticks)
{
    double Travel(bool crouch, bool sprint, int slot, bool diagonal)
    {
        var p = Spawn(flat);
        p.Loadout.Equip(slot);
        p.SetMovementInput(1, diagonal ? 1 : 0, 0, crouch, sprint);
        Require(p.Crouching == crouch && p.Sprinting == (sprint && !crouch), "Incorrect stance priority.");
        Advance(flat, p, ticks, 1);
        var distance = double.Hypot(p.X, p.Z);
        var speed = crouch ? 3 : sprint ? 8.4 : 6;
        var multiplier = DeviceCatalog.IsKnife(slot) ? 1.18 : 1;
        Close(distance, multiplier * speed * (1 - speed / 60), $"Ground acceleration, slot {slot}");
        p.SetMovementInput(0, 0, 0, false, true);
        Require(!p.Sprinting, "Standing still kept the sprint flag.");
        Advance(flat, p, ticks, .3);
        Close(double.Hypot(p.X, p.Z) - distance, multiplier * speed * speed / 120, "Stopping distance");
        Close(double.Hypot(p.WalkVelocity.X, p.WalkVelocity.Z), 0, "Residual horizontal velocity");
        return distance;
    }

    foreach (int slot in Enumerable.Range(18, 21))
    {
        Close(Travel(false, true, slot, true), Travel(false, true, slot, false), "Diagonal sprint bonus");
    }
    return new
    {
        walk = Travel(false, false, 19, false),
        sprint = Travel(false, true, 19, false),
        crouch = Travel(true, true, 19, false),
        knifeSprint = Travel(false, true, 35, false)
    };
}

object Corner(double[] ticks)
{
    var p = Spawn(corner);
    p.Loadout.Equip(35);
    p.SetMovementInput(1, 1, 0, false, true);
    Advance(corner, p, ticks, 1, current =>
    {
        Require(corner.CanOccupy(current.X, current.Z), "Corner penetration.");
        Require(current.Z <= 1.0000001 && current.X <= 3.0000001, "Tunneled through the corner.");
    });
    Close(p.X, 3, "Wall slide");
    Close(p.Z, 1, "Thin wall");
    var contacts = p.WallContactSequence;
    Require(contacts == 1, "Moving along a wall created duplicate contact events.");
    p.SetInput(-1, -1, 0);
    Advance(corner, p, ticks, .3);
    p.SetInput(1, 0, 0);
    Advance(corner, p, ticks, .8);
    Require(p.WallContactSequence == 2, "Missing wall re-entry event.");
    var pushed = Spawn(corner);
    pushed.MoveByDevice(0, 4, corner);
    Require(pushed.Z is > .7 and <= 1, "Device displacement passed through the thin wall.");
    return new { contacts, reentry = p.WallContactSequence, push = pushed.Z };
}

object Jump(double[] ticks)
{
    var p = Spawn(flat);
    Require(p.TryJump() && !p.TryJump(), "Jump request was lost or accepted twice.");
    Advance(flat, p, ticks, .25);
    Close(p.Y, .375, "Jump apex");
    Require(!p.Grounded && !p.TryJump(), "Second jump at the apex.");
    Advance(flat, p, ticks, .25);
    Require(p.Grounded && p.LandingSequence == 1, "Missing landing at 500 ms.");
    Close(p.Y, 0, "Feet at landing");
    Advance(flat, p, ticks, .2);
    Require(p.LandingSequence == 1, "Repeated landing event at rest.");
    p.SetMovementInput(1, 0, 0, true, true);
    Require(p.TryJump(), "Crouched jump after landing was rejected.");
    Advance(flat, p, ticks, .2);
    Require(!p.Grounded && p.Crouching && !p.Sprinting, "Crouch lost priority in midair.");
    p.SetMovementInput(1, 0, Math.PI / 2, false, true);
    Advance(flat, p, ticks, .1);
    Require(p.Sprinting && !p.Crouching && p.X > 0 && p.Z > 0, "Air turn did not respond.");
    Close(p.Y, .36, "Stance change interfered with jump height");
    p.Respawn(flat);
    Require(p.Grounded && p.Y == 0 && !p.Crouching && !p.Sprinting, "Respawn retained air or stance.");
    Advance(flat, p, ticks, .5);
    Require(p.X == 0 && p.Z == 0 && p.LandingSequence == 1, "Respawn retained drift or a stale landing.");

    object Fly(double input, double when)
    {
        var runner = Spawn(flat);
        runner.SetInput(1, 0, 0);
        Advance(flat, runner, ticks, .6);
        var launch = runner.Z;
        Require(runner.TryJump(), "Running jump failed.");
        runner.SetInput(input, 0, 0);
        Advance(flat, runner, ticks, when);
        Require(!runner.Grounded, "Flat-ground jump ended early.");
        var distance = runner.Z - launch;
        var speed = runner.WalkVelocity.Z;
        Advance(flat, runner, ticks, .65 - when);
        Require(runner.Grounded && runner.LandingSequence == 1, "Jump-to-ground transition failed.");
        return new { distance, speed, at650 = runner.Z - launch, endSpeed = runner.WalkVelocity.Z };
    }
    object Swap(int from, int to)
    {
        var runner = Spawn(flat);
        runner.Loadout.Equip(from);
        runner.SetInput(1, 0, 0);
        Advance(flat, runner, ticks, .6);
        var launch = runner.Z;
        Require(runner.TryJump(), "Swap jump failed.");
        Advance(flat, runner, ticks, .125);
        runner.Loadout.Equip(to);
        Advance(flat, runner, ticks, .375);
        var distance = runner.Z - launch;
        Require(runner.Grounded && runner.LandingSequence == 1, "Swap changed the landing.");
        Advance(flat, runner, ticks, .1);
        var grounded = runner.Z - launch - distance;
        Close(grounded, to == 35 ? .708 : .6, "Equipped speed after landing");
        return new { distance, grounded };
    }
    return new { coast = Fly(0, .2), reverse = Fly(-1, .4), toKnife = Swap(19, 35), fromKnife = Swap(35, 19) };
}

object Ledge(double[] ticks)
{
    var walker = Spawn(drop);
    walker.SetInput(1, 0, 0);
    Advance(drop, walker, ticks, .7);
    Close(walker.Z, 3.6, "Level exit travel");
    Require(!walker.Grounded && !walker.TryJump(), "Player could jump after leaving the ledge.");
    var height = walker.Y;
    Advance(drop, walker, ticks, .3);
    Require(walker.Grounded && walker.LandingSequence == 1, "Long drop did not land once.");

    var descender = Spawn(stair);
    descender.SetInput(1, 0, 0);
    Advance(stair, descender, ticks, .6);
    var step = new { descender.Y, descender.Grounded, descender.LandingSequence };
    Advance(stair, descender, ticks, .15);
    Close(descender.Y, .92, "Step height");
    Require(descender.Grounded && descender.LandingSequence == 1, "Step landing did not occur exactly once.");
    return new { height, step };
}


static object Hurdle(WorldDefinition world, double[] ticks)
{
    var player = Spawn(world);
    player.SetInput(1, 0, 0);
    Advance(world, player, ticks, .6);
    Require(player.TryJump(), "Running jump was not initiated.");
    Advance(world, player, ticks, .65, p =>
    {
        var b = world.Blocks[0];
        Require(!Arena.OverlapsFootprint(b, p.X, p.Z) || p.Y >= b.H, "Feet intersected a barrier.");
    });
    return new { player.Z, player.Y, player.Grounded, player.LandingSequence, contacts = player.WallContactSequence };
}

object ExerciseWorld(WorldDefinition world)
{
    var starts = 0;
    var traversals = 0;
    var deck = world.Frontline!.WalkSurfaces;
    Require(deck.Length == 3, $"Missing ramp pair in {world.Key}.");
    var acrossX = deck[1].Axis == "x";
    var length = deck.Sum(s => acrossX ? s.Width : s.Depth);
    var travel = length + .4;

    foreach (var team in new[] { "cyan", "amber" })
    {
        var direction = team == "cyan" ? 1 : -1;
        var initial = team == "cyan" ? deck.First() : deck.Last();
        var start = new WorldSpawn(
            initial.X - (acrossX ? direction * (initial.Width / 2 + .2) : 0),
            initial.Z - (acrossX ? 0 : direction * (initial.Depth / 2 + .2)), 0);
        // Only the test entry point is synthetic. Every Move reads the shipped world.
        var approach = Course(start, world.Blocks, world.WalkSurfaces, world.HalfSize);
        foreach (var ticks in schedules.Values)
        {
            for (var slot = 0; slot < 8; slot++)
            {
                var actor = Spawn(world, team, slot);
                var seat = world.Spawn(team, slot);
                Require(actor.TryJump(), $"Spawn jump failed in {world.Key}/{team}/{slot}.");
                Advance(world, actor, ticks, .55);
                Close(actor.X, seat.X, "Standing jump drift X");
                Close(actor.Z, seat.Z, "Standing jump drift Z");
                Close(actor.Y, world.GroundHeight(seat.X, seat.Z), "Standing jump height");
                Require(actor.Grounded && actor.LandingSequence == 1, "Standing jump landing.");
                starts++;
            }
            foreach (var (slot, crouch, sprint) in new[]
            {
                (19, false, false), (19, true, false), (19, false, true), (35, false, true)
            })
            {
                var actor = Spawn(approach, team);
                actor.Loadout.Equip(slot);
                actor.SetMovementInput(acrossX ? 0 : direction, acrossX ? direction : 0, 0, crouch, sprint);
                var speed = crouch ? 3 : sprint ? 8.4 : 6;
                var elapsed = travel / (speed * actor.Loadout.MoveScale) + speed / 60;
                var summit = 0d;
                Advance(world, actor, ticks, elapsed, current =>
                {
                    Require(world.CanOccupy(current.X, current.Z) && current.Grounded,
                        $"Lost footing on {world.Key}/{team}/{slot} at {current.X:R},{current.Z:R}.");
                    Close(current.Y, world.GroundHeight(current.X, current.Z), "Feet left the ramp");
                    summit = Math.Max(summit, current.Y);
                });
                Close(summit, deck[1].StartY, $"Deck height in {world.Key}");
                Close(double.Hypot(actor.X - start.X, actor.Z - start.Z), travel, $"Bridge travel in {world.Key}");
                Require(actor.WallContactSequence == 0 && actor.LandingSequence == 0,
                    $"Spurious contact on {world.Key}/{team}.");
                traversals++;
            }
        }
    }
    return new { world.Key, world.MapRevision, starts, traversals, height = deck[1].StartY };
}
