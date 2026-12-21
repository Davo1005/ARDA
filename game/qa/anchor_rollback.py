"""Check two verified Windows player ZIPs, restoring only closed disposable profiles.

Run with Playwright, Chrome and .NET 10 on Windows. Validation needs only Python.
Pass the two local player directories (ZIP + verification.json), or use --check
with just the output directory to audit against the repository's player receipts.
"""
from argparse import ArgumentParser
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import traceback

QA = Path(__file__).resolve().parent
sys.path.insert(0, str(QA))
from carryover_progress import BASE, Rehearsal, read, read_progress, sign_in
from lastseat_browser import CUSTOM, DEFAULT, SETTINGS
from verify_web_package import DLL, environment, hashes

UPDATED = [30, True, False, True]
# (installation, snapshot), 1 = previous, 2 = current.
RECOVERY = ((1, 2), (1, 1), (2, 2))
FIELDS = ('checkpoint', 'commit', 'sha256', 'serverSha256', 'inventorySha256')


def reference(checkpoint):
    assert re.fullmatch('[a-z0-9-]+', checkpoint)
    data = read(BASE/checkpoint/'player.json')
    assert data['checkpoint'] == checkpoint and len(data['worlds']) == 24
    return data


def install(source, destination):
    from trigger_upgrade import extract
    report = source/'verification.json'
    receipt = read(report)
    assert receipt == reference(receipt['checkpoint'])
    assert (source/receipt['archive']).stat().st_size == receipt['bytes']
    _, files = extract(report, destination)
    assert files[DLL] == receipt['serverSha256'] and len(files) == receipt['files']
    return files, {key: receipt[key] for key in FIELDS}


@contextmanager
def boot(app, work, origin=None):
    # Keep the first ephemeral loopback address across reinstalls because localStorage
    # is origin scoped. Never connect before our own process reports a successful bind.
    profile = work/'profile'
    if origin is None:
        profile.mkdir(parents=True)
    else:
        assert all((profile/name).is_file() for name in ('ranked.sqlite3', 'economy.sqlite3'))
    env = dict(environment(work), Identity__Mail__Mode='Loopback', ASPNETCORE_ENVIRONMENT='Production',
               ECONOMY_DB_PATH=str(profile/'economy.sqlite3'), SOCIAL_DB_PATH=str(profile/'social.json'),
               Ranked__StorePath=str(profile/'ranked.sqlite3'), Moderation__StorePath=str(profile/'moderation.sqlite3'))
    log = work/'startup.log'
    command = ['dotnet', DLL, '--urls', origin or 'http://127.0.0.1:0']
    with log.open('wb') as sink:
        proc = subprocess.Popen(command, cwd=app, env=env, stdout=sink, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            deadline = time.monotonic() + 30
            while proc.poll() is None and time.monotonic() < deadline:
                addresses = re.findall(rb'Now listening on: ([^\s]+)', log.read_bytes())
                if addresses:
                    assert len(addresses) == 1 and re.fullmatch(rb'http://127\.0\.0\.1:[1-9]\d*', addresses[0])
                    url = addresses[0].decode('ascii')
                    assert origin is None or origin == url
                    yield url
                    assert proc.poll() is None
                    return
                time.sleep(.15)
            raise RuntimeError('Isolated loopback startup failed')
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=10)


def audio(context, url, test, number, expected, change=None):
    from safestop_audio import settings
    # Close tabs and discard sessions between launches, keeping ordinary browser preferences.
    context.clear_cookies()
    page = context.new_page()
    page.set_default_timeout(10000)
    page.on('pageerror', lambda _: test.errors.append('page error'))
    sign_in(page, url, test.users[0])
    assert read_progress(page, url) == test.progress[number-1][0]
    initial = page.evaluate(SETTINGS)
    assert initial == expected
    if change:
        gain, muted, bed, steps = change
        settings(page, bed, steps, muted=muted, gain=gain)
        page.reload(wait_until='domcontentloaded')
        page.locator('#join').wait_for(state='visible')
    final = page.evaluate(SETTINGS)
    assert final == (change or initial)
    page.close()
    assert not test.errors
    return dict(initial=initial, final=final)


