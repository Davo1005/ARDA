"""Cross 4 C5 foot positions with 7 phases of the same walk on Bookcloth.

Usage: python -B game/qa/moonwake_time.py URL WORK OUTPUT [--game PUBLICATION]
Without --game the pinned Bookcloth native poses are the input, not a new room.
"""
import argparse
import base64
import io
import gzip
import hashlib
import json
import math
import subprocess
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from lantern_readability import LIBRARY, PROBE, STANCES, scene
from skiff_readability import sample

QA = Path(__file__).resolve().parent
SOURCE = QA.parent / 'verification/arda-worlds/bookcloth'
TICKS = (11, 12)
STEPS = (3, 2, 1, 0)
GAITS = (-3, -2, -1, 0, 1, 2, 3, 'still')
MODES = ('off', 'on')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def replay(work, game):
    """Regenerate all four headings with the original room runner if requested."""
    archive = SOURCE/'cinder/native/after-cinder-readability'
    ref = json.loads(Path(f'{archive}-summary.json').read_bytes())
    raw = gzip.decompress(Path(f'{archive}.json.gz').read_bytes())
    assert digest(raw) == ref['feedSha256']
    build = None
    if game:
        (work/'sealed').mkdir(parents=True, exist_ok=True)
        subprocess.run(['dotnet', 'build', QA/'lantern_arrivals.csproj', '-c', 'Release',
                        '--artifacts-path', work/'obj', '-o', work/'bin', f'-p:GameDir={game}', '-v:q'], check=True)
        subprocess.run(['dotnet', work/'bin/BotNavigationChecks.dll', game,
                        work/'before-native.json', work/'sealed/before-cinder-static.json'], check=True)
        subprocess.run(['node', QA/'lantern_arrivals.mjs', game, work, 'before'], check=True)
        # The DLL records the build revision. Validate the local binary and both
        # reports independently, then compare every other byte.
        server = digest((game/'PrismYard.Server.dll').read_bytes())
        native = (work/'before-native.json').read_bytes()
        feed = (work/'sealed/before-cinder-readability.json').read_bytes()
        for report, name in [(native, 'nativeSha256'), (feed, 'feedSha256')]:
            assert json.loads(report)['serverSha256'] == server
            assert report.count(server.encode()) == 1
            pinned = report.replace(server.encode(), ref['serverSha256'].encode(), 1)
            assert digest(pinned) == ref[name], f'Bookcloth mismatch in {name}'
        build = dict(serverSha256=server, nativeSha256=digest(native), feedSha256=digest(feed))
    data = json.loads(raw)
    assert data['revision'] == ref['mapRevision'] and data['serverSha256'] == ref['serverSha256']
    assert ref['accepted'] == 368 and ref['totals'] == dict(none=332, c5=36)
    return data, ref, build


def frame(st, tick):
    return f'a7>c5/{st}/14/{(tick-11)*50}'


def c5(q):
    return next(a for a in q['actors'] if a['id'] == 'c5')


