using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static partial class Program
{
    private static readonly int[] Slots = [.. Enumerable.Range(18, 21)];
    private static readonly double[] ScaleSamples = [1, 1.5, 2, 2.5];
    private static int currentSlot;

    private static void Require(bool pass, string condition)
    {
        if (!pass) throw new InvalidDataException($"Slot {currentSlot}: {condition}");
    }

    private static void Main(string[] args)
    {
        if (args.Length != 2) throw new ArgumentException("Expected publication directory and report path.");
        static string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
        var assembly = Hash(typeof(Player).Assembly.Location);
        Require(assembly == Hash(Path.Combine(args[0], "PrismYard.Server.dll")), "different publication loaded");
        // The first cyan seat faces +Z. Console bots take the opposite seat.
        WorldDefinition Lane(double distance, bool wall = false) =>
            new(Path.Combine(args[0], "wwwroot"), "depot", "Lane", "qa-lane", Math.Max(distance + 2, 15),
                wall ? [new(0, distance / 2, 4, .2, 3)] : [],
                [new(0, 0, 0)], [new(0, distance, Math.PI)], null);

        var close = Lane(1.5);
        var wall = Lane(1.5, true);
        var far = Lane(100);
        var botLane = Lane(20);
        var profiles = new List<object>();
        var guns = Slots.Where(DeviceCatalog.IsFirearm).ToArray();
        var knives = Slots.Where(DeviceCatalog.IsKnife).ToArray();
        Require(guns.Length == 17 && knives.Length == 4 && guns.Select(FirearmProfile.For).Distinct().Count() == 17,
            "inventory profiles");
        Require(FirearmProfile.For(18) == new FirearmProfile(10, 950, 310, false, 46, 17, .012) &&
            FirearmProfile.For(19) == new FirearmProfile(12, 1200, 220, true, 50, 28, .009), "starting pair");
        Cooldowns(close);
        foreach (var slot in knives)
        {
            currentSlot = slot;
            foreach (var lane in new[] { close, wall, far })
            {
                var d = new Duel(lane, slot);
                d.Reload();
                d.Fire();
                Require(d.Gear.ActiveMagazine is null && d.State.GetProperty("longAmmo").ValueKind == JsonValueKind.Null &&
                    d.Gear.MoveScale == 1.18 && d.Gear.PulseSequence == (lane == close ? 1 : 0), "knife reach or load");
            }
        }
        foreach (var slot in guns)
        {
            currentSlot = slot;
            var p = FirearmProfile.For(slot);
            Require(p.Capacity >= 3 && p.ReloadMs > p.CadenceMs && p.CadenceMs > 0 &&
                p.Spread > 0 && p.FullRange > 0 && p.Strength is > 0 and < 150, "profile bounds");
            Ammo(close, slot, p);
            Aim(far, slot, p);
            Cover(wall, slot);
            var damage = ScaleSamples.Select(scale => Hit(Lane(p.FullRange * scale), slot)).ToArray();
            Require(damage[0] == p.Strength && damage[1] == (int)Math.Round(p.Strength * .825) &&
                damage[2] == (int)Math.Round(p.Strength * .65) && damage[2] == damage[3], "range bands");
            var botDamage = Bot(botLane, slot, p);
            var movingBotHit = MovingBot(botLane, slot, p);
            profiles.Add(new
            {
                slot, p.Capacity, p.ReloadMs, p.CadenceMs, p.Automatic, p.FullRange, p.Spread,
                damage, botDamage, movingBotHit
            });
        }
        currentSlot = DeviceCatalog.DefaultMatchSlot;
        ValidateCommands(close);
        var report = new
        {
            assembly,
            cooldownPairs = Slots.Length * Slots.Length,
            knives,
            automatic = guns.Count(slot => FirearmProfile.For(slot).Automatic),
            depletionShots = guns.Sum(slot => FirearmProfile.For(slot).Capacity * 3),
            rangeScales = ScaleSamples,
            aimStates = Stances.Select(s => s.Name),
            profiles
        };
        File.WriteAllText(args[1], JsonSerializer.Serialize(report, new JsonSerializerOptions
        {
            PropertyNamingPolicy = JsonNamingPolicy.CamelCase
        }) + "\n");
        Console.WriteLine($"Passed {guns.Length} firearm and {knives.Length} knife checks, {report.cooldownPairs} swap pairs.");
    }

    private static void ValidateCommands(WorldDefinition world)
    {
        var waiting = new GameRoom("waiting", world, 1);
        var alone = waiting.TryJoin("One")!;
        waiting.Apply(alone, new("pulse", null, null, null));
        Require(alone.Loadout.PulseSequence == 0 && alone.Loadout.ActiveMagazine!.Loaded == 12, "waiting room trigger");

        var game = new Duel(world, 18, mode: "gun-game");
        Require(game.Gear.ActiveSlot == 19, "manual progression skip");
        for (var i = 0; i < 3; i++) game.Fire(500);
        Require(game.Gear.ActiveSlot == 18 && game.Gear.Xp == 1, "default progression");

        var d = new Duel(world, 19);
        var guard = new FairPlayGuard(TimeProvider.System);
        var pulse = new ClientCommand("pulse", null, null, null, Sequence: 2);
        d.Send(pulse with { Sequence = 1, ExtraFields = new() { ["damage"] = JsonSerializer.SerializeToElement(500) } }, guard);
        Require(d.Loss == 0 && d.Mag.Loaded == 12, "client damage claim");
        d.Send(pulse, guard);
        d.Tick(500);
        d.Send(pulse, guard);
        Require(d.Gear.PulseSequence == 1 && d.Mag.Loaded == 11 && d.Loss == 50, "stale command replay");
    }
}
