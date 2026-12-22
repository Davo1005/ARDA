"""Build and replay ARDA's loopback web ZIP from a local Git commit.

Requires Python 3.10+, Git and a .NET 10 SDK. No external package feeds or
accounts are used. Example from the repository root:

  python -I -B game/qa/verify_web_package.py --commit HEAD --checkpoint foldsignal

Use --checkpoint only when the named release.json describes this exact build.
Reuse an existing output directory safely. Every successful run creates a new
result subdirectory. The local ZIP is not a production hosting configuration.
"""
import argparse
from contextlib import contextmanager
from email.utils import formatdate
import gzip
import hashlib
import http.client
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from urllib.parse import quote
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
PROJECT = 'game/work/full-game/PrismYard.Server'
PRICING = 'finance/shop-usd-v1.json'
APP = 'PrismYard.Server'
DLL = APP + '.dll'
WEB_TYPES = {'.css', '.html', '.js', '.json', '.mp4', '.png', '.jpg', '.svg',
             '.wav', '.webp', '.mjs', '.woff', '.woff2', '.ico', '.ogg'}
SERVER = {DLL, APP + '.runtimeconfig.json', APP + '.deps.json',
          APP + '.staticwebassets.endpoints.json'}
MODES = {'casual', 'ranked', 'zone-control', 'relay-run', 'gun-game'}

WINDOWS = r"""@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
if not defined LOCALAPPDATA exit /b 1
set "profile=%LOCALAPPDATA%\ARDA\portable-web"
if not exist "%profile%" mkdir "%profile%" || exit /b 1
set "ECONOMY_DB_PATH=%profile%\economy.sqlite3"
set "SOCIAL_DB_PATH=%profile%\social.json"
set "Ranked__StorePath=%profile%\ranked.sqlite3"
set "Moderation__StorePath=%profile%\moderation.sqlite3"
set "Moderation__OwnerProfileId="
set "Identity__Mail__Mode=Loopback"
set "ASPNETCORE_ENVIRONMENT=Production"
echo ARDA local web game. Open http://127.0.0.1:5083/ when ready. Press Ctrl+C to stop.
rem Start with the Windows profile and these local game settings only. Kestrel
rem endpoints and recipient restrictions in a hosting shell otherwise take priority.
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -NonInteractive -Command ^
  "$ErrorActionPreference = 'Stop';" ^
  "$keep = 'SystemRoot','WINDIR','SystemDrive','ComSpec','PATH','PATHEXT','ProgramFiles','ProgramFiles(x86)','ProgramW6432','USERPROFILE','HOME','APPDATA','LOCALAPPDATA','TEMP','TMP','DOTNET_ROOT','DOTNET_ROOT_X64','DOTNET_ROOT_ARM64','DOTNET_CLI_TELEMETRY_OPTOUT','ECONOMY_DB_PATH','SOCIAL_DB_PATH','Ranked__StorePath','Moderation__StorePath','Identity__Mail__Mode','ASPNETCORE_ENVIRONMENT';" ^
  "foreach ($key in [Environment]::GetEnvironmentVariables().Keys) { if ($key -notin $keep) { [Environment]::SetEnvironmentVariable($key,$null,'Process') } };" ^
  "& dotnet.exe PrismYard.Server.dll --urls http://127.0.0.1:5083; exit $LASTEXITCODE"
if errorlevel 1 (
  echo Check for the ASP.NET Core Runtime 10 and a free port 5083.
  pause
  exit /b 1
)
popd
"""
LINUX = '''"""Start ARDA locally using the installed .NET runtime and system SQLite."""
import ctypes
import ctypes.util
import os
from pathlib import Path
import subprocess
import tempfile

default = Path.home() / ".local/share"
data = Path(os.environ.get("XDG_DATA_HOME") or default).resolve() / "ARDA/portable-web"
data.mkdir(parents=True, exist_ok=True)
lib = ctypes.util.find_library("sqlite3")
if not lib:
    raise SystemExit("Install the system SQLite 3 library first.")
sqlite = ctypes.CDLL(lib)
file = next(line.split(maxsplit=5)[5] for line in Path("/proc/self/maps").read_text().splitlines()
            if "/libsqlite3.so" in line)
with tempfile.TemporaryDirectory(prefix="arda-") as temp:
    (Path(temp) / "winsqlite3.dll").symlink_to(file)
    keep = ("PATH", "HOME", "LANG", "LC_ALL", "TZ", "TMPDIR", "XDG_DATA_HOME",
            "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "DOTNET_ROOT", "DOTNET_ROOT_X64",
            "DOTNET_ROOT_ARM64", "DOTNET_CLI_TELEMETRY_OPTOUT", "LD_LIBRARY_PATH")
    env = {name: os.environ[name] for name in keep if name in os.environ}
    env.update(Identity__Mail__Mode="Loopback", ECONOMY_DB_PATH=str(data/"economy.sqlite3"),
               SOCIAL_DB_PATH=str(data/"social.json"), Ranked__StorePath=str(data/"ranked.sqlite3"),
               Moderation__StorePath=str(data/"moderation.sqlite3"), Moderation__OwnerProfileId="",
               ASPNETCORE_ENVIRONMENT="Production",
               LD_LIBRARY_PATH=os.pathsep.join(filter(None, (temp, env.get("LD_LIBRARY_PATH")))))
    print("Open http://127.0.0.1:5083/ when ready. Press Ctrl+C to stop.", flush=True)
    try:
        raise SystemExit(subprocess.call(["dotnet", "PrismYard.Server.dll", "--urls",
                                          "http://127.0.0.1:5083"], env=env,
                                         cwd=Path(__file__).resolve().parent))
    except KeyboardInterrupt:
        pass
'''
NOTES = """ARDA | Local web game
Source commit {commit}

Extract the entire ZIP to an ordinary folder. Use a new folder for each build.
Keep the previous folder for rollback. Leave the console open while playing.

Windows: install Microsoft ASP.NET Core Runtime 10. Double-click Start-ARDA.cmd.
The launcher uses Windows PowerShell without loading your shell profile.
Linux: install ASP.NET Core Runtime 10, Python 3.10+ and system SQLite 3.
Run python3 Start-ARDA.py from the extracted folder.

Open http://127.0.0.1:5083/ in a browser when the server is listening.
Press Ctrl+C in the console to stop it. Run only one copy at a time.
This build is for local play only. Never expose it or its test mail to a network.
Use the account page to open local test mail. No accounts are included.

Your local saves are separate from the source checkout. The package uses
%LOCALAPPDATA%\\ARDA\\portable-web on Windows and
$XDG_DATA_HOME/ARDA/portable-web (default ~/.local/share/ARDA/portable-web)
on Linux. Keep a private backup of this data before changing versions.
Your browser stores preferences and postcards for this address and profile.
For rollback, stop the console and reopen the last working installation.
"""

