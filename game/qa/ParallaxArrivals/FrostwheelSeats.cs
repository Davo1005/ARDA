using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    // The original market circuit uses one seat per team. Run the same approaches from every start.
    private static void MarketSeats(WorldDefinition world, BotNavigationMesh mesh, string web,
        string fileStem, string release, string serverSha256)
    {
        var path = Path.Combine(web, "assets", "maps", world.Key + ".json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(path));
        var coil = world.Key == "tokyo";
        (string Name, BotPoint Stop, int Cover)[] stops = coil
            ? [("Sealed letter", new(-3.51, -17.829), 0),
               ("Courier lockers", new(6.557, -20.093), 2),
               ("Parcel hold", new(5.226, 10.33), 1)]
            : [("Aid outpost", new(-13.33, -9.532), 0),
               ("Market wheel", new(-6.918, -13.779), 0),
               ("Press cycle", new(7.226, 16.555), 1)];
        var protections = new List<object>();
        var doorReturns = new List<object>();
        var eastLane = new List<object>();
        foreach (bool crouch in new[] { false, true })
        {
            var matrices = new List<object>();
            foreach (string team in new[] { "cyan", "amber" })
            {
                var lines = new int[8];
                var pulses = new int[8];
                for (int slot = 0; slot < 8; slot++)
                {
                    var player = new Player("Market runner", team, slot: slot);
                    player.Respawn(world);
                    var spawn = BotPoint.At(player);
                    for (int j = 0; j < 8; j++)
                    {
                        var rival = new Player("Opposing seat", team == "cyan" ? "amber" : "cyan", slot: j);
                        rival.Respawn(world);
                        var yaw = Math.Atan2(rival.X - player.X, rival.Z - player.Z);
                        player.SetMovementInput(0, 0, yaw, crouch, false);
                        rival.SetMovementInput(0, 0, yaw + Math.PI, crouch, false);
                        player.Move(1d / Rate, world);
                        rival.Move(1d / Rate, world);
                        if (mesh.Visible(BotPoint.At(player), BotPoint.At(rival), player.TorsoY, rival.TorsoY))
                            lines[slot]++;
                        if (world.PulseReaches(player, rival)) pulses[slot]++;
                        player.Respawn(world);
                    }
                    if (lines[slot] + pulses[slot] > 0)
                        throw new InvalidDataException($"Exposed seat {team} {slot + 1}, crouched {crouch}.");

                    var walker = new PublishedRouteWalker(world, mesh, player, crouch);
                    double Return()
                    {
                        walker.Walk(spawn, approach: true);
                        var error = BotPoint.At(player).Distance(spawn);
                        if (error > .003) throw new InvalidDataException("Market return missed its start.");
                        return Math.Round(error, 4);
                    }

                    if (!coil && slot == 0)
                    {
                        // Centre the player in the 1.05 m space between the deck and east wall.
                        // A raw 0.4 m mesh waypoint need not be centred in this lane.
                        var north = new BotPoint(17.475, -8);
                        var south = new BotPoint(17.475, -18);
                        walker.Walk(north, approach: true);
                        var start = BotPoint.At(player);
                        walker.Walk(south);
                        var end = BotPoint.At(player);
                        walker.Walk(north);
                        eastLane.Add(new { team, crouch, start, end, back = BotPoint.At(player), returnError = Return() });
                    }

                    var doors = new List<object>();
                    foreach (var door in map.RootElement.GetProperty("doors").EnumerateArray())
                    {
                        var delta = team == "cyan" ? .65 : -.65;
                        // Coil stores the axis along the opening, Frostwheel its normal.
                        var dx = coil ? (door.GetProperty("axis").GetString() == "z" ? delta : 0)
                                      : delta * door.GetProperty("normal")[0].GetDouble();
                        var dz = coil ? (door.GetProperty("axis").GetString() == "x" ? delta : 0)
                                      : delta * door.GetProperty("normal")[1].GetDouble();
                        var centre = new BotPoint(door.GetProperty("x").GetDouble(), door.GetProperty("z").GetDouble());
                        var entry = new BotPoint(centre.X - dx, centre.Z - dz);
                        walker.Walk(entry, approach: true);
                        walker.Walk(centre);
                        walker.Walk(new(centre.X + dx, centre.Z + dz));
                        var opposite = BotPoint.At(player);
                        walker.Walk(centre);
                        walker.Walk(entry);
                        doors.Add(new { id = door.GetProperty("id").GetString(), entry, opposite, returnError = Return() });
                    }

                    var shelterReturns = new List<object>();
                    foreach (var (name, stop, index) in stops)
                    {
                        var observation = walker.Inspect(name, stop, world.Frontline!.Cover[index]);
                        walker.Walk(stop);
                        shelterReturns.Add(new { observation, returnError = Return() });
                    }
                    doorReturns.Add(new { team, slot = slot + 1, crouch, spawn, doors, shelterReturns, walker.Ticks, walker.Replans });
                }
                matrices.Add(new { team, opposingSeatsPerStart = 8, lines, pulses });
            }
            protections.Add(new { crouch, matrices });
        }
        File.WriteAllText(fileStem + "-seats.json", JsonSerializer.Serialize(new
        {
            release, world = world.Key, world.MapRevision, serverSha256, tickRate = Rate, protections, doorReturns, eastLane
        }, Format));
    }
}