def pose_set(data, ref):
    poses, labels = data['poses'], data['labels']
    queries, lanes = {}, {}
    for st in STANCES:
        assert [t for t in range(23) if labels[frame(st,t)]['victim']] == list(TICKS)
        for t, block in ((10, 19), (13, 4)):
            assert ref['stops'][frame(st,t)]['blocks'] == [block]
        for tick in TICKS:
            id_ = frame(st,tick)
            q = poses[id_]
            p, cam = c5(q), q['camera']
            lane = f'{st}/{tick}'
            assert labels[id_]['victim'] == 'c5' and labels[id_]['pulse']
            assert len(q['actors']) == 15 and p['id'] == q['target'] == 'c5'
            assert p['modelId'] == 'wayfinder' and p['activeSlot'] == 19
            edge = ref['edges']['14/'+str((tick-11)*50)]
            assert edge['shelfMm'] > 0 and edge['wallMm'] > 0
            measurement = lanes[lane] = dict(key=id_, shot=labels[id_], yaw=cam['yaw'],
                                           pulseMarginsMm=[edge['shelfMm'],edge['wallMm']], feet={}, gait={})
            for delay in STEPS:
                # Use the exact sampled endpoint to preserve rounding in the production replay.
                old = c5(poses[frame(st,tick-delay)])
                feet = old if delay != 3 else q['presented']
                assert math.hypot(feet['x']-old['x'], feet['z']-old['z']) < 1e-10
                assert abs(math.hypot(feet['x']-p['x'], feet['z']-p['z']) - .05*delay) < 1e-10
                x = cam['x'] + (feet['x']-cam['x'])*(-18.625-cam['z'])/(feet['z']-cam['z'])
                gap = round(1000*(2.1-x), 4)
                if delay in (0,3):
                    assert gap == edge['nativeCentreMm' if delay == 0 else 'presentedCentreMm']
                # Mirror Arena.TryTargetDistance in plan view. Only the current
                # centre is used by the game. Other distances are diagnostics.
                normal = ((feet['x']-cam['x'])*math.cos(cam['yaw'])
                          - (feet['z']-cam['z'])*math.sin(cam['yaw']))
                perpendicular = round(abs(normal)*1000, 4)
                assert (perpendicular < 450) == (delay != 3)
                measurement['feet'][delay] = dict(x=feet['x'], z=feet['z'], centreGapMm=gap,
                                                  lineDistanceMm=perpendicular)
                for lag in GAITS:
                    step = c5(poses[frame(st,tick-lag)]) if lag != 'still' else p
                    amount = 0 if lag == 'still' else p['walkAmount']
                    phase = step['walkPhase']
                    if lag != 'still':
                        assert abs(phase-p['walkPhase'] + lag*math.pi/24) < 1e-10
                    measurement['gait'][lag] = dict(walkAmount=amount, walkPhase=phase)
                    actor = dict(p, x=feet['x'], z=feet['z'], walkPhase=phase, walkAmount=amount)
                    if lag == 0 and delay in (0,3):
                        assert actor == (p if delay == 0 else q['presented'])
                    queries[f'{lane}/{delay}/{lag}'] = dict(q, actors=[
                        actor if a['id']=='c5' else a for a in q['actors']])
    assert len(queries) == 256
    return queries, lanes


def verify(rows, lanes):
    # Require byte-equivalent sparse masks and colour deltas against Bookcloth.
    # Nightfold predates the new fittings. Keep its colour differences measurable.
    previous = SOURCE.parent/'nightfold/readability/after/motion.json'
    history = json.loads(previous.read_bytes())['observations']
    differences = {}
    for delay, variant in ((0, 'native'), (3, 'delayed')):
        archive = SOURCE/f'readability/after/cinder-{variant}.json.gz'
        old = json.loads(gzip.decompress(archive.read_bytes()))['rows']
        for mode in MODES:
            for lane, values in lanes.items():
                key = f'{lane}/{delay}/0'
                row = rows[mode][key]
                assert row == old[mode][values['key']], (mode,key)
                historic = history[variant]['rows'][mode][values['key']]
                assert all(row[field] == historic[field] for field in ('n','b','bodyRGB','sum'))
                assert bool(row['rgb']) == bool(historic['rgb'])
                if digest(str(row['pixels']).encode()) != historic['digest']:
                    differences[mode+'/'+key] = {f:[historic[f], row[f]] for f in historic
                                                if f != 'digest' and historic[f] != row[f]}
    assert len(differences)==12
    return differences


