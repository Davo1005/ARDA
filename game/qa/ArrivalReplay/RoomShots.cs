using PrismYard.Server;

internal static partial class OpeningRaces
{
    private sealed record Motion(double Forward, double Strafe, double Yaw)
    {
        internal static Motion Capture(Player p) => new(OpeningRaces.Forward(p), OpeningRaces.Strafe(p), p.Yaw);
        internal void Advance(Player p, WorldDefinition world)
        {
            p.SetInput(Forward, Strafe, Yaw);
            p.Move(1d / Rate, world);
        }
    }

    private static object SampleRoom(WorldDefinition world, Player signedCyan, Player signedAmber,
        List<(Motion C, Motion A)> tape, string roster, string? omit = null,
        Dictionary<string, object>? walkingPoses = null)
    {
        var room = new StationaryDamageRoom(world, _ => "fitter");
        string cyanId = $"c{signedCyan.Slot + 1}";
        string amberId = $"a{signedAmber.Slot + 1}";
        if (roster == "duel")
            foreach (string team in new[] { "c", "a" })
                for (int seat = 1; seat <= 8; seat++)
                {
                    string id = team + seat;
                    if (id != cyanId && id != amberId)
                        room.OmitBeforeFirstShot(id);
                }
        if (omit != null)
            room.OmitBeforeFirstShot(omit);
        var c = room[cyanId];
        var a = room[amberId];
        foreach (var tick in tape)
        {
            tick.C.Advance(c, world);
            tick.A.Advance(a, world);
        }
        if (c.X != signedCyan.X || c.Y != signedCyan.Y || c.Z != signedCyan.Z || c.Yaw != signedCyan.Yaw ||
           a.X != signedAmber.X || a.Y != signedAmber.Y || a.Z != signedAmber.Z || a.Yaw != signedAmber.Yaw)
            throw new InvalidDataException("Physical GameRoom motion differs from signed race");
        if (walkingPoses != null)
        {
            walkingPoses.Add(cyanId, Pose(c, cyanId));
            walkingPoses.Add(amberId, Pose(a, amberId));
        }
        string? cyanRecipient = room.FireAt(c, Math.Atan2(a.X - c.X, a.Z - c.Z), false);
        string? amberRecipient = room.FireAt(a, Math.Atan2(c.X - a.X, c.Z - a.Z), false);
        return new
        {
            acceptedShots = 2,
            cyanRecipient,
            amberRecipient,
            otherRecipientPoses = new[] { cyanRecipient, amberRecipient }.OfType<string>().Where(id => id != cyanId && id != amberId).Distinct().ToDictionary(id => id, id => Pose(room[id], id))
        };
    }
}
