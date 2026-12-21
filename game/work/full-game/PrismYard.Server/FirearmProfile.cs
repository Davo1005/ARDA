namespace PrismYard.Server;

// These are fictional game parameters. Range is in world units and spread is in radians.
// Use stable inventory slots so skins and saved equipment continue to resolve.
internal sealed record FirearmProfile(int Capacity, int ReloadMs, int CadenceMs, bool Automatic,
    int Strength, double FullRange, double Spread)
{
    private static readonly FirearmProfile[] Profiles =
    [
        // Slot 18 starts the playable firearm inventory.
        new(10,  950, 310, false, 46, 17, .012),
        new(12, 1200, 220, true,  50, 28, .009),
        new( 6, 1450, 520, false, 78, 23, .013),
        new( 7, 1580, 510, false, 84,  7, .024),
        new(14, 1320, 240, true,  51, 30, .008),
        new( 8, 1250, 430, false, 64, 22, .015),
        new(18, 1100, 165, true,  36, 15, .013),
        new(15, 1030, 260, false, 40, 16, .014),
        new(16, 1160, 195, true,  42, 17, .012),
        new( 5, 1780, 820, false, 98, 48, .006),
        new(18, 1140, 170, true,  37, 14, .014),
        new(15, 1270, 210, true,  46, 24, .010),
        new(16, 1350, 225, true,  48, 26, .011),
        new(11,  920, 315, false, 47, 16, .012),
        new(22, 1430, 160, true,  33, 13, .016),
        new(12, 1350, 250, true,  54, 26, .012),
        new(17, 1050, 155, true,  34, 12, .017)
    ];

    internal static FirearmProfile For(int slot) => DeviceCatalog.IsFirearm(slot)
        ? Profiles[slot - 18]
        : throw new ArgumentOutOfRangeException(nameof(slot), slot, "A firearm profile requires a playable firearm.");

    internal static string Accuracy(Player shooter)
    {
        if (!shooter.Grounded) return "airborne";
        var (x, z) = shooter.WalkVelocity;
        // Recoil displaces the body but does not count as movement input.
        if (x * x + z * z > .01)
        {
            return shooter.Sprinting ? "sprinting" : "moving";
        }
        return shooter.Crouching ? "braced" : "steady";
    }

    internal double ShotYaw(Player shooter)
    {
        var scale = Accuracy(shooter) switch
        {
            "airborne" => 2.5,
            "sprinting" => 1.9,
            "moving" => 1,
            "braced" => 0,
            _ => shooter.Loadout.ActiveMagazine?.BurstLength > 1 ? .28 : 0
        };
        // The server advances the pattern only on an accepted pulse.
        ReadOnlySpan<double> pattern = [1, -.66, .5, -1, .72, -.45];
        var index = (int)((uint)(shooter.Loadout.PulseSequence - 1) % (uint)pattern.Length);
        return shooter.Yaw + Spread * scale * pattern[index];
    }

    internal int Damage(double distance)
    {
        var beyond = Math.Clamp((distance - FullRange) / FullRange, 0, 1);
        return (int)Math.Round(Strength * (1 - .35 * beyond));
    }
}