def measure(url, queries, lanes, revision):
    original = {k:q for k,q in queries.items() if k.endswith('/3/0')}
    photos = {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page, rev = scene(browser,url,LIBRARY)
        assert rev == revision
        page.evaluate(PROBE)
        rows = sample(page, queries, queries, photos)
        differences = verify(rows, lanes)
        # Remove a single visual instance and keep all teammates, lighting, and decorative meshes.
        shelf = page.evaluate("""()=>{
            const s=view.scene, chosen=s.instances.filter(i=>i.position[0]===4 && Math.abs(i.position[2]+19.0725)<1e-6);
            if (chosen.length!==1) throw Error(JSON.stringify(chosen));
            view.depot.setScene({...s, instances:s.instances.filter(i=>i!==chosen[0])},'cinder-library');
            return chosen[0];
        }""")
        assert shelf['mesh'] == 'frontline-screen-1'
        without = {k.rsplit('/',1)[0]+'/lift':q for k,q in original.items()}
        lifted = sample(page, without, without, photos)
        absent = {m: {k[:-4]+'0':v for k,v in lifted[m].items()} for m in MODES}
        assert all(v['bodyRGB']>0 for readings in absent.values() for v in readings.values())
        page.evaluate("()=>view.depot.setScene(view.scene,'cinder-library')")
        restored = sample(page, original, [], {})
        assert all(rows[m][k] == restored[m][k] for k in original for m in MODES)
        print('Removed',shelf,flush=True)
        print('Recovered pixels',[[v['bodyRGB'] for v in r.values()] for r in absent.values()])
        return browser.version, rows, photos, shelf, absent, differences


def summary(rows):
    def by_lag(mode, gait, metric):
        return [sum(rows[mode][f'{s}/{t}/{d}/{gait}'][metric]>0 for s in STANCES for t in TICKS)
                for d in STEPS]

    return {m: {str(g): {name:by_lag(m,g,name) for name in ('bodyRGB','rgb')}
                for g in GAITS} for m in MODES}


def gallery(out, photos):
    # A single lossless atlas of untouched pixels, cropped at the same
    # coordinates for each game frame. Check that no mask evidence is clipped.
    size = 24
    atlas = Image.new('RGB', (16*size, ((len(photos)+15)//16)*size))
    readings = {}
    for i, ((key, mode), (image, r)) in enumerate(photos.items()):
        atlas.paste(image.crop((168, 92, 192, 116)), (i%16*size,i//16*size))
        points = []
        for p in r['pixels']:
            x,y = p[0]%360-168, p[0]//360-92
            assert 0 <= x < size and 0 <= y < size
            points.append([x,y,p[1],p[2]])
        readings[f'{mode}/{key}'] = [i,r['bodyRGB'],r['rgb'],points]
    buf = io.BytesIO()
    atlas.save(buf,'PNG')
    source = (QA/'moonwake_time.html').read_text('utf8')
    page = source.replace('@@ATLAS@@', base64.b64encode(buf.getvalue()).decode())
    (out/'index.html').write_text(page.replace('@@DATA@@',json.dumps(readings,separators=(',',':'))),'utf8')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('url')
    cli.add_argument('work', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('--game',type=Path)
    args = cli.parse_args()
    data, ref, build = replay(args.work.resolve(), args.game.resolve() if args.game else None)
    queries, lanes = pose_set(data,ref)
    version, rows, photos, shelf, absent, differences = measure(args.url, queries, lanes, data['revision'])
    counts = summary(rows)
    print(counts)
    assert counts['off']['0'] == {'bodyRGB':[0,1,5,6],'rgb':[2,3,6,7]}
    assert counts['on']['0'] == {'bodyRGB':[0,1,4,6],'rgb':[2,3,7,8]}
    assert not any(r['b'] for readings in rows.values() for k,r in readings.items()
                   if k.split('/')[2]=='3' and not k.endswith('/still'))
    assert counts['on']['still']['bodyRGB'][0] == 1
    result = dict(revision=data['revision'], serverSha256=ref['serverSha256'], nativeSha256=ref['nativeSha256'],
                  feedSha256=ref['feedSha256'], freshNativeRun=bool(args.game), measuredBuild=build,
                  chrome=version, lanes=lanes,
                  key='A7 C5 stances / server tick / position lag / walk phase lag or still',
                  countOrder='position lag 3 2 1 0, steps at 60 Hz',
                  counts=counts, rows=rows, excluded=shelf, withoutShelf=absent,
                  bookclothMatchingEndpoints=32, nightfoldDigestDifferences=differences,
                  browserRestoreParity=True)
    args.output.mkdir(parents=True,exist_ok=True)
    gallery(args.output, photos)
    (args.output/'time.json').write_text(json.dumps(result,separators=(',',':'))+'\n','utf8')


if __name__ == '__main__':
    main()
