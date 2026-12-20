"""Glasswing gameplay and signal checks on separate Keelson and candidate publications."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

import bluewire_views
import sailframe_checks as suite
from caprail_checks import sensitive_routes
from fanlight_checks import paired
from filigree_checks import ARCHIVE, PLATE, SCRIPT, WORLD, browser, cerulean, local
from frontline_render_check import write
from moonwake_regression import digest
from sailcloth_checks import BOTH

BASELINE = ARCHIVE / 'keelson/checks/regression.json'
SIGNAL = ARCHIVE / 'filigree/signal.json'


def signal(root, package, i):
    archive = json.loads(SIGNAL.read_bytes())
    folder = root / (BOTH[i] + '-signal-frames')
    with suite.serve(package, root, (7257, 7258)[i]) as url, sync_playwright() as pw, \
            pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
        playback, mesh = bluewire_views.capture(chrome, url, folder, archive['poses'])
        playback['chrome'] = chrome.version
    playback['faces'] = mesh['faces']
    playback['source'] = sha256((package / 'wwwroot' / SCRIPT).read_bytes()).hexdigest()
    playback['unique'] = {mode: len({playback['files'][pose + '-' + mode + '.webp'] for pose in archive['poses']})
                          for mode in ('canvas', 'webgl')}
    assert playback['unique'] == archive['unique']
    write(folder / 'playback.json', playback)
    print(BOTH[i], 'signal', playback['unique'], 'identical to Filigree', playback['files'] == archive['hashes'])


def client(folders, urls, recorded, prior, revisions):
    old, new = map(suite.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144
    updated = [path for path in atlas if path in changes]
    assert updated == [PLATE]
    assert new[PLATE] == '70ba333dbbc01eb4afafe870dd3d7245197609662e16e84fb900f9c7de91d18c'
    assert new[SCRIPT] == 'b7ccf2efc85b0b5dacf303ca6a3b566bd919b5f2af54dcb80d4d0e2e3a13bf0b'
    assert changes == updated + [SCRIPT, SCRIPT + '.br', SCRIPT + '.gz']
    served = [SCRIPT] + sorted(k for k in atlas if k.split('/')[-1].startswith('16-'))
    assert len(served) == 7
    for i, (url, files) in enumerate(zip(urls, (old, new), strict=True)):
        for world, pair in revisions.items():
            payload = json.loads(suite.served(url, 'api/arena?world=' + world))
            assert payload.pop('mapRevision') == pair[i] and payload['world'] == world
            assert digest(payload) == prior['servedLayouts'][world]
        for path in served:
            assert sha256(suite.served(url, path)).hexdigest() == files[path]
        suite.invoke('node', '-e', """
            const read = require('node:fs').readFileSync, z = require('node:zlib'), file = process.argv[1]
            const moduleBytes = read(file)
            if (!moduleBytes.equals(z.gunzipSync(read(file + '.gz'))) ||
                !moduleBytes.equals(z.brotliDecompressSync(read(file + '.br')))) process.exit(1)
            """, folders[i] / 'wwwroot' / SCRIPT)
    return dict(files=len(new), before=digest(old), after=digest(new), sha256=digest(new),
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served}, tested=digest(new),
                atlas=dict(unchanged=len(atlas) - len(updated), updated=updated,
                           testedPlate=new[PLATE], servedPlate=new[PLATE]))


def signal_report(read, revisions, files):
    reference = json.loads(SIGNAL.read_bytes())
    a, b = [read(tag + '-signal-frames/playback') for tag in BOTH]
    assert [a['mapRevision'], b['mapRevision']] == revisions
    assert a['mapRevision'] == reference['after'] and a['source'] == reference['source']
    assert [a['source'], b['source']] == files['changed'][SCRIPT]
    assert a['chrome'] == b['chrome'] and [a['faces'], b['faces']] == [304, 310]
    assert a['files'] == b['files'] == reference['hashes']
    assert a['unique'] == b['unique'] == reference['unique']
    assert len(a['files']) == 22 and len(reference['poses']) == 11
    return dict(poses=reference['poses'], before=a['mapRevision'], after=b['mapRevision'],
                width=16, priorSource=a['source'], source=b['source'], browser=a['chrome'],
                faces=[a['faces'], b['faces']], hashes=b['files'], unique=b['unique'])


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    recorded = json.loads(BASELINE.read_bytes())
    prior = json.loads(suite.REFERENCE.read_bytes())
    hashes = [sha256((path / 'PrismYard.Server.dll').read_bytes()).hexdigest() for path in folders]
    assert hashes[0] == recorded['assemblies']['after']
    controls = paired(root, *folders, {WORLD})
    stations = controls['stations']
    revisions = stations['revisions']
    assert stations['beforeSha256'] == recorded['stations']['afterSha256']
    assert all(pair[0] == recorded['stations']['revisions'][k][1] for k, pair in revisions.items())
    result, _ = suite.gameplay(read, root, hashes, revisions, prior)
    for key, value in result.items():
        if key == 'quay':
            assert all(part == recorded[key][k] for k, part in value.items())
        else:
            assert value == recorded[key], key
    for key in ('stations', 'audio', 'guidedWalks', 'stops', 'guidedFrames', 'directedPaths', 'pairedFrames',
                'storyExits', 'staticFrames', 'floorChecks', 'lightingHeadings'):
        result[key] = controls[key]
    assert all(v['turnWithoutFootsteps'] for v in result['audio'].values())
    progress = read('progress')
    assert digest(progress) == prior['progressSha256'] and progress['total'] == 98
    assert controls['walkModulesSha256'] == prior['walkModulesSha256']
    result.update(client=client(folders, urls, recorded, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)), cerulean=cerulean(read, revisions, hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    playback = signal_report(read, revisions[WORLD], result['client'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'signal.json', playback)
    result['signal'] = dict(frames=len(playback['hashes']), unique=playback['unique'],
                            sha256=sha256((out / 'signal.json').read_bytes()).hexdigest())
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['cerulean']['circuits'])


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', choices=('all', 'native', 'local', 'browser', 'signal', 'verify'),
                        default='all')
    parser.add_argument('--stage', choices=BOTH)
    args = parser.parse_args()
    root = args.scratch.resolve()
    root.mkdir(parents=True, exist_ok=True)
    folders = args.before.resolve(), args.after.resolve()
    for i, tag in enumerate(BOTH):
        if args.stage and tag != args.stage:
            continue
        if args.suite in ('all', 'native'):
            suite.native(root, folders[0], folders[i], tag)
            suite.invoke('node', suite.QA / 'guided_walk_exit_check.mjs', output=root / (tag + '-exit.txt'))
        if args.suite in ('all', 'local'):
            local(root, folders, i)
        if args.suite in ('all', 'signal'):
            signal(root, folders[i], i)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7256) as old, suite.serve(folders[1], root, 7259) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
