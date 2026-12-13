using System.Globalization;
using System.Text.Json;

namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private const string ConsoleHelp = "Commands: help, bot add N, bot remove N, new round. N is a positive whole number.";
    private readonly HashSet<Player> consoleBots = new();
    private long nextBotNumber;

    private string? ConsoleHostId => players.FirstOrDefault(player => !IsConsoleBot(player))?.Id;
    private bool IsConsoleBot(Player player) => consoleBots.Contains(player);

    private (string Team, int Slot) NextConsoleSeat() => SelectSeat(null);

    private (string Team, int Slot) SelectSeat(string? preferredTeam)
    {
        bool Free(string team, int seat) => !returns.HoldsSeat(team, seat) && !players.Any(p => p.Team == team && p.Slot == seat);
        var seats = Enumerable.Range(0, teamSize);
        var team = preferredTeam ?? (seats.Count(i => Free("cyan", i)) >= seats.Count(i => Free("amber", i)) ? "cyan" : "amber");
        var slot = seats.FirstOrDefault(i => Free(team, i), -1);
        if (slot < 0) throw new GameSeatException("Your previous team has no open seat.");
        return (team, slot);
    }

    private void ApplyConsoleCommand(Player actor, ClientCommand request)
    {
        var command = request.Command?.Trim() ?? "";
        var (ok, message) = RunConsoleCommand(actor, command);
        var response = JsonSerializer.SerializeToUtf8Bytes(new { type = "consoleResult", actorId = actor.Id, command, ok, message });
        foreach (var player in players)
        {
            if (!IsConsoleBot(player))
            {
                player.Enqueue(response);
            }
        }
        BroadcastState();
    }

    private (bool Ok, string Message) RunConsoleCommand(Player actor, string command)
    {
        if (command == "help")
        {
            return (true, ConsoleHelp);
        }
        if (actor.Id != ConsoleHostId)
        {
            return (false, "Only the room host can change bots or start a new round.");
        }
        if (GameMode == "ranked" && (phase != "finished" || command != "new round"))
            return (false, "Ranked uses human seats and requires the current round to finish.");
        if (GameMode == GunGameMode && phase == "playing" && command == "new round")
            return (false, "Finish the Gun Game device sequence before starting another match.");
        if (command == "new round")
        {
            return StartConsoleRound();
        }

        var words = command.Split(' ', StringSplitOptions.RemoveEmptyEntries);
        if (words is not ["bot", "add" or "remove", var countText]
            || !int.TryParse(countText, NumberStyles.None, CultureInfo.InvariantCulture, out var count) || count < 1)
        {
            return (false, ConsoleHelp);
        }
        return words[1] == "add" ? AddConsoleBots(count) : RemoveConsoleBots(count);
    }

    private (bool Ok, string Message) AddConsoleBots(int count)
    {
        var freeSeats = capacity - players.Count - returns.HeldCount;
        if (count > freeSeats)
        {
            return (false, $"Cannot add {count} bots. Open seats: {freeSeats}.");
        }

        var fillsRoom = count == freeSeats && returns.HeldCount == 0;
        for (var index = 0; index < count; index++)
        {
            var (team, slot) = NextConsoleSeat();
            var bot = new Player($"Bot {++nextBotNumber}", team, PlayerModels.Default, slot);
            players.Add(bot);
            consoleBots.Add(bot);
            if (!fillsRoom)
            {
                bot.Respawn(world);
            }
        }
        if (fillsRoom)
        {
            ResetSeries();
        }
        return (true, $"Bots added: {count}.");
    }

    private (bool Ok, string Message) RemoveConsoleBots(int count)
    {
        if (count > consoleBots.Count)
        {
            return (false, $"Cannot remove {count} bots. Bots present: {consoleBots.Count}.");
        }

        foreach (var bot in players.Where(IsConsoleBot).TakeLast(count).ToArray())
        {
            RemoveConsoleBot(bot);
        }
        if (phase != "waiting")
        {
            ResetSeries();
        }
        return (true, $"Bots removed: {count}.");
    }

    private (bool Ok, string Message) StartConsoleRound()
    {
        var freeSeats = capacity - players.Count;
        if (freeSeats > 0)
        {
            return (false, $"Cannot start a new round. Open seats: {freeSeats}.");
        }
        if (matchCompleted || series.Winner is not null)
        {
            ResetSeries();
        }
        else
        {
            // A host can skip an active round. Advance its index without awarding a win or adding a completed-round history entry.
            if (phase == "playing")
            {
                series.RecordRound(null);
            }
            series.NextRound();
            ResetRound();
        }
        return (true, $"Round {series.Round} started.");
    }

    private void PrepareBotMovement(TimeSpan stepEnd)
    {
        if (GameMode == ZoneControlMode && ZoneCatalog.ForWorld(world.Key) is { } zone)
        {
            foreach (var bot in consoleBots) SteerBotToZone(bot, zone);
            return;
        }
        foreach (var bot in consoleBots)
        {
            var spawn = world.Spawn(bot.Team, bot.Slot);
            var forward = Math.Sin(stepEnd.TotalSeconds * 2 + bot.Slot);
            bot.SetInput(forward, 0, spawn.Yaw);
        }
    }

    private void RemoveUnattendedBots()
    {
        if (consoleBots.Count == players.Count)
        {
            foreach (var bot in consoleBots.ToArray())
            {
                RemoveConsoleBot(bot);
            }
        }
    }

    private void RemoveConsoleBot(Player bot)
    {
        consoleBots.Remove(bot);
        players.Remove(bot);
        bot.Complete();
    }
}
