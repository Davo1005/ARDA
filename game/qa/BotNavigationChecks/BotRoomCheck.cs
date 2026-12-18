using System.Diagnostics;
using System.Text.Json;
using PrismYard.Server;

internal static class BotRoomCheck
{
    internal static async Task<object> Run(WorldDefinition world, string mode, int teamSize = 2)
    {
        var botCount = teamSize * 2 - 1;
        var room = new GameRoom("nav-check", world, teamSize, mode:mode);
        var host = room.TryJoin("Navigation host") ?? throw new InvalidOperationException("Host join failed");
        room.Apply(host, new ClientCommand("console", null, null, null, Command:$"bot add {botCount}"));
        var starts = new Dictionary<string,BotPoint>();
        var travel = new Dictionary<string,double>();
        var fired = new HashSet<string>();
        var zones = new HashSet<string>();
        var carriers = new HashSet<string>();
        var received = 0;
        var duration = Stopwatch.StartNew();
        var highestScore = 0;
        var tickTimesMs = new List<double>();
        var objectiveDuel = teamSize == 1 && mode is "zone-control" or "relay-run";
        while (duration.Elapsed.TotalSeconds < (objectiveDuel ? 30 : 14))
        {
            var tickAt = Stopwatch.GetTimestamp();
            room.Tick();
            tickTimesMs.Add(Stopwatch.GetElapsedTime(tickAt).TotalMilliseconds);
            while (host.Outbox.TryRead(out var bytes))
            {
                using var json = JsonDocument.Parse(bytes);
                var state = json.RootElement;
                if (state.GetProperty("type").GetString() != "state" || state.GetProperty("phase").GetString() == "waiting") continue;
                received++;
                foreach (var p in state.GetProperty("players").EnumerateArray())
                {
                    if (!p.GetProperty("isBot").GetBoolean()) continue;
                    var id = p.GetProperty("name").GetString()!;
                    var pos = new BotPoint(p.GetProperty("x").GetDouble(), p.GetProperty("z").GetDouble());
                    starts.TryAdd(id, pos);
                    travel[id] = Math.Max(travel.GetValueOrDefault(id), starts[id].Distance(pos));
                    if (p.GetProperty("pulseSequence").GetInt32() > 0) fired.Add(id);
                    if (ZoneCatalog.ForWorld(world.Key) is { } zone && zone.Contains(pos.X,pos.Z)) zones.Add(id);
                }
                var relay = state.GetProperty("relay");
                if (relay.ValueKind == JsonValueKind.Object && relay.GetProperty("carrierTeam").GetString() is { } carrier) carriers.Add(carrier);
                var scores = state.GetProperty("scores");
                highestScore = Math.Max(highestScore,Math.Max(scores.GetProperty("cyan").GetInt32(),scores.GetProperty("amber").GetInt32()));
            }
            if (travel.Count == botCount && travel.Values.All(d => d > 1) && tickTimesMs.Count >= 90 &&
                (objectiveDuel ? highestScore > 0 : mode == "zone-control" ? zones.Count > 0 : mode == "relay-run" ? highestScore > 0 : fired.Count > 0)) break;
            await Task.Delay(35);
        }
        var moved = travel.Count == botCount && travel.Values.All(d => d > 1);
        var passed = moved && (mode != "zone-control" || zones.Count > 0) && (mode != "relay-run" || carriers.Count > 0)
            && (!objectiveDuel || highestScore > 0);
        if (!passed) throw new InvalidOperationException($"{world.Key} {mode}: {string.Join(", ",travel)}, zone {zones.Count}, relay {carriers.Count}");
        tickTimesMs.Sort();
        return new {world=world.Key, mode, botCount, elapsedSeconds=duration.Elapsed.TotalSeconds, snapshots=received,
            measuredTicks=tickTimesMs.Count, p95TickMs=Math.Round(tickTimesMs[(int)((tickTimesMs.Count-1)*.95)],3),
            travelMetres=travel, botsUsingDevice=fired.Count, botsEnteringZone=zones.Count, relayCarrierTeams=carriers, highestScore};
    }
}
