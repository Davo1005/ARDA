using System.Text.Json;
using PrismYard.Server;

internal static class FerryCover
{
    internal static void Capture(string web, string output)
    {
        var world = new WorldCatalog(web).Get("stockholm");
        var mesh = BotNavigationMesh.Load(world).GetAwaiter().GetResult();
        // Supply only the initial feet. Movement, targeting and bot sight all use the live layout.
        var staging = new WorldDefinition(web, world.Key, "Rime Ferry", world.MapId, world.HalfSize,
            world.Blocks, [new(-23, -9.25, Math.PI / 2)], [new(-18, -7.25, Math.PI)], null, world.WalkSurfaces);
        var samples = new List<object>();
        foreach (var crouch in new[] { false, true })
        {
            var viewer = new Player("Observer", "cyan");
            var target = new Player("Courier", "amber");
            viewer.Respawn(staging);
            target.Respawn(staging);
            target.SetMovementInput(1, 0, Math.PI, crouch, false);
            var occluded = false;
            for (var tick = 0; tick <= 180; tick++)
            {
                if (!world.CanOccupy(viewer.X, viewer.Z) || !world.CanOccupy(target.X, target.Z))
                    throw new InvalidOperationException($"Invalid ferry pose on tick {tick}.");
                viewer.SetInput(0, 0, Math.Atan2(target.X - viewer.X, target.Z - viewer.Z));
                var hit = world.PulseReaches(viewer, target);
                var sees = mesh.Visible(BotPoint.At(viewer), BotPoint.At(target), viewer.TorsoY, target.TorsoY);
                if (hit != sees || (tick == 0 && !hit) || (occluded && hit))
                    throw new InvalidOperationException($"Unexpected ferry sight on tick {tick}.");
                var end = target.Z <= -10.5;
                if (tick == 0 || tick % (crouch ? 8 : 4) == 0 || (!occluded && !hit) || end)
                    samples.Add(new { tick, viewer = Pose(viewer), target = Pose(target), hit, sees, end });
                occluded = !hit;
                if (end) break;
                target.Move(1d / 60, world);
            }
            if (!occluded || target.Z > -10.5)
                throw new InvalidOperationException("The courier did not reach ferry cover.");
        }
        var options = new JsonSerializerOptions(JsonSerializerDefaults.Web);
        File.WriteAllText(output, JsonSerializer.Serialize(new { world.Key, world.MapRevision, samples }, options));
    }

    private static object Pose(Player actor) => new
    {
        id = actor.Team, actor.Team, actor.Model, actor.X, actor.Y, actor.Z, actor.Yaw,
        actor.Grounded, actor.Crouching, actor.Loadout.ActiveSlot
    };
}