# The framework provides a Brotli decoder. Keep the decoder project out of the ZIP.
BROTLI_CHECK = """using System.IO.Compression;
int count = 0;
foreach (var path in Directory.EnumerateFiles(args[0], "*.br", SearchOption.AllDirectories))
{
    using var stream = new BrotliStream(File.OpenRead(path), CompressionMode.Decompress);
    byte[] original = File.ReadAllBytes(path[..^3]);
    byte[] decoded = new byte[original.Length];
    stream.ReadExactly(decoded);
    if (stream.ReadByte() != -1 || !original.AsSpan().SequenceEqual(decoded))
        throw new InvalidDataException(Path.GetFileName(path));
    count++;
}
Console.WriteLine(count);
"""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT), *args])


def safe(name):
    path = PurePosixPath(name)
    require(not path.is_absolute() and path.as_posix() == name and name and
            not any(x.startswith('.') or x.endswith((' ', '.')) for x in path.parts)
            and not any(x in name for x in '\\:\n\r'), 'Invalid path: ' + name)
    return path


def export(commit, work):
    source = work / 'source'
    tar = work / 'source.tar'
    git('archive', '--format=tar', '--output=' + str(tar), commit, '--', PROJECT, PRICING)
    with tarfile.open(tar, 'r:') as archive:
        for member in archive:
            if member.isdir():
                continue
            path = safe(member.name)
            require(member.isfile() and (member.name == PRICING or
                    member.name.startswith(PROJECT + '/')), 'Unexpected source: ' + member.name)
            dest = source / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(member) as src, dest.open('xb') as out:
                shutil.copyfileobj(src, out)
    return source / PROJECT


def files(root):
    return {p.relative_to(root).as_posix(): p for p in sorted(root.rglob('*')) if p.is_file()}


def hashes(root):
    return {k: sha(p.read_bytes()) for k,p in files(root).items()}


