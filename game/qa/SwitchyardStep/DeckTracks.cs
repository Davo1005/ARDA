using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    // Reuse the signed opening racer, including its precise team mark offset and steering.
    internal static async Task WriteStepTracks(WorldDefinition world, string output)
    {
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        var mesh = await BotNavigationMesh.Load(world);
        var result = new SortedDictionary<string, List<double[]>>();
        foreach (var team in new[] { "cyan", "amber" })
        for (int slot = 0; slot < 8; slot++)
        foreach (bool markA in new[] { true, false })
        {
            var racer = new Racer(world, deck, team, slot, markA);
            var samples = new List<double[]>();
            result.Add($"{team[0]}{slot + 1}-{(markA ? "A" : "B")}", samples);
            for (int tick = 0; tick < 2400; tick++)
            {
                if (tick > 0) racer.Move(world, mesh, deck, tick);
                samples.Add([racer.Body.X, racer.Body.Y, racer.Body.Z]);
                if (racer.Entered.HasValue) break;
            }
            if (!racer.Entered.HasValue) throw new InvalidDataException("Deck entry timed out.");
        }
        File.WriteAllText(output, JsonSerializer.Serialize(result));
    }
}
