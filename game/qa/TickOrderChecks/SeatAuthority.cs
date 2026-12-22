using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Claims;
using System.Text.Json;
using PrismYard.Server;
using PrismYard.Server.Identity;

internal static class SeatAuthority
{
    [UnsafeAccessor(UnsafeAccessorKind.Method, Name = "CheckSessions")]
    private static extern void Sweep(RoomDirectory directory);

    private sealed record Seat(GameRoom Room, Player Player, VerifiedPlaySession Session, bool Held)
    {
        public bool Removed { get; set; }
    }

    private static void Require(bool ok, string reason)
    {
        if (!ok) throw new InvalidDataException(reason);
    }

    private static VerifiedPlaySession Bind(IdentityStore store, string profile, string sid)
    {
        var principal = new ClaimsPrincipal(new ClaimsIdentity(
            new[] {new Claim(ClaimTypes.NameIdentifier, profile), new Claim(ClaimTypes.Sid, sid)},
            PlayerIdentity.Scheme));
        return new PlayerIdentity(store).PlaySession(principal)
            ?? throw new InvalidDataException("Expected a fixture session.");
    }

    public static void Run(WorldDefinition world, string server, string output)
    {
        const string variable = "ECONOMY_DB_PATH";
        var previous = Environment.GetEnvironmentVariable(variable);
        var temp = Directory.CreateTempSubdirectory("arda-authority-");
        try
        {
            string Database(string label) => Path.Combine(temp.FullName,label+".sqlite3");
            IdentityStore Open(string label)
            {
                Environment.SetEnvironmentVariable(variable,Database(label));
                return new IdentityStore();
            }
            IdentityStore Seed(string label)
            {
                var store = Open(label);
                store.Change(ledger =>
                {
                    Require(ledger.Users.Count==0,"Fixture store not empty.");
                    foreach (var profile in new[]{"first","second"})
                    {
                        var account = new PlayerAccount(profile+"@example.invalid", "", profile);
                        foreach (var sid in new[]{"shared","other","logout","command","expire"})
                            account.Sessions.Add(sid, DateTimeOffset.UtcNow.AddHours(1));
                        ledger.Users.Add(account);
                    }
                    return true;
                });
                return store;
            }
            void Remove(string label,string profile,string sid,bool expire=false)
            {
                // Commit via a fresh connection after the preceding periodic sweep.
                Open(label).Change(ledger =>
                {
                    var sessions=ledger.Users.Single(u=>u.ProfileId==profile).Sessions;
                    Require(sessions.ContainsKey(sid),"Fixture session already missing.");
                    if (expire) sessions[sid]=DateTimeOffset.UtcNow.AddHours(-1);
                    else sessions.Remove(sid);
                    return true;
                });
            }

            var a=Seed("a");
            var b=Seed("b");
            var broken=Seed("broken");
            // In a separate directory the middle predicate restores a disposable
            // database between two reads of the same store during one sweep.
            // A failed read must never populate a shared negative result.
            using (var retry = new RoomDirectory(()=>new()))
            {
                var path=Database("broken");
                var saved=File.ReadAllBytes(path);
                bool restore=false;
                var first=Bind(broken,"first","shared");
                var middle=new VerifiedPlaySession("probe","probe",()=>
                {
                    if (restore)
                    {
                        Require(first.Revoked.IsCompleted,"Expected a failed read before recovery.");
                        File.WriteAllBytes(path,saved);
                        restore=false;
                    }
                    return true;
                });
                var last=Bind(broken,"first","shared");
                foreach (var (code,session) in new[]{("BEFORE",first),("RESTORE",middle),("AFTER",last)})
                    Require(retry.Join(code,"Seat",world,1,PlayerModels.Default,session,mode:"casual").Player!=null,
                        "Recovery fixture failed.");
                File.WriteAllText(path,"unreadable fixture");
                restore=true;
                Sweep(retry);
                Require(!restore && retry.RoomAccessInfo("BEFORE")==null &&
                    retry.RoomAccessInfo("AFTER")?.ActiveCount==1 && !last.Revoked.IsCompleted,
                    "Did not retry the failed store after recovery.");
            }
            using var rooms = new RoomDirectory(()=>new());
            var seats = new List<Seat>();
            var stages = new List<object>();
            var start = Stopwatch.GetTimestamp();
            Seat Join(VerifiedPlaySession session,bool held)
            {
                string code=$"CHECK-{seats.Count}";
                var (room,player)=rooms.Join(code,"Seat",world,1,PlayerModels.Default,session,mode:"casual");
                if (player is null) throw new InvalidDataException("Missing fixture seat.");
                if (held) rooms.Leave(code,room,player,session,unexpected:true);
                var seat=new Seat(room,player,session,held);
                seats.Add(seat);
                return seat;
            }
            Seat[] Pair(IdentityStore store,string profile,string sid) =>
                [Join(Bind(store,profile,sid),false),Join(Bind(store,profile,sid),true)];

            void Stage(string label,bool sweep,params Seat[] removed)
            {
                if (sweep) Sweep(rooms);
                foreach (var seat in removed) seat.Removed=true;
                int active=0, held=0;
                foreach (var seat in seats)
                {
                    var info=rooms.RoomAccessInfo(seat.Room.Code);
                    Require(seat.Session.Revoked.IsCompleted==seat.Removed,label+": wrong revocation");
                    if (seat.Removed)
                    {
                        Require(info is null,label+": stale binding");
                        continue;
                    }
                    Require(info?.ActiveCount==(seat.Held?0:1) && info.HeldCount==(seat.Held?1:0),
                        label+": wrong seat state");
                    if (seat.Held) held++; else active++;
                }
                Require(rooms.AdminRooms().Length==active+held,label+": room count");
                Require(Stopwatch.GetElapsedTime(start).TotalSeconds<RoomReconnect.WindowSeconds,
                    "Fixture exceeded return window.");
                stages.Add(new {label,sweep,active,held,revoked=seats.Count-active-held});
            }
            bool Equip(Seat seat) => rooms.ApplyCommand(seat.Room,seat.Player,seat.Session,
                new ClientCommand("equip",null,null,null,35),new FairPlayGuard(TimeProvider.System));

            var shared=Pair(a,"first","shared");
            var matching=Pair(b,"first","shared");
            var sibling=Pair(a,"first","other");
            var sameSid=Pair(a,"second","shared");
            var logout=Pair(a,"first","logout");
            Pair(a,"second","logout");
            var command=Pair(a,"first","command");
            var expire=Pair(a,"first","expire");
            var damaged=Pair(broken,"first","shared");
            var direct=Join(Bind(a,"first","other"),false);
            bool fail=false;
            var callback=Join(new VerifiedPlaySession("first","shared",()=>!fail),false);
            var io=Join(new VerifiedPlaySession("first","shared",()=>
                fail ? throw new IOException() : true),true);
            var json=Join(new VerifiedPlaySession("first","shared",()=>
                fail ? throw new JsonException() : true),false);
            int checks=0;
            var witness=Join(new VerifiedPlaySession("first","shared",()=>{ checks++; return true; }),false);

            Stage("joined",false);
            checks=0;
            Stage("valid",true);
            Require(checks==1,"Custom predicate skipped.");
            Remove("a","first","command");
            int slot=command[0].Player.Loadout.ActiveSlot;
            Require(!Equip(command[0]) && command[0].Player.Loadout.ActiveSlot==slot,
                "Command accepted after storage revocation.");
            Stage("command",false,command[0]);
            Stage("heldCommand",true,command[1]);

            Remove("a","first","logout");
            Require(rooms.RevokeSession("first","logout")==2 && rooms.RevokeSession("first","logout")==0,
                "Explicit logout not scoped or idempotent.");
            Stage("logout",false,logout);
            Remove("a","first","shared");
            Remove("a","first","expire",expire:true);
            direct.Session.Revoke();
            Stage("removedExpiredAndRevoked",true,[..shared,..expire,direct]);
            Require(Equip(matching[0]) && matching[0].Player.Loadout.ActiveSlot==35,
                "Other store's valid binding lost.");
            Require(Equip(sibling[0]) && Equip(sameSid[0]),"Unrelated session blocked.");
            Require(!Equip(sibling[1]),"Accepted command from held session.");

            // Only damage the disposable third store. The real read must fail
            // closed for both its seats and leave the other stores usable.
            File.WriteAllText(Database("broken"),"unreadable fixture");
            fail=true;
            checks=0;
            Stage("isolatedFailure",true,[..damaged,callback,io,json]);
            Require(checks==1,"Healthy callback skipped after failed reads.");
            fail=false;
            Remove("b","first","shared",expire:true);
            Stage("otherStoreExpired",true,matching);
            Stage("repeat",true);
            Require(Equip(witness),"Independent predicate not usable.");
            using var file=File.Open(output,FileMode.CreateNew);
            JsonSerializer.Serialize(file,new {server,stores=3,bindings=seats.Count,stages,
                staleCommandDenied=true,heldCommandDenied=true,explicitLogoutBindings=2,
                validCommands=4,failedCallbacks=3,failedStoreBindings=2,retryWithinSweep=true});
            Console.WriteLine($"Validated {seats.Count} bindings across {stages.Count} checkpoints.");
        }
        finally
        {
            Environment.SetEnvironmentVariable(variable,previous);
            temp.Delete(true);
        }
    }
}