def environment(work):
    # Only inherit the operating system and runtime locations. Never inherit player
    # identities, mail settings, hosting endpoints, publishing tokens or owner roles.
    keep = ('SystemRoot', 'WINDIR', 'SystemDrive', 'ComSpec', 'PATH', 'PATHEXT',
            'ProgramFiles', 'ProgramFiles(x86)', 'ProgramW6432', 'DOTNET_ROOT')
    env = {name: os.environ[name] for name in keep if name in os.environ}
    for key in ('APPDATA', 'LOCALAPPDATA', 'USERPROFILE', 'HOME', 'DOTNET_CLI_HOME',
                'NUGET_PACKAGES', 'TEMP', 'TMP', 'TMPDIR'):
        directory = work / 'sandbox' / key
        directory.mkdir(parents=True, exist_ok=True)
        env[key] = str(directory)
    env.update(DOTNET_NOLOGO='1', DOTNET_CLI_TELEMETRY_OPTOUT='1',
               DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE='1', DOTNET_CLI_UI_LANGUAGE='en-US')
    return env


def stamp_asset_headers(manifest, timestamp):
    """Keep generated HTTP metadata stable when exporting the same revision twice."""
    document = json.loads(manifest.read_bytes())
    require(document.get('ManifestType') == 'Publish' and document.get('Endpoints'),
            'Check the published asset manifest format')
    value = formatdate(timestamp, usegmt=True)
    for endpoint in document['Endpoints']:
        headers = [h for h in endpoint['ResponseHeaders'] if h['Name'].lower() == 'last-modified']
        require(len(headers) == 1, 'Check the number of asset modification headers')
        headers[0]['Value'] = value
    manifest.write_bytes(json.dumps(document, ensure_ascii=True, separators=(',', ':')).encode('ascii'))


def compile_project(cwd, output, config, env, revision):
    subprocess.run(['dotnet', 'publish', '-c', 'Release', '--nologo', '--disable-build-servers',
                    '--self-contained', 'false', '-o', str(output), '-p:UseAppHost=false',
                    '-p:DebugType=None', '-p:DebugSymbols=false', '-p:IsTransformWebConfigDisabled=true',
                    '-p:SourceRevisionId=' + revision, '-p:RestoreConfigFile=' + str(config)],
                   cwd=cwd, env=env, check=True)
    if (cwd / (APP + '.csproj')).is_file():
        # The SDK stamps originals and its generated Brotli/gzip siblings at different
        # moments. Archive the Git time for both, retaining ETags and integrity values.
        timestamp = int(git('show', '-s', '--format=%ct', revision).strip())
        stamp_asset_headers(output / (APP + '.staticwebassets.endpoints.json'), timestamp)


def decoder(work, config, env, commit):
    source = work / 'decoder'
    source.mkdir()
    (source/'Check.csproj').write_text(
        '<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net10.0</TargetFramework>'
        '<OutputType>Exe</OutputType><ImplicitUsings>enable</ImplicitUsings></PropertyGroup></Project>',
        encoding='utf-8')
    (source/'Program.cs').write_text(BROTLI_CHECK, encoding='utf-8')
    compile_project(source, work/'tools', config, env, commit)
    return work/'tools/Check.dll'


def inventory(source, package):
    expected = hashes(source/'wwwroot')
    for name in expected:
        path = safe(name)
        require(path.suffix in WEB_TYPES and path.name.lower()!='social.json',
                'Review unexpected web file: ' + name)
    web = hashes(package/'wwwroot')
    originals = {k:v for k,v in web.items() if not k.endswith(('.br','.gz'))}
    require(originals == expected, 'Published assets differ from the clean source')
    require(len({k.casefold() for k in web})==len(web), 'Case collision in published assets')
    require(set(files(package)) == SERVER | {'wwwroot/'+k for k in web}, 'Unexpected server files')
    return originals


def package_zip(package, archive, commit):
    (package/'Start-ARDA.cmd').write_bytes(WINDOWS.replace('\n','\r\n').encode('ascii'))
    (package/'Start-ARDA.py').write_bytes(LINUX.encode('utf-8'))
    (package/'README.txt').write_bytes(NOTES.format(commit=commit).encode('utf-8'))
    return zip_tree(package, archive)


def zip_tree(package, archive):
    """Add the file inventory and archive the already prepared publication."""
    listing = hashes(package)
    entries = ''.join(f'{h}  {name}\n' for name,h in listing.items())
    (package/'SHA256SUMS').write_bytes(entries.encode())
    expected = hashes(package)
    with ZipFile(archive,'x',compression=ZIP_DEFLATED) as z:
        for name,path in files(package).items():
            info = ZipInfo(name)
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info,path.read_bytes())
    return expected


