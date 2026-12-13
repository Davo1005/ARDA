using System.Runtime.InteropServices;

namespace PrismYard.Server;

// Each operation opens its own connection. Closing an uncommitted writer rolls back the entire match.
internal sealed class RankedDatabase : IDisposable
{
    private readonly nint db;

    internal RankedDatabase(string path)
    {
        var opened = Native.sqlite3_open_v2(path, out db, 6, 0);
        try
        {
            Check(opened, "open");
            Check(Native.sqlite3_busy_timeout(db, 10000), "set busy timeout");
        }
        catch { Dispose(); throw; }
    }

    internal string? Scalar(string sql, params string[] values) => Run(sql, values, read: true);
    internal void Execute(string sql, params string[] values) => Run(sql, values, read: false);

    private string? Run(string sql, string[] values, bool read)
    {
        Check(Native.sqlite3_prepare_v2(db, sql, -1, out var statement, 0), "prepare statement");
        try
        {
            for (var index = 0; index < values.Length; index++)
                Check(Native.sqlite3_bind_text(statement, index + 1, values[index], -1, -1), "bind parameter");
            var status = Native.sqlite3_step(statement);
            if (status == 101) return null;
            if (read && status == 100)
                return Marshal.PtrToStringUTF8(Native.sqlite3_column_text(statement, 0));
            throw new IOException($"Executing ranked database statement failed (SQLite {status}).");
        }
        finally { Native.sqlite3_finalize(statement); }
    }

    private static void Check(int code, string operation)
    {
        if (code != 0) throw new IOException($"Ranked database could not {operation} (SQLite {code}).");
    }

    public void Dispose() => Native.sqlite3_close(db);

    private static class Native
    {
        private const string Library = "winsqlite3.dll";
        [DllImport(Library)] internal static extern int sqlite3_open_v2([MarshalAs(UnmanagedType.LPUTF8Str)] string path, out nint db, int flags, nint vfs);
        [DllImport(Library)] internal static extern int sqlite3_busy_timeout(nint db, int milliseconds);
        [DllImport(Library)] internal static extern int sqlite3_prepare_v2(nint db, [MarshalAs(UnmanagedType.LPUTF8Str)] string sql, int size, out nint stmt, nint tail);
        [DllImport(Library)] internal static extern int sqlite3_bind_text(nint stmt, int column, [MarshalAs(UnmanagedType.LPUTF8Str)] string value, int size, nint destructor);
        [DllImport(Library)] internal static extern int sqlite3_step(nint stmt);
        [DllImport(Library)] internal static extern nint sqlite3_column_text(nint stmt, int column);
        [DllImport(Library)] internal static extern int sqlite3_finalize(nint stmt);
        [DllImport(Library)] internal static extern int sqlite3_close(nint db);
    }
}
