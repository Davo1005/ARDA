using System.Diagnostics;
using System.Text.Json;

namespace PrismYard.Server;

internal sealed partial class GameRoom(string code, WorldDefinition world, int teamSize, string accessMode = "open",
    string mode = GameRoom.ClassicMode, string platform = MatchPlatforms.Web)
{
    internal const string ClassicMode = "classic";
    internal const string ZoneControlMode = "zone-control";
    internal static bool SupportsMode(string mode) => ModeCatalog.Supports(mode);
    private const int RoundSeconds = 90;
    private const int WinningScore = 3;
    private readonly Lock gate = new();
    private readonly int capacity = teamSize is 1 or 2 or 3 or 5 or 8 ? 2 * teamSize
        : throw new ArgumentOutOfRangeException(nameof(teamSize), teamSize, "Creating a room requires 1, 2, 3, 5 or 8 players per team.");
    public string AccessMode => accessMode;
    public string Code => code;
    public string Platform => platform;
    internal Action<string, string, IReadOnlyCollection<string>>? MatchCompleted { get; set; }
    public string GameMode { get; } = ValidateGameMode(mode, world.Key, teamSize);
    private readonly object roomConfig = new { world = world.Key, teamSize, accessMode, mode, platform };

    private static string ValidateGameMode(string requested, string worldKey, int membersPerTeam)
    {
        if (!SupportsMode(requested)) throw new GameSeatException("Choose a supported room mode.");
        if (requested == "ranked" && membersPerTeam != 5)
            throw new GameSeatException("Ranked requires five players per team.");
        if (requested == RelayMode && RelayCatalog.ForWorld(worldKey) is null)
            throw new GameSeatException("Relay Run requires Opal Viaduct.");
        if (requested == ZoneControlMode && ZoneCatalog.ForWorld(worldKey) is null)
            throw new GameSeatException("Zone Control requires Opal Viaduct or Cinder Library.");
        return requested;
    }
    private readonly List<Player> players = new();
    private readonly Stopwatch clock = Stopwatch.StartNew();
    // The web client refreshes held movement every 160 ms. Leave room for jitter while
    // bounding the last input if an open transport stops delivering releases.
    private const long InputLifetimeMs = 650;
    private long roundStartedMs;
    private readonly MatchSeries series = new();
    private readonly RoundHistory roundHistory = new();
    private string phase = "waiting";
    private string? winner;
    private int cyanScore;
    private int amberScore;
    private string matchId = Guid.NewGuid().ToString("N");
    private string[] matchParticipantProfileIds = [];
    private bool matchCompleted;
    private string? matchWinner;
    private int remaining = RoundSeconds;
    private TimeSpan roundEnd;
    private TimeSpan lastMove;

    public Player? TryJoin(string name, string modelId = PlayerModels.Default, string? accountId = null,
        IReadOnlyDictionary<int, string>? deviceSkins = null, TaskCompletionSource? moderationClose = null,
        string? returnProof = null, string? preferredTeam = null, Func<bool>? isSessionActive = null)
    {
        lock (gate)
        {
            if (isSessionActive?.Invoke() == false) throw new VerificationRequiredException();
            SweepReturns();
            string? previousTeam = null;
            if (returnProof is not null)
            {
                if (TryReturnSeat(accountId, returnProof, deviceSkins, moderationClose, isSessionActive) is { } returned) return returned;
                if (!TryGetExpiredTeam(accountId, returnProof, out previousTeam) ||
                    (preferredTeam is not null && previousTeam != preferredTeam))
                    throw new GameSeatException("This return is no longer available.");
            }
            if (returns.HasProfile(accountId))
                throw new GameSeatException("This profile already has an active or reserved seat in this room.");
            if (GameMode == "ranked") ValidateRankedJoin(accountId);
            if (players.Count + returns.HeldCount >= capacity)
            {
                if (previousTeam is not null) throw new GameSeatException("Your previous team has no open seat.");
                return null;
            }

            var (team, slot) = SelectSeat(previousTeam);
            var player = new Player(name, team, modelId, slot) { AccountId = accountId };
            if (isSessionActive is not null) seatValidity[player] = isSessionActive;
            player.SetDeviceSkins(deviceSkins);
            players.Add(player);
            if (moderationClose is not null) moderationCloses.Add(player, moderationClose);
            SendSeatWelcome(player, returned: false);
            if (players.Count == capacity)
            {
                ResetSeries();
            }
            else
            {
                player.Respawn(world);
            }

            BroadcastState();
            return player;
        }
    }

    internal (string ProfileId, string Team)? FindActiveMember(string playerId, string? requiredProfileId)
    {
        lock (gate)
        {
            var player = players.Find(member => member.Id == playerId);
            if (player?.AccountId is not { Length: > 0 } profileId || IsConsoleBot(player) || player.Outbox.Completion.IsCompleted)
            {
                return null;
            }
            return requiredProfileId is null || requiredProfileId == profileId ? (profileId, player.Team) : null;
        }
    }

    public void RefreshEquippedSkins(IReadOnlyDictionary<string, Dictionary<int, string>> skins)
    {
        lock (gate)
        {
            var changed = false;
            foreach (var player in players)
            {
                if (player.AccountId is not { } accountId)
                {
                    continue;
                }
                changed |= player.SetDeviceSkins(skins.GetValueOrDefault(accountId));
            }
            if (changed)
            {
                BroadcastState();
            }
        }
    }

    public bool Leave(Player player)
    {
        lock (gate)
        {
            if (!players.Contains(player))
            {
                return false;
            }

            AdvanceGame();
            seatValidity.Remove(player);
            players.Remove(player);
            moderationCloses.Remove(player);
            returns.Forget(player);
            if (returns.HeldCount == 0) RemoveUnattendedBots();
            player.Complete();
            // A finished duel keeps its result visible to its survivor until restart or replacement.
            if (phase == "playing" || (phase == "finished" && teamSize > 1))
            {
                ResetSeries();
            }

            BroadcastState();
            return players.Count == 0 && returns.HeldCount == 0;
        }
    }

    public void Apply(Player player, ClientCommand command) => Apply(player, command, null);

    internal GameSignal? Apply(Player player, ClientCommand command, FairPlayGuard? guard)
    {
        lock (gate)
        {
            if (!players.Contains(player))
            {
                return null;
            }
            if (guard is not null)
            {
                var decision = guard.Evaluate(command);
                if (!decision.Allowed)
                {
                    return decision.SignalReason is { } reason && decision.SignalUtc is { } utc && player.AccountId is { } profileId
                        ? new GameSignal(profileId, code, series.Round, roundId, "server-authority", reason, utc, player.Id)
                        : null;
                }
            }

            AdvanceGame();
            if (!players.Contains(player)) return null;
            // A defeat can occur during AdvanceGame or while the last snapshot
            // is in transit. Compare the sender's life only. Older clients echo
            // a millisecond timestamp, which can coincide with a respawn.
            if (command.SeenSpawn is int seenSpawn && seenSpawn != player.SpawnSequence &&
                command.Type is "input" or "pulse" or "jump" or "reload" or "equip" or "ping")
                return null;
            if (command.SeenTimeMs is long sample && command.Type is "input" or "pulse" or "jump")
            {
                var nowMs = (long)clock.Elapsed.TotalMilliseconds;
                if (sample < roundStartedMs || sample < player.SpawnInputFloorMs ||
                    sample > nowMs || sample < nowMs - InputLifetimeMs)
                    return null;
            }
            // A client may still see the original weapon after a promotion
            // or a fast switch away and back. Older clients echo only the slot.
            if (command.Type is "pulse" or "reload")
            {
                if (command.SeenSlot is int slot && slot != player.Loadout.ActiveSlot) return null;
                if (command.SeenEquip is int equip && equip != player.Loadout.EquipSequence) return null;
            }
            if (GameMode == GunGameMode && command.Type == "equip") return null;
            if (TryApplyDeviceCommand(player, command))
            {
                return null;
            }
            switch (command.Type)
            {
                case "console":
                    ApplyConsoleCommand(player, command);
                    break;
                case "input" when phase == "playing" && command.TryGetMovement(out var forward, out var strafe, out var yaw):
                    player.SetMovementInput(forward, strafe, yaw, command.Crouch, command.Sprint, command.SeenTimeMs);
                    break;
                case "jump" when phase == "playing" && player.TryJump():
                    BroadcastState();
                    break;
                case "ping" when phase == "playing":
                    PlaceTeamPing(player);
                    break;
                case "restart" when phase == "finished":
                    // A reserved player still belongs to this series. A premature restart
                    // would erase the completed rounds before that player can return.
                    if (!matchCompleted && series.Winner is null && returns.HeldCount > 0) break;
                    if (players.Count == capacity && !matchCompleted && series.Winner is null)
                    {
                        series.NextRound();
                        ResetRound();
                    }
                    else
                    {
                        ResetSeries();
                    }

                    BroadcastState();
                    break;
            }
            return null;
        }
    }

    public void Tick()
    {
        lock (gate)
        {
            if (phase == "playing")
            {
                AdvanceGame();
                if (phase == "playing")
                {
                    BroadcastState(periodic: true);
                }
            }
            else if (phase == "finished" && players.Any(player => player.Loadout.Feedback > 0))
            {
                // Let the final pulse settle while the round result and player positions are frozen.
                var now = clock.Elapsed;
                foreach (var player in players)
                {
                    player.Loadout.AdvanceFeedback((now - lastMove).TotalSeconds);
                }
                lastMove = now;
                BroadcastState(periodic: true);
            }
        }
    }

    private void AdvanceGame()
    {
        if (phase != "playing")
        {
            return;
        }

        var now = clock.Elapsed;
        var hasDeadline = GameMode != GunGameMode;
        var stepEnd = hasDeadline && now > roundEnd ? roundEnd : now;
        // Cap movement after a stalled tick so a player cannot jump through a block.
        var seconds = Math.Min((stepEnd - lastMove).TotalSeconds, 0.1);
        PrepareBotMovement(stepEnd);
        var oldestSampleMs = (long)stepEnd.TotalMilliseconds - InputLifetimeMs;
        foreach (var player in players)
        {
            player.ExpireMovement(oldestSampleMs);
            player.Move(seconds, world);
        }
        AdvanceReloads(stepEnd);
        AdvanceTimedDevices(stepEnd);
        if (phase != "playing") return;

        lastMove = stepEnd;
        AdvanceBotActions(stepEnd);
        if (phase != "playing") return;
        remaining = stepEnd >= roundEnd ? 0 : (int)Math.Ceiling((roundEnd - stepEnd).TotalSeconds);
        if (phase == "playing" && GameMode == ZoneControlMode) AdvanceZoneControl(stepEnd);
        if (phase == "playing" && GameMode == RelayMode) AdvanceRelay();
        if (phase == "playing" && hasDeadline && now >= roundEnd)
        {
            FinishRound();
        }
    }

    private void ApplyPulse(Player source)
    {
        var strength = source.Loadout.EmitPulse(source.Yaw);
        var yaw = source.Yaw;
        var slot = source.Loadout.ActiveSlot;
        var profile = DeviceCatalog.IsFirearm(slot) ? FirearmProfile.For(slot) : null;
        if (profile is not null) yaw = profile.ShotYaw(source);
        var opponent = FindDeviceTarget(source, ally: false, shotYaw: yaw);
        if (profile is not null && opponent is not null)
        {
            strength = profile.Damage(double.Hypot(opponent.X - source.X, opponent.Z - source.Z));
        }
        RecordLongUse(source, opponent, yaw);
        ResolveDeviceHit(source, opponent, strength, "hit");
    }

    private void ResetSeries()
    {
        matchId = Guid.NewGuid().ToString("N");
        matchCompleted = false;
        matchWinner = null;
        matchParticipantProfileIds = players.Where(player => !IsConsoleBot(player))
            .Select(player => player.AccountId).OfType<string>().Distinct(StringComparer.Ordinal).ToArray();
        series.Reset();
        roundHistory.Reset();
        ResetRound();
    }

    private void ResetRound()
    {
        roundId = Guid.NewGuid().ToString("N");
        ResetDeviceImpacts();
        lastLongUses.Clear();
        ClearEchoMarks();
        teamPings.Clear();
        phase = players.Count == capacity ? "playing" : "waiting";
        winner = null;
        cyanScore = 0;
        amberScore = 0;
        remaining = RoundSeconds;
        lastMove = clock.Elapsed;
        roundStartedMs = (long)lastMove.TotalMilliseconds;
        roundEnd = lastMove + TimeSpan.FromSeconds(RoundSeconds);
        foreach (var player in players)
        {
            player.Loadout.WeaponCadence.ResetForRound();
            player.Respawn(world);
        }
        ResetZoneControl(lastMove);
        ResetRelay();
        ResetGunGame();
        if (GameMode == "ranked" && phase == "playing" && series.Round == 1) BeginRankedMatch(matchId);
    }

    private void FinishRound(string? winningTeam = null)
    {
        if (phase != "playing" || !CanAwardGameplay()) return;
        phase = "finished";
        teamPings.Clear();
        winner = winningTeam ?? (cyanScore == amberScore ? null : cyanScore > amberScore ? "cyan" : "amber");
        series.RecordRound(winner);
        roundHistory.Record(series.Round, cyanScore, amberScore, winner);
        CompleteMatchIfFinal();
        BroadcastState();
    }

    private void CompleteMatchIfFinal()
    {
        if (matchCompleted) return;
        if (GameMode is GunGameMode or "casual")
        {
            matchWinner = winner;
        }
        else if (GameMode == "ranked" && series.Round >= 3)
        {
            matchWinner = series.CyanWins == series.AmberWins ? null
                : series.CyanWins > series.AmberWins ? "cyan" : "amber";
        }
        else
        {
            if (series.Winner is null) return;
            matchWinner = series.Winner;
        }
        if (GameMode == "ranked") FinishRankedMatch(matchId, matchWinner);
        else MatchCompleted?.Invoke(Platform, matchId, matchParticipantProfileIds);
        matchCompleted = true;
    }

    private void BroadcastState(bool periodic = false, string? recipientTeam = null)
    {
        var now = clock.Elapsed;
        PruneTeamPings(now);
        var publicEchoMarks = GetEchoMarks();
        var publicDeviceEffects = SnapshotTimedDevices();
        var publicImpacts = RecentDeviceImpacts();
        var publicPlayers = SnapshotPlayers(now);
        var publicZone = SnapshotZoneControl();
        var recipients = players.Where(player => !IsConsoleBot(player) && (recipientTeam is null || player.Team == recipientTeam));
        // Both teams can share one serialized snapshot while there are no private markers.
        foreach (var group in recipients.GroupBy(player => teamPings.Count == 0 ? null : player.Team))
        {
            var message = SerializeState((long)now.TotalMilliseconds, SnapshotTeamPings(group.Key, now), publicEchoMarks, publicDeviceEffects, publicImpacts, publicPlayers, publicZone);
            foreach (var player in group)
            {
                if (periodic) player.EnqueueTickState(message);
                else player.Enqueue(message);
            }
        }
    }

    private byte[] SerializeState(long inputTimeMs, object[] visiblePings, object[] publicEchoMarks, object[] publicDeviceEffects,
        object[] publicImpacts, object[] publicPlayers, object? publicZone)
    {
        return JsonSerializer.SerializeToUtf8Bytes(new
        {
            type = "state",
            inputTimeMs,
            roomConfig,
            hostId = ConsoleHostId,
            mapId = world.MapId,
            mapRevision = world.MapRevision,
            phase,
            matchId,
            roundId,
            zone = publicZone,
            relay = SnapshotRelay(),
            ranked = SnapshotRankedMatch(),
            gunGame = SnapshotGunGame(),
            matchCompleted,
            matchWinner,
            activeCount = players.Count,
            heldCount = returns.HeldCount,
            remaining,
            teamPings = visiblePings,
            echoMarks = publicEchoMarks,
            deviceEffects = publicDeviceEffects,
            deviceImpacts = publicImpacts,
            scores = new { cyan = cyanScore, amber = amberScore },
            series = new
            {
                round = series.Round,
                wins = new { cyan = series.CyanWins, amber = series.AmberWins },
                target = MatchSeries.Target,
                winner = series.Winner,
                history = roundHistory.Entries.Select(entry => new
                {
                    round = entry.Round,
                    scores = new { cyan = entry.CyanScore, amber = entry.AmberScore },
                    winner = entry.Winner
                }).ToArray()
            },
            players = publicPlayers,
            winner
        });
    }

    private object[] SnapshotPlayers(TimeSpan roomElapsed) =>
        players.Select(player => SnapshotPlayer(player, roomElapsed)).ToArray();

    private object SnapshotPlayer(Player player, TimeSpan roomElapsed)
    {
        var mind = HarborBot(player);
        var walkingYaw = player.IsMoving && mind is { Opponent: null } ? mind.WalkHeading : null;
        return new
        {
            id = player.Id,
            isBot = IsConsoleBot(player),
            spawnSequence = player.SpawnSequence,
            name = player.Name,
            team = player.Team,
            modelId = player.Model,
            equippedSkinId = player.EquippedSkinId,
            equippedSkinIdsBySlot = player.EquippedSkinIdsBySlot,
            activeSlot = player.Loadout.ActiveSlot,
            equipSequence = player.Loadout.EquipSequence,
            deviceKey = player.Loadout.DeviceKey,
            weaponId = DeviceCatalog.Get(player.Loadout.ActiveSlot).WeaponId,
            activeSkinId = player.ActiveSkinId,
            moveScale = phase == "playing" ? player.Loadout.MoveScale : 1d,
            hp = player.Loadout.Hp,
            armor = player.Loadout.Armor,
            xp = player.Loadout.Xp,
            pulseSequence = player.Loadout.PulseSequence,
            longAmmo = player.Loadout.ActiveMagazine?.Snapshot(roomElapsed, phase == "playing", player),
            lastLongUse = lastLongUses.GetValueOrDefault(player)?.Snapshot(),
            utilityReady = player.Loadout.UtilityReady,
            weaponReady = player.Loadout.WeaponCadence.IsReady(roomElapsed),
            expansionStatus = ExpansionStatus(player, roomElapsed),
            chimeBeat = player.Loadout.ChimeBeat,
            lanternHitType = player.Loadout.LanternHitType,
            pulseColor = player.Loadout.PulseColor,
            feedback = player.Loadout.Feedback,
            x = player.X,
            y = player.Y,
            z = player.Z,
            grounded = player.Grounded,
            crouching = player.Crouching,
            sprinting = player.Sprinting,
            landingSequence = player.LandingSequence,
            wallContactSequence = player.WallContactSequence,
            snapYaw = mind?.Opponent is not null,
            walkYaw = walkingYaw.HasValue,
            yaw = walkingYaw ?? player.Yaw
        };
    }
}