def unpack(archive, target, expected):
    with ZipFile(archive) as z:
        require(z.namelist()==list(expected), 'ZIP inventory mismatch')
        for name in z.namelist():
            path = target / safe(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as f:
                f.write(z.read(name))
    require(hashes(target)==expected, 'Extracted files differ from the publication')
    web = target/'wwwroot'
    br = {p.with_suffix('') for p in web.rglob('*.br')}
    gz = {p.with_suffix('') for p in web.rglob('*.gz')}
    require(br and br==gz, 'Unmatched compressed web files')
    for plain in gz:
        require(gzip.decompress(Path(str(plain)+'.gz').read_bytes())==plain.read_bytes(),
                'Incorrect gzip sibling: ' + plain.name)
    return len(gz)


@contextmanager
def local_game(working, package, env, *, local_smtp_port=None, reuse_profile=False, tls_context=None):
    """Start an isolated game. Reopening a prior test profile requires explicit opt-in."""
    data = working/'profile'
    if reuse_profile:
        require(data.resolve().parent == working.resolve() and
                all((data/name).is_file() for name in ('economy.sqlite3', 'ranked.sqlite3')),
                'Restore the complete offline test profile before starting the server')
    else:
        data.mkdir()
    test = dict(env, Identity__Mail__Mode='Loopback', ASPNETCORE_ENVIRONMENT='Production',
                ECONOMY_DB_PATH=str(data/'economy.sqlite3'), SOCIAL_DB_PATH=str(data/'social.json'),
                Ranked__StorePath=str(data/'ranked.sqlite3'), Moderation__StorePath=str(data/'moderation.sqlite3'))
    if local_smtp_port is not None:
        require(type(local_smtp_port) is int and 0 < local_smtp_port <= 65535, 'Invalid test mail port')
        test.update(Identity__Mail__Mode='LocalSmtp', Identity__Mail__Host='127.0.0.1',
                    Identity__Mail__Port=str(local_smtp_port), Identity__Mail__From='game@arda.invalid')
    if sys.platform.startswith('linux'):
        import ctypes
        import ctypes.util
        library = ctypes.util.find_library('sqlite3')
        require(library, 'Install the system SQLite 3 runtime')
        handle = ctypes.CDLL(library)
        libpath = next(line.split(maxsplit=5)[5] for line in Path('/proc/self/maps').read_text().splitlines()
                       if '/libsqlite3.so' in line)
        library_link = data/'winsqlite3.dll'
        if reuse_profile and library_link.is_symlink():
            require(library_link.resolve() == Path(libpath).resolve(), 'Unexpected test SQLite library')
        else:
            library_link.symlink_to(libpath)
        test['LD_LIBRARY_PATH'] = str(data)
    scheme = 'https' if tls_context is not None else 'http'
    log = working/'startup.log'
    with log.open('wb') as stream:
        process = subprocess.Popen(['dotnet', DLL, '--urls', scheme+'://127.0.0.1:0'], cwd=package, env=test,
                                   stdout=stream, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        try:
            deadline = time.monotonic()+60
            while process.poll() is None and time.monotonic()<deadline:
                addresses = re.findall(rb'Now listening on: ([^\s]+)', log.read_bytes())
                if addresses:
                    require(len(addresses)==1 and re.fullmatch(scheme.encode()+rb'://127\.0\.0\.1:[1-9]\d*',addresses[0]),
                            'Expected one loopback-only listener')
                    port = int(addresses[0].rsplit(b':',1)[1])
                    break
                time.sleep(.15)
            else:
                raise RuntimeError(f'Extracted game failed to start, exit code {process.poll()}')
            if tls_context is not None:
                connection = http.client.HTTPSConnection('127.0.0.1',port,timeout=20,context=tls_context)
            else:
                connection = http.client.HTTPConnection('127.0.0.1',port,timeout=20)
            try:
                yield connection
                require(process.poll() is None, 'Game stopped unexpectedly')
            finally:
                connection.close()
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


def smoke(connection, web, release):
    def get(path):
        connection.request('GET', '/'+quote(path,safe='/?='))
        response = connection.getresponse()
        body = response.read()
        require(response.status==200, f'HTTP {response.status} on {path}')
        return body

    require(json.loads(get('health'))['status']=='ok','Health failed')
    catalog = json.loads(get('api/worlds'))['worlds']
    worlds = {item['key']:item['mapRevision'] for item in catalog}
    require(len(worlds)==len(catalog)==24, 'Expected 24 distinct worlds')
    if release:
        require(worlds==release['worlds'], 'World versions differ from the checkpoint')
        for name, digest in release['changedFiles'].items():
            require(web[name]==digest, 'Checkpoint asset mismatch: '+name)
    for key,revision in worlds.items():
        arena = json.loads(get('api/arena?world='+key))
        require(arena['world']==key and arena['mapRevision']==revision and arena['blocks'],
                'Invalid arena: '+key)
    modes = json.loads(get('api/modes'))
    require(modes['platform']=='web' and MODES.issubset(m['key'] for m in modes['modes']),
            'Incomplete web mode list')
    require(sha(get(''))==web['index.html'], 'Lobby mismatch')
    old_title=[]
    for name,digest in web.items():
        data = get(name)
        require(sha(data)==digest,'Served file differs: '+name)
        if name.endswith('.html') and b'prism yard' in data.lower():
            old_title.append(name)
    require('index.html' not in old_title and b'<title>ARDA' in get(''), 'Check the lobby title')
    return dict(worlds=worlds, modes=[m['key'] for m in modes['modes']],
                servedAssets=len(web), legacyTitlePages=old_title)


def build(args):
    revision = git('rev-parse','--verify','--end-of-options',args.commit+'^{commit}').decode().strip()
    require(re.fullmatch('[0-9a-f]{40,64}',revision), 'Specify a local commit')
    release = None
    if args.checkpoint:
        require(re.fullmatch('[a-z0-9-]+',args.checkpoint), 'Invalid checkpoint name')
        release = json.loads(git('show',revision+':game/verification/arda-worlds/'+args.checkpoint+'/release.json'))
    root = args.out.resolve()
    root.mkdir(parents=True,exist_ok=True)
    name = 'ARDA-local-web-'+revision[:12]
    with tempfile.TemporaryDirectory(dir=root) as temp:
        work = Path(temp)
        env = environment(work)
        version = subprocess.check_output(['dotnet','--version'],cwd=work,env=env,text=True).strip().splitlines()[-1]
        require(version.startswith('10.'),'Use a .NET 10 SDK')
        print(f'Packaging {revision} with .NET SDK {version}',flush=True)
        source = export(revision,work)
        config = work/'NuGet.Config'
        config.write_text('<configuration><packageSources><clear /></packageSources></configuration>',encoding='utf-8')
        package = work/'publish'
        compile_project(source,package,config,env,revision)
        original = inventory(source,package)
        check = decoder(work,config,env,revision)
        archive = work/(name+'.zip')
        expected = package_zip(package,archive,revision)
        moved = work/'Extracted copy'
        count = unpack(archive,moved,expected)
        checked = subprocess.check_output(['dotnet',str(check),str(moved/'wwwroot')],cwd=work,env=env,text=True)
        require(int(checked)==count, 'Brotli sibling count mismatch')
        print('Checking the unzipped game on an isolated loopback port',flush=True)
        with local_game(work,moved,env) as game:
            result = smoke(game,original,release)
        require(hashes(moved)==expected, 'Game wrote to its installation during the checks')
        digest = sha(archive.read_bytes())
        result.update(commit=revision, sdk=version, host=sys.platform, checkpoint=args.checkpoint,
                      archive=archive.name, sha256=digest, bytes=archive.stat().st_size,
                      files=len(expected), compressedPairs=count, serverSha256=expected[DLL],
                      inventorySha256=expected['SHA256SUMS'])
        final = Path(tempfile.mkdtemp(prefix=name+'-',dir=root))
        shutil.copyfile(archive, final/archive.name)
        require(sha((final/archive.name).read_bytes())==digest,'Final archive copy mismatch')
        (final/(archive.name+'.sha256')).write_bytes((digest+'  '+archive.name+'\n').encode())
        (final/'verification.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
        print('Verified',len(expected),'files,',count,'compressed pairs,',len(original),'served assets,',
              len(result['worlds']),'worlds,',len(result['modes']),'web modes')
        if result['legacyTitlePages']:
            print('Legacy title text on:', ', '.join(result['legacyTitlePages']))
        print('SHA-256',digest)
        print(final/archive.name)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--commit',default='HEAD',help='local Git revision')
    parser.add_argument('--out',type=Path,default=ROOT/'.local-check/release-audit')
    parser.add_argument('--checkpoint',help='optional recorded world release, e.g. foldsignal')
    build(parser.parse_args())
