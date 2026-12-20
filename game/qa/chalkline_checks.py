"""Compare Fairlead and Chalkline in isolated native games and browsers."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image, ImageChops

import sailframe_checks as suite
from caprail_checks import sensitive_routes
from fairlead_regression import salt_report
from fanlight_checks import paired
from filigree_checks import ARCHIVE, PLATE, SCRIPT, WORLD, browser, cerulean, local
from frontline_render_check import write
from glasswing_checks import signal
from keelson_checks import intervals
from moonwake_regression import digest
from sailcloth_checks import BOTH
from undertow_regression import interval_controls, salt

BASELINE = ARCHIVE / 'fairlead/regression/regression.json'
SIGNAL = ARCHIVE / 'glasswing/signal.json'


def client(folders, urls, recorded, prior, revisions):
    old, new = map(suite.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144
    updated = [path for path in atlas if path in changes]
    assert updated == [PLATE]
    assert new[PLATE] == '6a5e5fa5c4383e743042aeb90f827f0861fc076cb7442fa3e5fb71b38d62102e'
    trial = json.loads((ARCHIVE / 'fairlead/lift/paint/results.json').read_bytes())
    code = (folders[0] / 'wwwroot' / SCRIPT).read_bytes()
    for target, replacement in trial['choices']['bands']:
        assert code.count(target.encode()) == 1
        code = code.replace(target.encode(), replacement.encode())
    assert sha256(code).hexdigest() == new[SCRIPT]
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


def mask(rgb):
    red, green, blue = rgb.split()
    return ImageChops.lighter(red, ImageChops.lighter(green, blue)).point([0] + [255] * 255)


def signal_report(root, read, revisions, files):
    reference = json.loads(SIGNAL.read_bytes())
    a, b = [read(tag + '-signal-frames/playback') for tag in BOTH]
    assert [a['mapRevision'], b['mapRevision']] == revisions
    assert a['mapRevision'] == reference['after'] and a['source'] == reference['source']
    assert [a['source'], b['source']] == files['changed'][SCRIPT]
    assert a['chrome'] == b['chrome'] and a['faces'] == b['faces'] == 310
    assert a['files'] == reference['hashes'] and b['files'].keys() == a['files'].keys()
    assert a['unique'] == b['unique'] == reference['unique']
    assert len(a['files']) == 22 and len(reference['poses']) == 11
    rendering = {}
    for mode in ('webgl', 'canvas'):
        active = Image.new('L', (960, 540))
        for i, pose in enumerate(reference['poses']):
            name = pose + '-' + mode + '.webp'
            images = []
            for tag, sample in zip(BOTH, (a, b), strict=True):
                file = root / (tag + '-signal-frames') / name
                assert sha256(file.read_bytes()).hexdigest() == sample['files'][name]
                with Image.open(file) as frame:
                    assert frame.size == active.size
                    images.append(frame.convert('RGB'))
            if i == 0:
                initial = images
                paint = mask(ImageChops.difference(*images))
            # The marked strips must be static in both images throughout playback.
            changed = mask(ImageChops.difference(*images))
            assert changed.tobytes() == paint.tobytes()
            for start, current in zip(initial, images, strict=True):
                active = ImageChops.lighter(active, mask(ImageChops.difference(start, current)))
        overlap = ImageChops.darker(active, paint)
        assert active.getbbox() and paint.getbbox() and not overlap.getbbox()
        rendering[mode] = dict(activePixels=active.histogram()[255], paintPixels=paint.histogram()[255],
                               overlap=0, activeBounds=active.getbbox(), paintBounds=paint.getbbox())
    return dict(poses=reference['poses'], before=a['mapRevision'], after=b['mapRevision'], browser=a['chrome'],
                faces=b['faces'], size=[960, 540], priorSource=a['source'], source=b['source'],
                priorHashes=a['files'], hashes=b['files'], unique=b['unique'], rendering=rendering)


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
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions)
    for mode, item in result['intervals'].items():
        assert item['sha256']['before'] == recorded['intervals'][mode]['sha256']['after']
    playback = signal_report(root, read, revisions[WORLD], result['client'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'signal.json', playback)
    result['signal'] = dict(frames=len(playback['hashes']), unique=playback['unique'],
                            rendering=playback['rendering'],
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
    parser.add_argument('--suite', default='all', choices=(
        'all', 'native', 'local', 'browser', 'signal', 'salt', 'intervals', 'verify'))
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
        if args.suite in ('all', 'salt'):
            salt(root, folders[i], tag)
        if args.suite in ('all', 'intervals'):
            intervals(root, folders[i], tag)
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
