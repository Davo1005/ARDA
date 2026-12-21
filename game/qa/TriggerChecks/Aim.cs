using PrismYard.Server;

internal static partial class Program
{
    private static readonly (string Name, double Scale)[] Stances =
        [("steady", 0), ("braced", 0), ("moving", 1), ("sprinting", 1.9), ("airborne", 2.5)];

    private static int Hit(WorldDefinition lane, int slot)
    {
        var d = new Duel(lane, slot);
        d.Fire();
        var shot = d.State.GetProperty("lastLongUse");
        Require(shot.GetProperty("targetId").GetString() == d.Target.Id &&
            shot.GetProperty("outcome").GetString() == "hit" && shot.GetProperty("slot").GetInt32() == slot &&
            d.Target.Loadout.Armor == Math.Max(0, Loadout.FullArmor - d.Loss), "hit accounting");
        return d.Loss;
    }

    private static void Cover(WorldDefinition wall, int slot)
    {
        var d = new Duel(wall, slot);
        d.Fire();
        var shot = d.State.GetProperty("lastLongUse");
        Require(d.Loss == 0 && shot.GetProperty("outcome").GetString() == "miss" &&
            Math.Abs(shot.GetProperty("z").GetDouble() - .65) < 1e-8, "blocked endpoint");
    }

    private static void Aim(WorldDefinition far, int slot, FirearmProfile p)
    {
        foreach (var (stance, scale) in Stances)
        {
            var d = new Duel(far, slot);
            d.Send(new("input", stance is "moving" or "sprinting" ? 1 : 0, 0, 0,
                Crouch: stance == "braced", Sprint: stance == "sprinting"));
            if (stance == "airborne") d.Send(new("jump", null, null, null));
            d.Fire(50, travel: 50);
            var state = d.State;
            Require(FirearmProfile.Accuracy(d.Source) == stance &&
                state.GetProperty("longAmmo").GetProperty("accuracy").GetString() == stance, stance);
            var yaw = p.ShotYaw(d.Source);
            Require(Math.Abs(yaw - p.Spread * scale) < 1e-10 && d.Source.Yaw == 0 &&
                far.PulseReaches(d.Source, d.Target) && far.PulseReaches(d.Source, d.Target, yaw) == (scale == 0),
                $"{stance} opening yaw");
            var shot = state.GetProperty("lastLongUse");
            if (scale == 0)
            {
                Require(d.Loss == p.Damage(100), $"{stance} centered hit");
                d.Target.Loadout.RestoreOnSpawn();
                d.Fire(p.CadenceMs - 1);
                Require(d.Gear.PulseSequence == 1 && d.Mag.BurstLength == 1, "blocked burst");
                d.Fire(1);
                var expectedYaw = stance == "steady" ? -.66 * p.Spread * .28 : 0;
                Require(Math.Abs(p.ShotYaw(d.Source) - expectedYaw) < 1e-10 && d.Mag.BurstLength == 2 &&
                    (d.Loss > 0) == (Math.Abs(Math.Sin(expectedYaw) * 100) <= Arena.PlayerRadius), "second pulse");
                d.Target.Loadout.RestoreOnSpawn();
                d.Fire(p.CadenceMs * 2);
                Require(d.Mag.BurstLength == 1 && p.ShotYaw(d.Source) == 0 && d.Loss > 0, "settled shot");
            }
            else
            {
                var endpoint = Math.Atan2(shot.GetProperty("x").GetDouble() - d.Source.X,
                    shot.GetProperty("z").GetDouble() - d.Source.Z);
                Require(d.Loss == 0 && shot.GetProperty("outcome").GetString() == "miss" &&
                    Math.Abs(endpoint - yaw) < 1e-10, $"{stance} miss trace");
            }
        }
    }

    private static bool MovingBot(WorldDefinition lane, int slot, FirearmProfile p)
    {
        var d = new Duel(lane, slot, bot: true);
        d.Tick(0);
        d.Tick(600, travel: 50);
        Require(d.Gear.PulseSequence == 1 && FirearmProfile.Accuracy(d.Source) == "moving", "moving bot");
        var distance = double.Hypot(d.Target.Z - d.Source.Z, d.Target.X - d.Source.X);
        var hit = Math.Abs(Math.Sin(p.Spread) * distance) <= Arena.PlayerRadius;
        Require(d.Loss == (hit ? p.Damage(distance) : 0), "moving bot spread");
        return hit;
    }

    private static int Bot(WorldDefinition lane, int slot, FirearmProfile p)
    {
        var d = new Duel(lane, slot, bot: true);
        d.Tick(0);
        d.Tick(599);
        Require(d.State.GetProperty("isBot").GetBoolean() && d.Gear.PulseSequence == 0, "bot anticipates target");
        d.Tick(1);
        var damage = d.Loss;
        Require(damage == p.Damage(20) && d.Mag.Loaded == p.Capacity - 1, "bot falloff");
        // The first seat thinks every 680 ms. Slower profiles must wait an extra action.
        for (int i = 1; i < p.Capacity; i++)
        {
            d.Target.Loadout.RestoreOnSpawn();
            int prior = d.Gear.PulseSequence;
            d.Tick(680);
            if (p.CadenceMs > 680)
            {
                Require(d.Gear.PulseSequence == prior && d.Loss == 0, "bot global cooldown");
                d.Tick(680);
            }
            Require(d.Gear.PulseSequence == prior + 1 && d.Mag.Loaded == p.Capacity - i - 1 && d.Loss == damage, "bot follow-up");
        }
        d.Tick(680);
        Require(d.Mag.Reloading && d.Mag.Reserve == 2 * p.Capacity, "bot reloads empty magazine");
        d.Tick(p.ReloadMs - 1);
        Require(d.Mag.Reloading && d.Mag.Loaded == 0, "bot early transfer");
        d.Tick(1);
        Require(!d.Mag.Reloading && d.Mag.Loaded == p.Capacity && d.Mag.Reserve == p.Capacity, "bot transfer");
        d.Target.Loadout.RestoreOnSpawn();
        d.Tick(680);
        Require(d.Gear.PulseSequence == p.Capacity + 1 && d.Loss == damage, "bot resumes fire");
        return damage;
    }
}
