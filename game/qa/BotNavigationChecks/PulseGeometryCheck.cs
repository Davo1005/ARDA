using System.Text.Json;
using PrismYard.Server;

internal static class PulseGeometryCheck
{
    internal static IReadOnlyList<string> Run(string root)
    {
        var passed = new List<string>();
        var geometry = new FrontlineLayout(
            [new(0, 0, .5, .5, 2.55)],
            [new(-3, 0, 2, 4, "x", 0, 1.6), new(0, 0, 4, 4, "x", 1.6, 1.6), new(3, 0, 2, 4, "x", 1.6, 0)]);
        var world = new WorldDefinition(root, "depot", "Trace fixture", "prism-yard-tram-depot", 15,
            [new(8, 0, 1, 1, .1)], [new(1.6,-3,0),new(-1.5,0,Math.PI/2)],
            [new(1.6,3,Math.PI),new(1.5,0,-Math.PI/2)], null, frontline:geometry);
        var mesh = BotNavigationMesh.Load(world).GetAwaiter().GetResult();
        foreach (var dir in new[] {-1,1})
        {
            var hit = world.TracePulse(-6 * dir,.8,1,dir,0,0,12);
            Require(hit is { } ramp && Math.Abs(ramp.Distance - 3) < 1e-8, $"interior ramp intersection {dir}");
            Require(world.TracePulse(-6 * dir,2,1,dir,0,0,12) == null, $"above both ramps {dir}");
            var descending = world.TracePulse(-6 * dir,3,1,dir,0,-.25,12);
            Require(descending is { } surface && Math.Abs(surface.Distance - 5.6) < 1e-8, $"descending ray meets deck {dir}");
            Require(world.TracePulse(8,4,-4 * dir,0,dir,0,8) is { } legacy && legacy.Y == .1, $"legacy block {dir}");
        }
        for (var slot = 0; slot < 2; slot++)
        {
            var first = new Player("a", "cyan", slot:slot);
            var second = new Player("b", "amber", slot:slot);
            first.Respawn(world);
            second.Respawn(world);
            foreach (var (from,to) in new[] {(first,second),(second,first)})
            {
                Require(world.PulseReaches(from,to) == (slot == 1), $"actual standing pulse {slot} {from.Team}");
                Require(mesh.Visible(BotPoint.At(from),BotPoint.At(to),from.TorsoY,to.TorsoY) == (slot == 1), $"standing bot sight {slot} {from.Team}");
                from.SetMovementInput(0,0,from.Yaw,true,false);
                to.SetMovementInput(0,0,to.Yaw,true,false);
                Require(!world.PulseReaches(from,to) && !mesh.Visible(BotPoint.At(from),BotPoint.At(to),from.TorsoY,to.TorsoY), $"crouched behind cover {slot} {from.Team}");
                from.SetInput(0,0,from.Yaw);
                to.SetInput(0,0,to.Yaw);
            }
        }
        var room = new GameRoom("trace",world,1);
        var cyan = room.TryJoin("visitor")!;
        var amber = room.TryJoin("peer")!;
        foreach (var player in new[] {cyan,amber})
        {
            room.Apply(player,new ClientCommand("pulse",null,null,null));
            JsonElement? impact = null;
            while (player.Outbox.TryRead(out var message))
            {
                using var json = JsonDocument.Parse(message);
                if (!json.RootElement.TryGetProperty("players",out var players)) continue;
                var shot = players.EnumerateArray().Single(p => p.GetProperty("id").GetString() == player.Id).GetProperty("lastLongUse");
                if (shot.ValueKind == JsonValueKind.Object) impact = shot.Clone();
            }
            var expectedZ = player.Team == "cyan" ? -2 : 2;
            Require(impact is { } use && use.GetProperty("outcome").GetString() == "miss" &&
                Math.Abs(use.GetProperty("z").GetDouble() - expectedZ) < 1e-8 &&
                Math.Abs(use.GetProperty("y").GetDouble() - player.TorsoY) < 1e-8, $"miss endpoint on actual deck face {player.Team}");
        }
        return passed;

        void Require(bool condition, string name)
        {
            if (!condition) throw new InvalidOperationException($"Pulse geometry check failed: {name}");
            passed.Add(name);
        }
    }
}
