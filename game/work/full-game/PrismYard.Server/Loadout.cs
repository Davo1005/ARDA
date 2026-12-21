using System.Diagnostics;

namespace PrismYard.Server;

internal sealed class Loadout
{
    public const int FullHealth = 100;
    public const int FullArmor = 50;
    private const double FeedbackSeconds = 0.35;
    private double pushX;
    private double pushZ;
    private long? utilityUsedAt;
    private readonly Dictionary<int, TimeSpan> orbReadyAt = [];
    private long speedChangedAt;
    private double speedScale = 1;

    private readonly Dictionary<int, WeaponMagazine> magazines = [];
    public int ActiveSlot { get; private set; } = DeviceCatalog.DefaultMatchSlot;

    // Distinguish a second visit to the same slot while the first is still on screen.
    public int EquipSequence { get; private set; }

    public WeaponMagazine? ActiveMagazine
    {
        get
        {
            if (!DeviceCatalog.IsFirearm(ActiveSlot)) return null;
            if (!magazines.TryGetValue(ActiveSlot, out var magazine))
                magazines.Add(ActiveSlot, magazine = new WeaponMagazine(FirearmProfile.For(ActiveSlot)));
            return magazine;
        }
    }

    public string DeviceKey => DeviceCatalog.Get(ActiveSlot).Key;
    public double MoveScale
    {
        get
        {
            var effect = speedScale != 1 && Stopwatch.GetElapsedTime(speedChangedAt).TotalSeconds < 2 ? speedScale : 1;
            return DeviceCatalog.IsKnife(ActiveSlot) ? effect * 1.18 : effect;
        }
    }
    public int Hp { get; private set; } = FullHealth;
    public int Armor { get; private set; } = FullArmor;
    public int Xp { get; private set; }
    public int PulseSequence { get; private set; }
    public bool UtilityReady => utilityUsedAt is not long last || Stopwatch.GetElapsedTime(last).TotalMilliseconds >= 750;
    public int ChimeBeat { get; private set; }
    public string? LanternHitType { get; private set; }
    public WeaponPulseCadence WeaponCadence { get; } = new();
    public string PulseColor { get; private set; } = "#64E8FF";
    public double Feedback { get; private set; }

    public void Equip(int slot)
    {
        if (slot != ActiveSlot && DeviceCatalog.IsMatchSlot(slot))
        {
            ActiveMagazine?.CancelReload();
            ActiveSlot = slot;
            EquipSequence++;
        }
    }

    public int EmitPulse(double yaw)
    {
        PulseSequence++;
        var device = DeviceCatalog.Get(ActiveSlot);
        PulseColor = device.Color;
        Feedback = 1;
        var (sin, cos) = Math.SinCos(yaw);
        // Restart a small backward nudge on each pulse. Repeated inputs cannot stack its speed.
        pushX = device.DirectPulseStrength > 0 ? -sin : 0;
        pushZ = device.DirectPulseStrength > 0 ? -cos : 0;
        return device.DirectPulseStrength;
    }

    public bool TryUseUtility(double yaw)
    {
        if (!UtilityReady)
        {
            return false;
        }
        utilityUsedAt = Stopwatch.GetTimestamp();
        EmitPulse(yaw);
        return true;
    }

    public void RestoreArmor(int amount) => Armor = Math.Min(FullArmor, Armor + amount);

    public bool IsOrbReady(TimeSpan now) => ActiveSlot is 16 or 17 && now >= orbReadyAt.GetValueOrDefault(ActiveSlot);

    public bool TryUseOrb(TimeSpan now)
    {
        if (!IsOrbReady(now)) return false;
        orbReadyAt[ActiveSlot] = now + TimeSpan.FromSeconds(6);
        return true;
    }
    public void RestoreHealth(int amount) => Hp = Math.Min(FullHealth, Hp + amount);

    public void SetMoveScale(double scale)
    {
        speedScale = scale;
        speedChangedAt = Stopwatch.GetTimestamp();
    }

    public (double X, double Z) AdvanceFeedback(double seconds)
    {
        var elapsed = Math.Min(seconds, Feedback * FeedbackSeconds);
        var previous = Feedback;
        Feedback = Math.Max(0, Feedback - seconds / FeedbackSeconds);
        var distance = elapsed * (previous + Feedback) / 2;
        return (pushX * distance, pushZ * distance);
    }

    public bool AbsorbPulse(int strength)
    {
        var absorbed = Math.Min(Armor, strength);
        Armor -= absorbed;
        Hp = Math.Max(0, Hp - (strength - absorbed));
        return Hp == 0;
    }

    public void AwardDefeat() => Xp++;

    public int NextChimeStrength()
    {
        ChimeBeat = ChimeBeat % 3 + 1;
        return ChimeBeat == 3 ? 20 : 10;
    }

    public int RecordLanternHit(bool moving)
    {
        LanternHitType = moving ? "moving" : "still";
        return moving ? 10 : 18;
    }

    public void RestoreOnSpawn()
    {
        magazines.Clear();
        EquipSequence = 0;
        ActiveSlot = DeviceCatalog.DefaultMatchSlot;
        Hp = FullHealth;
        Armor = FullArmor;
        Feedback = 0;
        speedScale = 1;
        utilityUsedAt = null;
        ChimeBeat = 0;
        LanternHitType = null;
    }
}
