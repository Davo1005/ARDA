"""Run the saved ARDA game or a single residential work-in-progress checkout."""
import argparse
import ctypes
import ctypes.util
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PROJECT = Path("game/work/full-game/PrismYard.Server")
PRICING = Path("finance/shop-usd-v1.json")
DRAFTS = ROOT / "context" / "city-drafts"


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def draft_files(name, entry, integrated):
    for relative, hashes in entry["files"].items():
        path = Path(relative)
        if path.parts[:2] != ("wwwroot", "assets") or ".." in path.parts:
            raise ValueError(f"Unexpected asset path in {name}: {path}")
        source = DRAFTS / name / path
        selected = integrated[relative]
        if checksum(ROOT / PROJECT / path) != selected.get("release", selected["draft"]):
            raise ValueError(f"{name}: the game copy of {relative} has changed. Reconcile it before applying this draft.")
        if checksum(source) != hashes["draft"]:
            raise ValueError(f"{name}: draft file is missing or has changed: {relative}")
        if "preview" in hashes:
            # A few saved scenes predate materials or fixtures used by today's
            # shared geometry. Keep the historical scene intact beside an adapter.
            adapter = source.with_name("preview-scene.js")
            saved = path.with_name("saved-house.js")
            if (path.name != "scene.js" or not source.is_file()
                    or checksum(adapter) != hashes["preview"] or not adapter.is_file()
                    or (ROOT / PROJECT / saved).exists() or saved.as_posix() in entry["files"]):
                raise ValueError(f"{name}: invalid scene preview or conflicting saved scene")
            yield saved, source
            yield path, adapter
        else:
            yield path, source if hashes["draft"] is not None else None


def prepare_preview(name, entry, integrated, directory):
    changes = {PROJECT / path: source for path, source in draft_files(name, entry, integrated[entry["city"]])}
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z", "--", PROJECT.as_posix(), PRICING.as_posix()], cwd=ROOT
    )
    paths = {Path(os.fsdecode(filename)) for filename in tracked.split(b"\0") if filename}
    # Include all selected houses when previewing one variant in a fresh working tree.
    paths.update(PROJECT / relative for files in integrated.values() for relative in files)
    paths.update(changes)
    for path in sorted(paths):
        source = changes.get(path, ROOT / path)
        if source is None:  # The saved edition predates this asset.
            continue
        target = directory / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    return directory / PROJECT


def local_environment(data, isolated):
    # Keep the OS profile for data protection and SDK caches. Kestrel endpoints
    # and mail restrictions from a hosting shell can override the local launcher.
    keep = {
        "SystemRoot", "WINDIR", "SystemDrive", "ComSpec", "PATH", "PATHEXT",
        "ProgramFiles", "ProgramFiles(x86)", "ProgramW6432", "USERPROFILE",
        "APPDATA", "LOCALAPPDATA", "HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME",
        "XDG_CACHE_HOME", "TEMP", "TMP", "TMPDIR", "LANG", "LC_ALL", "TZ",
        "LD_LIBRARY_PATH", "DOTNET_ROOT", "DOTNET_ROOT_X64", "DOTNET_ROOT_ARM64",
        "DOTNET_CLI_HOME", "NUGET_PACKAGES", "DOTNET_NOLOGO", "DOTNET_CLI_UI_LANGUAGE",
        "DOTNET_CLI_TELEMETRY_OPTOUT", "DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE",
    }
    environment = {key: os.environ[key] for key in keep if key in os.environ}
    if not isolated:
        # Preserve existing local database locations without giving a new
        # --data-dir profile the previous Ranked and moderation stores.
        for key, value in os.environ.items():
            name = key.lower().removeprefix("aspnetcore_").removeprefix("dotnet_")
            if name.replace("__", ":") in {"ranked:storepath", "moderation:storepath"}:
                environment[key] = value
    environment.update(Identity__Mail__Mode="Loopback", ECONOMY_DB_PATH=str(data/"economy.sqlite3"),
                       SOCIAL_DB_PATH=str(data/"social.json"))
    return environment


def configure_sqlite(environment, directory):
    if sys.platform == "win32":
        return
    if not sys.platform.startswith("linux"):
        raise RuntimeError("This launcher supports Windows and Linux.")
    library = ctypes.util.find_library("sqlite3")
    if not library:
        raise RuntimeError("Install the system SQLite 3 runtime (libsqlite3) before starting ARDA.")
    # The recorded build imports Windows' winsqlite3.dll. Resolve the same SQLite
    # C interface via the installed Linux library, scoped to this child process.
    handle = ctypes.CDLL(library)
    for line in Path("/proc/self/maps").read_text().splitlines():
        parts = line.split(maxsplit=5)
        if len(parts) == 6 and "/libsqlite3.so" in parts[5] and Path(parts[5]).is_file():
            (directory / "winsqlite3.dll").symlink_to(Path(parts[5]))
            previous = environment.get("LD_LIBRARY_PATH")
            environment["LD_LIBRARY_PATH"] = str(directory) + (os.pathsep + previous if previous else "")
            return
    raise RuntimeError(f"Cannot locate the file for {handle._name}.")


def main():
    manifest = json.loads((DRAFTS / "manifest.json").read_text(encoding="utf-8"))
    entries = manifest["drafts"]
    integrated = {city: entries[name]["files"] for city, name in manifest["integrated"].items()}
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--city-draft", choices=sorted(entries), help="Preview one saved house in a temporary game copy.")
    mode.add_argument("--check-drafts", action="store_true", help="Check saved files against the release and exit.")
    parser.add_argument("--port", type=int, default=5080)
    parser.add_argument("--data-dir", type=Path, help="Isolate local game stores and ignore hosting settings for this run.")
    args = parser.parse_args()
    if args.check_drafts:
        count = sum(len(list(draft_files(name, entry, integrated[entry["city"]]))) for name, entry in entries.items())
        print(f"Verified {count} file versions across {len(entries)} draft sets.")
        return 0
    if not 0 < args.port < 65536:
        parser.error("port must be between 1 and 65535")
    if not shutil.which("dotnet"):
        parser.error("Install the .NET 10 SDK and ensure dotnet is on PATH.")
    default_data = Path(os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_DATA_HOME") or Path.home()/".local/share")
    data = (args.data_dir or default_data/"ARDA"/"local-game").expanduser().resolve()
    data.mkdir(parents=True, exist_ok=True)
    environment = local_environment(data, isolated=args.data_dir is not None)
    with tempfile.TemporaryDirectory(prefix="arda-game-") as scratch:
        directory = Path(scratch)
        configure_sqlite(environment, directory)
        project = ROOT / PROJECT
        query = ""
        if args.city_draft:
            entry = entries[args.city_draft]
            project = prepare_preview(args.city_draft, entry, integrated, directory)
            query = "?world=" + entry["city"]
        origin = f"http://127.0.0.1:{args.port}"
        print(f"Open {origin}/{query} when the server is listening. Press Ctrl+C to stop.", flush=True)
        try:
            return subprocess.run(
                ["dotnet", "run", "--no-launch-profile", "--project", "PrismYard.Server.csproj", "--", "--urls", origin],
                cwd=project, env=environment
            ).returncode
        except KeyboardInterrupt:
            return 130


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))