def rehearse(root, sources):
    from playwright.sync_api import sync_playwright
    apps, inventories, versions = {}, {}, []
    for n, source in enumerate(sources, 1):
        apps[n] = root/f'game-{n}'
        inventories[n], version = install(source, apps[n])
        versions.append(version)
    assert versions[0]['commit'] != versions[1]['commit']
    work = root/'active'
    origin = None
    series, snapshots, restores, sound = [], {}, [], []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        test = Rehearsal(browser, None)
        client = browser.new_context()
        for number, (before, after) in enumerate(((DEFAULT, CUSTOM), (CUSTOM, UPDATED)), 1):
            with boot(apps[number], work, origin) as url:
                origin = url
                series.append(test.play(url))
                sound.append(audio(client, url, test, number, before, after))
            data = work/'profile'
            backup = root/f'backup-{number}'
            shutil.copytree(data, backup)
            seal = hashes(backup)
            assert seal == hashes(data)
            test.check_storage(backup, number)
            snapshots[number] = (backup, seal)
        for index, (code, number) in enumerate(RECOVERY):
            print('Restoring snapshot', number, 'in installation', code, flush=True)
            target = root/f'restored-{index}'
            backup, seal = snapshots[number]
            restored = target/'profile'
            shutil.copytree(backup, restored)
            assert hashes(restored) == seal
            with boot(apps[code], target, origin) as url:
                test.confirm(url, number)
                sound.append(audio(client, url, test, number, UPDATED))
            storage = test.check_storage(restored, number)
            restores.append(dict(installation=code, snapshot=number, freshLogins=len(test.users),
                                 xp=test.progress[number-1][0][1]['xp'], storage=storage))
            assert all(hashes(path) == digest for path, digest in snapshots.values())
            assert hashes(work/'profile') == snapshots[2][1]
        client.close()
    assert all(hashes(app) == inventories[n] for n, app in apps.items())
    return dict(versions=versions, series=series, restores=restores, audio=sound,
                backupsUnchanged=True, activeProfileUnchanged=True, installationsUnchanged=True)


def verify(result, pair=None):
    versions = result['versions']
    assert len(versions) == 2 and versions[0]['commit'] != versions[1]['commit']
    if pair:
        assert [item['checkpoint'] for item in versions] == list(pair)
    for item in versions:
        receipt = reference(item['checkpoint'])
        assert item == {key: receipt[key] for key in FIELDS}
    series = [dict(rounds=['cyan', 'amber', 'cyan'], agreement=10, ratings=[1020, 980], xp=25),
              dict(rounds=['amber', 'amber'], agreement=10, ratings=[1000, 1000], xp=50)]
    sound = [dict(initial=DEFAULT, final=CUSTOM), dict(initial=CUSTOM, final=UPDATED)]
    restores = []
    for code, number in RECOVERY:
        sound.append(dict(initial=UPDATED, final=UPDATED))
        storage = dict(matches=number, ratings=10, deliveries=number, changes=number*10,
                       checkedDatabases=['economy.sqlite3', 'moderation.sqlite3', 'ranked.sqlite3'])
        restores.append(dict(installation=code, snapshot=number, freshLogins=10, xp=number*25, storage=storage))
    expected = dict(versions=versions, series=series, restores=restores, audio=sound,
                    backupsUnchanged=True, activeProfileUnchanged=True, installationsUnchanged=True)
    assert json.dumps(result, sort_keys=True) == json.dumps(expected, sort_keys=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--previous', type=Path)
    parser.add_argument('--current', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--pair', nargs=2, metavar=('OLD', 'NEW'),
                        help='Require these checkpoint names in this order, e.g. ratchet anchor')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions.')
    path = args.out/'results.json'
    if args.check:
        if args.previous or args.current:
            parser.error('The offline check uses repository receipts. Pass --pair to pin checkpoint names.')
        verify(read(path), args.pair)
    else:
        if os.name != 'nt' or not args.previous or not args.current or path.exists():
            parser.error('Use Windows with --previous, --current and a fresh output.')
        with TemporaryDirectory(prefix='arda-rollback-') as tmp:
            result = rehearse(Path(tmp).resolve(), (args.previous, args.current))
        verify(result, args.pair)
        args.out.mkdir(exist_ok=True, parents=True)
        with path.open('xb') as file:
            file.write((json.dumps(result, indent=2)+'\n').encode())
    print('Verified two builds, ten Ranked profiles, three recoveries and same-origin audio.')


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        # Playwright failures may contain an account or a private test-mail URL.
        frames = [f'{Path(frame.filename).name}:{frame.lineno}' for frame in traceback.extract_tb(error.__traceback__)
                  if Path(frame.filename).parent == QA]
        sys.exit(f'Rollback check failed ({type(error).__name__}) at {" > ".join(frames)}')
