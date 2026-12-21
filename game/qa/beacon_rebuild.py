"""Compare a Git rebuild with the previous local ZIP pair and reviewed receipts.

Set --previous to the directory holding player/ and internal-server/. Set --rebuilt
to a fresh directory with one verify_web_package.py run below player/ and one
dispatch_stage.py run in internal-server/. Use --check to audit the saved summary
against repository receipts with only Python. All input archives are read-only.
"""
from argparse import ArgumentParser
from email.utils import formatdate
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

QA = Path(__file__).resolve().parent
sys.path.insert(0, str(QA))
from dispatch_stage import check_inputs, check_output
from verify_web_package import DLL, MODES, SERVER, git, safe, sha

LABELS = ('player', 'internal-server')
LAUNCH = {'Start-ARDA.cmd', 'Start-ARDA.py', 'README.txt'}
FIELDS = ('bytes', 'files', 'servedAssets', 'compressedPairs', 'inventorySha256', 'serverSha256')


def read(path):
    return json.loads(path.read_bytes())


def inspect(archive, receipt, stamp):
    assert archive.stat().st_size == receipt['bytes']
    digest = sha(archive.read_bytes())
    assert digest == receipt['sha256']
    with ZipFile(archive) as z:
        names = z.namelist()
        assert len(names) == len({name.casefold() for name in names}) == receipt['files']
        for name in names:
            safe(name)
        files = {name: sha(z.read(name)) for name in names if name != 'SHA256SUMS'}
        listing = z.read('SHA256SUMS')
        assert sha(listing) == receipt['inventorySha256']
        assert listing == ''.join(f'{v}  {k}\n' for k, v in files.items()).encode()
        assert files[DLL] == receipt['serverSha256']
        manifest = json.loads(z.read('PrismYard.Server.staticwebassets.endpoints.json'))
        assert manifest['ManifestType'] == 'Publish'
        for endpoint in manifest['Endpoints']:
            dates = [h['Value'] for h in endpoint['ResponseHeaders'] if h['Name'].lower() == 'last-modified']
            assert dates == [stamp]
    web = {name[8:]: value for name, value in files.items()
           if name.startswith('wwwroot/') and not name.endswith(('.br', '.gz'))}
    assert len(web) == receipt['servedAssets']
    gzip = {name[:-3] for name in files if name.endswith('.gz')}
    assert len(gzip) == receipt['compressedPairs'] and gzip <= files.keys()
    assert gzip == {name[:-3] for name in files if name.endswith('.br')}
    if receipt.get('internalOnly'):
        check_output(files, web, receipt['excluded'])
    else:
        assert {name for name in files if not name.startswith('wwwroot/')} == SERVER | LAUNCH
    return digest, web, len(manifest['Endpoints'])


def compare(previous, rebuilt, refs):
    stamp = formatdate(int(git('show', '-s', '--format=%ct', refs['player']['commit'])), usegmt=True)
    results, originals = {}, {}
    for label, ref in refs.items():
        old = previous/label
        fresh, = (rebuilt/label).rglob('verification.json')
        assert read(old/'verification.json') == ref
        trial = read(fresh)
        if label == 'internal-server':
            # The game clock and players move during new browser captures.
            photos = trial['browser']['photos']
            assert set(photos) == set(ref['browser']['photos']) == {'ready', 'reload', 'sprint'}
            for name, digest in photos.items():
                assert sha((fresh.parent/'screens'/(name+'.jpg')).read_bytes()) == digest
            assert {k: v for k, v in trial.items() if k != 'browser'} == {
                k: v for k, v in ref.items() if k != 'browser'}
            assert {k: v for k, v in trial['browser'].items() if k != 'photos'} == {
                k: v for k, v in ref['browser'].items() if k != 'photos'}
        else:
            assert trial == ref
        original, copy = old/ref['archive'], fresh.parent/ref['archive']
        assert not original.samefile(copy)
        before, web, count = inspect(original, ref, stamp)
        after, originals[label], repeated = inspect(copy, ref, stamp)
        assert count == repeated and originals[label] == web
        with original.open('rb') as first, copy.open('rb') as second:
            while block := first.read(1024*1024):
                assert block == second.read(len(block))
            assert not second.read(1)
        results[label] = dict(previous=before, rebuilt=after, byteIdentical=True,
                              endpointDates=count, **{k: trial[k] for k in FIELDS})
    server = refs['internal-server']
    check_inputs(originals['player'], originals['internal-server'], server['excluded'])
    return dict(commit=server['commit'], sdk=server['sdk'], archives=results,
                worlds=len(server['worlds']), modes=len(server['modes']),
                missing404=len(server['missing404']), mailAccepted=server['browser']['received'],
                mailRejected=server['browser']['rejected'])


def verify(report, refs):
    player, server = (refs[label] for label in LABELS)
    assert player['commit'] == server['commit'] and player['sdk'] == server['sdk']
    assert len(player['worlds']) == 24 and player['worlds'] == server['worlds']
    assert player['modes'] == server['modes'] and set(player['modes']) == MODES
    assert player['serverSha256'] == server['serverSha256']
    assert server['internalOnly'] and server['installationUnchanged'] and len(server['excluded']) == 5
    assert len(set(server['missing404'])) == 20
    browser = server['browser']
    assert all(browser[k] for k in ('localMailbox404', 'linkVerified', 'codeVerified', 'returnLogin'))
    assert (browser['received'], browser['rejected'], browser['trailerRequests']) == (2, 1, 0)
    expected = {}
    for name, ref in refs.items():
        # The reviewed SDK generates two routes per plain file and eight more per encoded pair.
        routes = 2*ref['servedAssets'] + 8*ref['compressedPairs']
        expected[name] = dict(previous=ref['sha256'], rebuilt=ref['sha256'], byteIdentical=True,
                              endpointDates=routes, **{k: ref[k] for k in FIELDS})
    summary = dict(commit=player['commit'], sdk=player['sdk'], archives=expected,
                   worlds=24, modes=5, missing404=20, mailAccepted=2, mailRejected=1)
    assert json.dumps(report, sort_keys=True) == json.dumps(summary, sort_keys=True)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('report', type=Path)
    parser.add_argument('--previous', type=Path)
    parser.add_argument('--rebuilt', type=Path)
    parser.add_argument('--checkpoint', default='anchor')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if not __debug__ or not re.fullmatch('[a-z0-9-]+', args.checkpoint):
        parser.error('Enable assertions and specify a valid checkpoint.')
    directory = QA.parent/'verification/arda-worlds'/args.checkpoint
    refs = {label: read(directory/(label+'.json')) for label in LABELS}
    assert refs['player']['checkpoint'] == args.checkpoint
    if args.check:
        if args.previous or args.rebuilt:
            parser.error('Use --check only for saved summaries.')
        verify(read(args.report), refs)
    else:
        if not args.previous or not args.rebuilt or args.report.exists():
            parser.error('Specify both archive roots and a new output file.')
        report = compare(args.previous, args.rebuilt, refs)
        verify(report, refs)
        with args.report.open('xb') as dest:
            dest.write((json.dumps(report, indent=2)+'\n').encode())
    print('Verified both player and internal server rebuild receipts.')
