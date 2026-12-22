"""Repeat the existing first-shot and reload workflow on a matched pair of local builds.

Run PLAYER INTERNAL_SERVER OUT or replay --check OUT. PLAYER is extracted,
INTERNAL_SERVER holds the film-free ZIP and verification.json. The player
receipt defaults to boxed/player/verification.json beside the server folder.
"""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from threading import Barrier
from time import monotonic
import traceback

QA = Path(__file__).resolve().parent
sys.path.insert(0, str(QA))
# Pin the exact helper that waits for both the peer's shot and the local
# reload control, asserts one outbound reload and retains the 9 s timeout.
MAIL = 'a0011d0fd3d42969b3ae25ee8423c95f3342fac6835727cd43ae97564bca853d'
EXPECTED = dict(received=2, rejected=1, localMailbox404=True, codeVerified=True,
                linkVerified=True, returnLogin=True, trailerRequests=0, world='yerevan',
                activePlayers=2, crouch=True, shots=1, loaded=12, reserve=23, knifeSprint=True)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify(data, folder):
    """Replay the two result groups without Chrome, .NET, profiles or mail."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert set(data) == {'commit','playerSha256','archiveSha256','serverSha256','sharedAssets',
                         'loopbackOnly','dispatchMailSha256','stockTimeoutMs','installationUnchanged',
                         'serial','concurrent'}
    assert re.fullmatch('[0-9a-f]{40}', data['commit'])
    for key in ('playerSha256','archiveSha256','serverSha256'):
        assert re.fullmatch('[0-9a-f]{64}', data[key])
    assert data['playerSha256'] != data['archiveSha256']
    assert data['dispatchMailSha256'] == MAIL and data['stockTimeoutMs'] == 9000
    assert data['loopbackOnly'] is data['installationUnchanged'] is True
    assert data['sharedAssets'] == 1247
    assert (len(data['serial']),len(data['concurrent'])) == (3,2)
    versions = set()
    for n,row in enumerate(data['serial'] + data['concurrent'],1):
        assert row['ok'] is True and row['index'] == n
        assert type(row['ms']) is int and row['ms'] > 0
        assert re.fullmatch(r'\d+(?:\.\d+){3}',row['chrome'])
        versions.add(row['chrome'])
        assert row == dict(EXPECTED, ok=True, index=n, chrome=row['chrome'], ms=row['ms'])
    assert len(versions) == 1
    return dict(serial=3, concurrent=2, shots=5, reloads=5, timeouts=0)


def trial(package, index, gate):
    from dispatch_mail import mailbox, play
    from verify_web_package import local_game, environment
    start = monotonic()
    try:
        # Keep even the transient captures, accounts and logs out of the report.
        with TemporaryDirectory(prefix='arda-dispatch-') as scratch:
            work = Path(scratch)
            captures = work/'captures'
            captures.mkdir()
            with mailbox() as sink, local_game(work, package, environment(work),
                    local_smtp_port=sink.server_address[1]) as server:
                assert server.port not in (5080,5081)
                if gate is not None:
                    gate.wait(timeout=60)
                result = play(f'http://127.0.0.1:{server.port}', sink, captures)
                photos = result.pop('photos')
                assert set(photos) == {'ready','reload','sprint'}
                for name,stamp in photos.items():
                    assert digest(captures/(name+'.jpg')) == stamp
                assert result == dict(EXPECTED, chrome=result['chrome'])
                result['ok'] = True
    except Exception as error:
        if gate is not None:
            gate.abort()
        # Browser messages can contain private URLs. Preserve the helper line
        # and the exception class only, so a failed run remains diagnosable.
        frames = traceback.extract_tb(error.__traceback__)
        result = dict(ok=False, error=type(error).__name__,
                      stage=[f.lineno for f in frames if Path(f.filename).name=='dispatch_mail.py'])
    result.update(index=index, ms=round((monotonic()-start)*1000))
    print(index, 'passed' if result['ok'] else result['error'], result['ms'], 'ms', flush=True)
    return result


def run(player, receipt, server, out):
    from dispatch_stage import reopen
    from verify_web_package import hashes
    assert digest(QA/'dispatch_mail.py') == MAIL
    portable = json.loads(receipt.read_bytes())
    inventory = hashes(player)
    assert inventory.pop('SHA256SUMS') == portable['inventorySha256']
    assert inventory == {s[66:]:s[:64] for s in (player/'SHA256SUMS').read_text('utf8').splitlines()}
    assert inventory['PrismYard.Server.dll'] == portable['serverSha256']
    archive = receipt.parent/('ARDA-local-web-'+portable['commit'][:12]+'.zip')
    if archive.is_file():
        assert digest(archive) == portable['sha256']
    with TemporaryDirectory(prefix='arda-internal-') as scratch:
        root = Path(scratch)
        internal,web = reopen(server,root)
        package = root/'extracted'
        assert internal['commit'] == portable['commit']
        assert internal['serverSha256'] == portable['serverSha256']
        assert internal['sourceLobby'] == inventory['wwwroot/index.html']
        assert internal['lobbySha256'] == web['index.html']
        assert all(inventory['wwwroot/'+k] == v for k,v in web.items() if k!='index.html')
        before = hashes(package)
        data = dict(commit=portable['commit'], playerSha256=portable['sha256'],
                    archiveSha256=internal['sha256'], serverSha256=internal['serverSha256'],
                    sharedAssets=len(web)-1, loopbackOnly=True, dispatchMailSha256=MAIL,
                    stockTimeoutMs=9000)
        out.mkdir(parents=True, exist_ok=False)
        data['serial'] = [trial(package,n,None) for n in (1,2,3)]
        gate = Barrier(2)
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(trial,package,n,gate) for n in (4,5)]
            data['concurrent'] = [job.result() for job in futures]
        data['installationUnchanged'] = hashes(package) == before
    raw = (json.dumps(data,indent=2)+'\n').encode()
    assert not re.search(rb'://|@|127[.]0[.]0[.]1|password|profileId|secret|token|localhost|cookie',raw,re.I)
    (out/'summary.json').write_bytes(raw)
    return data


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('player',nargs='?',type=Path)
    parser.add_argument('server',nargs='?',type=Path)
    parser.add_argument('out',nargs='?',type=Path)
    parser.add_argument('--player-receipt',type=Path)
    parser.add_argument('--check',type=Path,metavar='OUT')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.check:
        if args.player or args.server or args.out or args.player_receipt:
            parser.error('Use --check OUT alone')
        folder = args.check
        report = json.loads((folder/'summary.json').read_bytes())
    else:
        if not all((args.player,args.server,args.out)):
            parser.error('Specify PLAYER INTERNAL_SERVER OUT')
        game,stage,folder = [p.resolve() for p in (args.player,args.server,args.out)]
        if folder.exists() or folder.is_relative_to(game) or folder.is_relative_to(stage):
            parser.error('Use a fresh output folder outside both packages')
        record = args.player_receipt or stage.parent/'player/verification.json'
        report = run(game,record,stage,folder)
    print(verify(report,folder))
