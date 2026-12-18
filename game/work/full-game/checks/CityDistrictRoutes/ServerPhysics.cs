using System.Reflection;

// Evaluate the selected build's internal movement methods without changing that build.
internal sealed class ServerPhysics
{
    private const BindingFlags Members = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static;
    private delegate double GroundSweep(double start, double end, double across, bool alongX, double feetY, out bool drop);
    private readonly MethodInvoker sweepWall;
    private readonly bool sweepUsesFeet;
    private readonly GroundSweep? sweepGround;
    private readonly Type playerType;
    internal object World { get; }
    internal Func<double, double, bool> CanOccupy { get; }
    internal Func<double, double, double> GroundHeight { get; }
    internal double Radius { get; }
    internal double HalfSize => Property<double>(World, "HalfSize");

    internal ServerPhysics(string dll, string webRoot, string key)
    {
        var server = Assembly.LoadFrom(dll);
        Type ServerType(string name) => server.GetType("PrismYard.Server." + name, throwOnError: true)!;
        var catalog = Activator.CreateInstance(ServerType("WorldCatalog"), webRoot)!;
        World = catalog.GetType().GetMethod("Get")!.Invoke(catalog, [key])!;
        var definition = World.GetType();
        CanOccupy = definition.GetMethod("CanOccupy")!.CreateDelegate<Func<double, double, bool>>(World);
        GroundHeight = definition.GetMethod("GroundHeight")?.CreateDelegate<Func<double, double, double>>(World)
            ?? ((_, _) => 0d);
        sweepGround = definition.GetMethod("SweepGround", Members)?.CreateDelegate<GroundSweep>(World);
        var arena = ServerType("Arena");
        Radius = (double)arena.GetField("PlayerRadius")!.GetRawConstantValue()!;
        var axisMethod = arena.GetMethod("SweepPlayerAxis", Members) ?? arena.GetMethod("SweepAxis", Members)!;
        sweepUsesFeet = axisMethod.GetParameters().Length == 6;
        sweepWall = MethodInvoker.Create(axisMethod);
        playerType = ServerType("Player");
    }

    internal static T Property<T>(object target, string name) =>
        (T)target.GetType().GetProperty(name)!.GetValue(target)!;

    internal bool CanWalkEdge(double x, double z, double destination, bool alongX)
    {
        var start = alongX ? x : z;
        var across = alongX ? z : x;
        var feet = GroundHeight(x, z);
        object?[] arguments = sweepUsesFeet ? [start, destination, across, alongX, World, feet]
            : [start, destination, across, alongX, World];
        var end = (double)sweepWall.Invoke(null, arguments.AsSpan())!;
        if (end != destination)
        {
            return false;
        }
        return sweepGround == null || sweepGround(start, end, across, alongX, feet, out _) == end;
    }

    internal SimulatedPlayer Spawn(string team = "cyan", int slot = 0)
    {
        var constructor = playerType.GetConstructors().Single();
        var model = constructor.GetParameters()[2].DefaultValue;
        var player = constructor.Invoke(["District check", team, model, slot]);
        playerType.GetMethod("Respawn")!.Invoke(player, [World]);
        return new SimulatedPlayer(player, World);
    }
}

internal readonly record struct Position(double X, double Y, double Z);

internal sealed class SimulatedPlayer(object player, object world)
{
    private readonly Action<double, double, double> input = player.GetType().GetMethod("SetInput")!
        .CreateDelegate<Action<double, double, double>>(player);
    private readonly MethodInvoker move = MethodInvoker.Create(player.GetType().GetMethod("Move")!);
    private readonly Func<bool> jump = player.GetType().GetMethod("TryJump")!.CreateDelegate<Func<bool>>(player);
    private object Actor => player;
    internal bool PulseReaches(SimulatedPlayer target) =>
        (bool)world.GetType().GetMethod("PulseReaches")!.Invoke(world, [player, target.Actor])!;

    internal Position Feet => new(ServerPhysics.Property<double>(player, "X"), ServerPhysics.Property<double>(player, "Y"),
        ServerPhysics.Property<double>(player, "Z"));
    internal bool Grounded => ServerPhysics.Property<bool>(player, "Grounded");
    internal int Landings => ServerPhysics.Property<int>(player, "LandingSequence");
    internal void SetStanceInput(double forward, double strafe, bool crouch, bool sprint) =>
        player.GetType().GetMethod("SetMovementInput")!.Invoke(player, [forward, strafe, 0d, crouch, sprint]);

    internal (bool Crouching, bool Sprinting) Stance => (ServerPhysics.Property<bool>(player, "Crouching"),
        ServerPhysics.Property<bool>(player, "Sprinting"));

    internal void Equip(int slot)
    {
        var loadout = ServerPhysics.Property<object>(player, "Loadout");
        loadout.GetType().GetMethod("Equip")!.Invoke(loadout, [slot]);
    }

    internal void Input(double forward, double yaw) => input(forward, 0, yaw);
    internal void Tick() => move.Invoke(player, 1d / 60, world);
    internal bool Jump() => jump();
}
