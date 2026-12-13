using System.Runtime.InteropServices;
using System.Text.Json;

namespace PrismYard.Server.Economy;

internal sealed class EconomyStore
{
    private readonly string databasePath;

    public EconomyStore() : this(ResolveDatabasePath())
    {
    }

    public EconomyStore(string databasePath)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(databasePath);
        this.databasePath = Path.GetFullPath(databasePath);
        Directory.CreateDirectory(Path.GetDirectoryName(this.databasePath)!);

        using var database = new Database(this.databasePath);
        database.Execute("BEGIN IMMEDIATE");
        database.Execute("""
            CREATE TABLE IF NOT EXISTS economy_snapshot (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                state_json TEXT NOT NULL
            )
            """);
        if (database.ReadJson() is null)
        {
            database.Execute("INSERT INTO economy_snapshot (id, state_json) VALUES (1, ?1)",
                JsonSerializer.Serialize(EconomyState.CreateInitial(), JsonSerializerOptions.Web));
        }
        database.Execute("COMMIT");
    }

    public EconomyState Read()
    {
        using var database = new Database(databasePath);
        return ReadState(database);
    }

    public T Write<T>(Func<EconomyState, T> change)
    {
        ArgumentNullException.ThrowIfNull(change);
        using var database = new Database(databasePath);
        database.Execute("BEGIN IMMEDIATE");
        // Holding the write lock before the read makes each process see the last committed state.
        var state = ReadState(database);
        var result = change(state);
        database.Execute("UPDATE economy_snapshot SET state_json = ?1 WHERE id = 1",
            JsonSerializer.Serialize(state, JsonSerializerOptions.Web));
        database.Execute("COMMIT");
        return result;
    }

    private static EconomyState ReadState(Database database)
    {
        var json = database.ReadJson() ?? throw new InvalidDataException("Reading the economy snapshot failed: missing row.");
        return JsonSerializer.Deserialize<EconomyState>(json, JsonSerializerOptions.Web)
            ?? throw new InvalidDataException("Reading the economy snapshot failed: null state.");
    }

    private static string ResolveDatabasePath()
    {
        var configuredPath = Environment.GetEnvironmentVariable("ECONOMY_DB_PATH");
        return string.IsNullOrWhiteSpace(configuredPath)
            ? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "PrismYard", "full-game", "economy.sqlite3")
            : configuredPath;
    }

    private sealed class Database : IDisposable
    {
        private readonly nint handle;

        public Database(string path)
        {
            var status = Native.Open(path, out handle, Native.ReadWrite | Native.Create, 0);
            try
            {
                Check(status, Native.Ok, "open database");
                Check(Native.BusyTimeout(handle, 30_000), Native.Ok, "set database lock timeout");
                Execute("PRAGMA synchronous = FULL");
            }
            catch
            {
                Dispose();
                throw;
            }
        }

        public void Execute(string sql, string? json = null)
        {
            var statement = Prepare(sql);
            try
            {
                if (json is not null)
                {
                    Check(Native.BindText(statement, 1, json, -1, Native.Transient), Native.Ok, "bind economy snapshot");
                }
                Check(Native.Step(statement), Native.Done, sql);
            }
            finally
            {
                Native.FinalizeStatement(statement);
            }
        }

        public string? ReadJson()
        {
            var statement = Prepare("SELECT state_json FROM economy_snapshot WHERE id = 1");
            try
            {
                var status = Native.Step(statement);
                if (status == Native.Done)
                {
                    return null;
                }
                Check(status, Native.Row, "read economy snapshot");
                return Marshal.PtrToStringUTF8(Native.ColumnText(statement, 0))
                    ?? throw new InvalidDataException("Reading the stored economy JSON failed.");
            }
            finally
            {
                Native.FinalizeStatement(statement);
            }
        }

        private nint Prepare(string sql)
        {
            Check(Native.Prepare(handle, sql, -1, out var statement, 0), Native.Ok, sql);
            return statement;
        }

        private void Check(int status, int expected, string operation)
        {
            if (status != expected)
            {
                var detail = handle == 0 ? "database handle unavailable" : Marshal.PtrToStringUTF8(Native.ErrorMessage(handle));
                throw new IOException($"SQLite failed to {operation} (code {status}): {detail}");
            }
        }

        public void Dispose()
        {
            // Statements are finalized above. SQLite rolls back any open transaction when this connection closes.
            Native.Close(handle);
        }
    }

    private static class Native
    {
        private const string Library = "winsqlite3.dll";
        internal const int Ok = 0, Row = 100, Done = 101;
        internal const int ReadWrite = 2, Create = 4;
        internal static readonly nint Transient = -1;

        [DllImport(Library, EntryPoint = "sqlite3_open_v2", ExactSpelling = true)]
        internal static extern int Open([MarshalAs(UnmanagedType.LPUTF8Str)] string path, out nint database, int flags, nint vfs);

        [DllImport(Library, EntryPoint = "sqlite3_busy_timeout", ExactSpelling = true)]
        internal static extern int BusyTimeout(nint database, int milliseconds);

        [DllImport(Library, EntryPoint = "sqlite3_prepare_v2", ExactSpelling = true)]
        internal static extern int Prepare(nint database, [MarshalAs(UnmanagedType.LPUTF8Str)] string sql, int bytes, out nint statement, nint tail);

        [DllImport(Library, EntryPoint = "sqlite3_bind_text", ExactSpelling = true)]
        internal static extern int BindText(nint statement, int index, [MarshalAs(UnmanagedType.LPUTF8Str)] string text, int bytes, nint destructor);

        [DllImport(Library, EntryPoint = "sqlite3_step", ExactSpelling = true)]
        internal static extern int Step(nint statement);

        [DllImport(Library, EntryPoint = "sqlite3_column_text", ExactSpelling = true)]
        internal static extern nint ColumnText(nint statement, int column);

        [DllImport(Library, EntryPoint = "sqlite3_finalize", ExactSpelling = true)]
        internal static extern int FinalizeStatement(nint statement);

        [DllImport(Library, EntryPoint = "sqlite3_errmsg", ExactSpelling = true)]
        internal static extern nint ErrorMessage(nint database);

        [DllImport(Library, EntryPoint = "sqlite3_close", ExactSpelling = true)]
        internal static extern int Close(nint database);
    }
}
