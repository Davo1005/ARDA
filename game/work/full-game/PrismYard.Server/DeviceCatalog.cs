namespace PrismYard.Server;

internal sealed record DeviceDefinition(int Slot, string Key, string Color, bool IsWeapon = false, bool CanUse = true, int DirectPulseStrength = 0, int? ExpansionRuleSlot = null)
{
    public string BaseSkinId { get; } = Key + "-base";
    public string? WeaponId => IsWeapon ? Key : null;
}

internal static class DeviceCatalog
{
    internal const int DefaultMatchSlot = 19; // M4A4
    internal static bool IsFirearm(int slot) => slot is >= 18 and <= 34;
    internal static bool IsKnife(int slot) => slot is >= 35 and <= 38;
    internal static bool IsMatchSlot(int slot) => IsFirearm(slot) || IsKnife(slot);

    private const int CompactPulseStrength = 50;
    private static readonly DeviceDefinition[] Devices =
    [
        new(1, "long-emitter", "#64E8FF", IsWeapon: true, DirectPulseStrength: 25),
        new(2, "compact-emitter", "#C59AFF", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(3, "shield-weave", "#62E5B2"),
        new(4, "bloom-lens", "#FF93CA"),
        new(5, "glide-ribbon", "#FFE267"),
        new(6, "orbit-fan", "#FF965E"),
        new(7, "tempo-dial", "#94F26D"),
        new(8, "stasis-bell", "#88A8FF"),
        new(9, "echo-prism", "#CDEC99", IsWeapon: true),
        new(10, "chime-loom", "#E7BE8E", IsWeapon: true),
        new(11, "mosaic-halo", "#FFAD72", IsWeapon: true),
        new(12, "lunar-shuttle", "#A9CEFF", IsWeapon: true),
        new(13, "chorus-knot", "#E3A1DE", IsWeapon: true),
        new(14, "lantern-fold", "#FFE689", IsWeapon: true),
        new(15, "gleam-knife", "#E6FAFF", ExpansionRuleSlot: 15),
        new(16, "tint-orb", "#F08EC3", ExpansionRuleSlot: 16),
        new(17, "aegis-orb", "#81E4D1", ExpansionRuleSlot: 17),
        new(18, "five-seven", "#626867", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(19, "m4a4", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(20, "r8-revolver", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(21, "xm1014", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(22, "aug", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(23, "desert-eagle", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(24, "mp5-sd", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(25, "tec-9", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(26, "ump-45", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(27, "awp", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(28, "mp7", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(29, "famas", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(30, "galil-ar", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(31, "p250", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(32, "p90", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(33, "ak-47", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(34, "mac-10", "#69716E", IsWeapon: true, DirectPulseStrength: CompactPulseStrength),
        new(35, "chroma-crescent", "#69716E", IsWeapon: true, ExpansionRuleSlot: 15),
        new(36, "chroma-sail", "#69716E", IsWeapon: true, ExpansionRuleSlot: 15),
        new(37, "chroma-spire", "#69716E", IsWeapon: true, ExpansionRuleSlot: 15),
        new(38, "chroma-fold", "#69716E", IsWeapon: true, ExpansionRuleSlot: 15)
    ];

    public static bool Supports(int slot) => slot >= 1 && slot <= Devices.Length;
    public static int SlotCount => Devices.Length;
    public static DeviceDefinition Get(int slot) => Devices[slot - 1];
}
