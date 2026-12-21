using System.Security.Cryptography;
using PrismYard.Server;
using PrismYard.Server.Economy;
using PrismYard.Server.Pass;

// Only open the two synthetic databases in the runner's fresh working directory.
Require(args.Length == 2 && File.Exists("carryover-fixture"), "private scratch directory");
Require(Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(typeof(RankedService).Assembly.Location)))
    == args[0], "archive assembly");
const string platform = "web";
var roster = Enumerable.Range(0, 10).Select(i => new RankedMember($"seat-{i}", i < 5 ? "cyan" : "amber")).ToArray();
var ranked = new RankedService("ranked.sqlite3");
var economy = new EconomyStore("economy.sqlite3");
var pass = new WebPassService(economy);

switch (args[1])
{
    case "rating":
        economy.Write(state =>
        {
            Require(state.Accounts.Count == 0, "clean economy");
            foreach (var member in roster) state.Accounts.Add(new(member.ProfileId, 0));
            state.Accounts.Add(new("reserve", 0));
            return true;
        });
        ranked.BeginMatch(platform, "first", roster);
        FinishFirst();
        Check(1, 0);
        Environment.Exit(41); // Ranked committed. Delivery has not begun.
        break;
    case "credit":
        Check(1, 0);
        FinishFirst();
        ranked.RecoverPass((key, match, seats) =>
        {
            Require(key == platform && match == "first" && seats.Count == 10, "first callback");
            pass.RecordCompletedMatch(key, match, seats);
            Check(1, 1);
            Environment.Exit(42); // Pass committed. The delivery flag is still pending.
        }, default);
        throw new InvalidDataException("missing recovery");
    case "replay":
        Check(1, 1);
        ranked.RecoverPass(pass.RecordCompletedMatch, new CancellationToken(true));
        var calls = 0;
        ranked.RecoverPass((key, match, seats) =>
        {
            calls++;
            pass.RecordCompletedMatch(key, match, seats);
        }, default);
        Require(calls == 1, "one unacknowledged callback");
        Check(1, 1);
        Require(!ranked.DeliverPass(platform, "first", pass.RecordCompletedMatch), "already delivered");

        ranked.BeginMatch(platform, "second", roster);
        // Race two writers and hold both delivery callbacks until both have read pending.
        Race(() =>
        {
            var result = ranked.CompleteMatch(platform, "second", "amber");
            Require(result.Winner == "amber" && result.Changes.Length == 10 &&
                result.Changes.All(c => c.After == 1000), "second result");
        });
        Check(2, 1);
        using (var barrier = new Barrier(2))
        {
            Race(() => Require(ranked.DeliverPass(platform, "second", (key, match, seats) =>
            {
                Require(barrier.SignalAndWait(TimeSpan.FromSeconds(12)), "concurrent delivery");
                pass.RecordCompletedMatch(key, match, seats);
            }), "second callback"));
        }
        Check(2, 2);
        break;
    case "reward":
        Check(2, 2);
        foreach (var match in new[] { "third", "fourth" })
        {
            ranked.BeginMatch(platform, match, roster);
            ranked.CompleteMatch(platform, match, match == "third" ? null : "cyan");
            ranked.RecoverPass(pass.RecordCompletedMatch, default);
            Check(match == "third" ? 3 : 4, match == "third" ? 3 : 4);
        }
        Race(() =>
        {
            foreach (var member in roster) Require(pass.Claim(member.ProfileId).Claimed, "claim");
        });
        Check(4, 4, true);
        break;
    case "restart":
        Check(4, 4, true);
        ranked.BeginMatch(platform, "first", roster.Reverse().ToArray());
        try
        {
            ranked.BeginMatch(platform, "first", [new("reserve", "cyan"), ..roster.Skip(1)]);
            throw new InvalidDataException("changed roster accepted");
        }
        catch (InvalidOperationException e) when (e.Message.Contains("original roster", StringComparison.Ordinal))
        {
            // Expected. Completing that match below must still return the original members.
        }
        var original = ranked.CompleteMatch(platform, "first", "amber");
        Require(original.Winner == "cyan", "old result replaced");
        FinishFirst();
        ranked.RecoverPass((_, _, _) => throw new InvalidDataException("duplicate delivery"), default);
        foreach (var member in roster)
        {
            var progress = pass.Read(member.ProfileId);
            Require(pass.Claim(member.ProfileId) == progress, "duplicate claim");
        }
        Check(4, 4, true);
        break;
    default:
        throw new InvalidDataException("stage");
}

void FinishFirst()
{
    var result = ranked.CompleteMatch(platform, "first", "cyan");
    Require(result.Platform == platform && result.MatchId == "first" && result.Winner == "cyan" &&
        result.Changes.SequenceEqual(roster.Select(m => new RankedChange(m.ProfileId, m.Team, 1000,
            m.Team == "cyan" ? 1020 : 980))), "immutable first result");
}

void Check(int finished, int credited, bool claimed = false)
{
    string[] games = ["first", "second", "third", "fourth"];
    var state = economy.Read();
    Require(state.WebPassMatches.Count == (credited == 0 ? 0 : 10), "match history owners");
    Require(state.Items.Count == state.Receipts.Count && state.Items.Count == (claimed ? 10 : 0), "reward count");
    foreach (var member in roster)
    {
        var seat = member.ProfileId;
        var wonFirst = member.Team == "cyan";
        var shifted = wonFirst ? 1020 : 980;
        var before = finished == 2 ? shifted : 1000;
        var after = finished is 1 or 4 ? shifted : 1000;
        var outcome = before == after ? "draw" : before < after ? "win" : "loss";
        var expected = new PersonalRankedResult(games[finished - 1], outcome, before, after, after - before);
        Require(ranked.GetRating(platform, seat) == new RankedRating(platform, after, expected), "standing");
        var progress = pass.Read(seat);
        Require(progress.XpPerMatch == 25 && progress.Xp == 25 * credited && progress.Claimed == claimed &&
            progress.CanClaim == (credited == 4 && !claimed), "reward progress");
        if (credited > 0)
            Require(state.WebPassMatches[progress.SeasonId + "/" + seat].SetEquals(games.Take(credited)),
                "distinct match credits");
        if (claimed)
        {
            var receipt = state.Receipts.Single(x => x.Account == seat);
            var item = state.Items.Single(x => x.Owner == seat);
            Require(progress.ItemId == item.Id && progress.ReceiptId == receipt.ReceiptId &&
                item.AcquisitionReceiptId == receipt.ReceiptId && receipt.ItemId == item.Id &&
                receipt.RealChargeCents == 0 && receipt.WalletDelta == 0, "single free reward");
        }
    }
    Require(ranked.GetRating(platform, "reserve") == new RankedRating(platform, 1000, null) &&
        pass.Read("reserve").Xp == 0, "reserve untouched");
}

static void Require(bool ok, string name)
{
    if (!ok) throw new InvalidDataException(name);
}

static void Race(Action action)
{
    using var start = new Barrier(2);
    var workers = Enumerable.Range(0, 2).Select(_ => Task.Factory.StartNew(() =>
    {
        Require(start.SignalAndWait(TimeSpan.FromSeconds(12)), "worker startup");
        action();
    }, CancellationToken.None, TaskCreationOptions.LongRunning, TaskScheduler.Default)).ToArray();
    Task.WaitAll(workers);
}
