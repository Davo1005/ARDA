"""Re-run the counter room and compare the offline clockmaker recess in the browser only."""
import argparse
import base64
import gzip
import io
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
import brassline_edges as b
from prismline_art import FRAME, LOAD

WORK = Path('.local-check/shutterfin-art')
REFERENCE = b.ARCHIVE / 'brassline/edges'
# Both west jamb boards keep their 65 mm face. Reveal only a millimetre
# over the original stone. Do not modify the block, plaster or shutter.
OLD = 'for(const z of [31.705,33.397])box(m,walnut,-20,1.31,z,.29,2.62,.065);'
NEW = 'for(const z of [31.6535,33.4565])box(m,walnut,-20,1.31,z,.252,2.62,.065);'
PARTS = ('full', 'body', 'gear')


def recess(route):
    response = route.fetch()
    src = response.text()
    assert src.count(OLD) == 1
    route.fulfill(response=response, body=src.replace(OLD, NEW))


def measure(browser, data, work, url, area, pilot=False):
    ctx = browser.new_context(viewport=dict(width=640, height=360))
    if pilot:
        assert area == b.ROSE
        ctx.route('**/clockmakers-room.js*', recess)
    work.mkdir(exist_ok=True, parents=True)
    for part in PARTS:
        result = b.capture(ctx, data, url, area, part)
        b.write(work / f'{area}-{part}.json', result)
        print(area, part, len(result), 'pilot' if pilot else 'published', flush=True)
    ctx.close()


def split(data, area):
    """Keep the 20 central counter poses or 120 off-centre hits and 60 sidesteps."""
    rows = {}
    for k, row in data['rows'].items():
        site, *_, idx = k.split('/')
        if area == b.COIL:
            if site == 'counter':
                rows[k] = row
        elif site != 'counter' and idx != '8':
            rows[k] = row
    assert len(rows) == (20 if area == b.COIL else 180)
    return dict(data, rows=rows)


def shots(area):
    if area == b.ROSE:
        return {'relay-in': 'relay/5/cyan/SS/0/13',
                'relay-out': 'relay/0/amber/SS/0/14',
                'relay-back': 'relay/6/amber/SS/0/21',
                'relay-step': 'relay/5/cyan/SS/5/94'}
    return {f'counter-{side}-{name}': f'counter/2/{team}/{stance}/{step}/8'
            for side, team in [('north', 'amber'), ('south', 'cyan')]
            for name, stance, step in [('left', 'SS', -16), ('right', 'SS', 16)] +
                                    [(s.lower(), s, 0) for s in ('SS', 'SC', 'CS', 'CC')]}


def photos(browser, data, url, area, output, work, pilot=False):
    output.mkdir(exist_ok=True, parents=True)
    page = browser.new_page(viewport=dict(width=640, height=360))
    if pilot:
        assert area == b.ROSE
        page.route('**/clockmakers-room.js*', recess)
    page.goto(url.rstrip('/') + '/health')
    page.evaluate(b.OPEN)
    revision = page.evaluate(LOAD.replace('view.art.skyline', 'view.art?.skyline'), area)
    assert revision == data['maps'][area]
    files = {}
    for label, key in shots(area).items():
        row = data['rows'][key]
        cfg = b.configure(key, row)
        common = dict(y=0, modelId='wayfinder', grounded=True, activeSlot=19,
                    activeSkinId='m4a4-base', walkAmount=0, walkPhase=0)
        camera = dict(common, **{k: v for k, v in cfg['camera'].items() if k not in ('y', 'id')},
                    id=row['shooter'], team='amber' if row['shooter'] == 'a1' else 'cyan')
        rival = dict(common, **cfg['targets'][0], yaw=row['heading'], team=cfg['targetTeam'], id=row['target'])
        pose = dict(camera=camera, actors=[rival], active=True, timeMs=4500)
        for renderer in ('webgl', 'canvas'):
            snap = page.evaluate(FRAME, dict(q=pose, gpu=renderer == 'webgl'))
            image = Image.open(io.BytesIO(base64.b64decode(snap['pixels']))).convert('RGB')
            path = output / f'{label}-{renderer}.webp'
            image.save(path, lossless=True, method=1)
            assert image.size == (640, 360) and image.tobytes() == Image.open(path).convert('RGB').tobytes()
            files[path.name] = dict(key=key, rgb=len(snap['support']), high=len(snap['salient']), sha256=b.sha(path))
    page.close()
    b.write(work / f'{area}-photos.json', files)


CAP = ('  box(m,cedar,x,1.686,z,w,.038,.101);\n'
       '  box(m,brass,x,1.707,z,w,.016,.11);')


def threshold(browser, data, url, work):
    """Isolate the height tradeoff with one plain 102 mm top bar on this client."""
    positions = {k: v for k, v in data['rows'].items() if k.startswith('counter/2/amber/SS/')}
    assert len(positions) == 7

    def shorten(route):
        response = route.fetch()
        src = response.text().replace('\r\n', '\n')
        assert src.count(CAP) == 1
        bar = f'  box(m,brass,x,{(metres + 1.66)/2},z,w,{metres - 1.66},.102);'
        route.fulfill(response=response, body=src.replace(CAP, bar))

    trial = {}
    for mm in [1690, 1691, 1692]:
        metres = mm*.001
        ctx = browser.new_context()
        ctx.route('**/shutterfin.js*', shorten)
        v = b.capture(ctx, dict(data, rows=positions), url, b.COIL, 'full')
        trial[str(mm)] = {k: x['visible'] for k, x in v.items()}
        ctx.close()
    b.write(work / 'height.json', trial)


def run(stage, package, url, work, output):
    area = b.ROSE if stage == 'pilot' else b.COIL
    if stage == 'pilot':
        data = b.read(work / 'before/room.json')
    else:
        data = b.native(package.resolve(), (work / stage).resolve())
    areas = [b.COIL, b.ROSE] if stage == 'before' else [area]
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        for area in areas:
            selected = split(data, area)
            measure(browser, selected, work / stage, url, area, stage == 'pilot')
            photos(browser, selected, url, area, output / 'photos' / stage, work / stage, stage == 'pilot')
            if stage == 'after':
                src = package / 'wwwroot/assets/worlds/tokyo/shutterfin.js'
                assert 'const gap=.31,' in src.read_text(encoding='utf8')
                b.write(work / stage / 'rail.json', dict(railSha256=b.sha(src), eastGapMm=310, topMm=1715))
                threshold(browser, selected, url, work / stage)


def load(work, data, area):
    rows = {k: {} for k in split(data, area)['rows']}
    for part in PARTS:
        v = b.read(work / f'{area}-{part}.json')
        assert v.keys() == rows.keys()
        for k in rows:
            rows[k][part] = v[k]
    return rows


def summarise(rows, values, shifted):
    keys = [k for k in values if bool(rows[k]['step']) == shifted]
    out = dict(total=len(keys), hits=sum(rows[k]['recipient'] == rows[k]['target'] for k in keys))
    for part in PARTS:
        vv = [values[k][part]['visible'] for k in keys]
        out[part] = dict(webgl=sum(bool(v[0]) for v in vv), canvas=sum(bool(v[1]) for v in vv),
                       both=sum(all(v) for v in vv))

    def blocked(k):
        m = values[k]['full']['shotMesh']
        return bool(m and m['d'] < rows[k]['entry'])
    out['drawnBeforeEntry'] = sum(blocked(k) for k in keys)
    out['torsoBeyondTrim'] = sum(blocked(k) and values[k]['body']['body'] is not None for k in keys)
    out['invisibleHits'] = [k for k in keys if rows[k]['recipient'] and not any(values[k]['full']['visible'])]
    return out


def seal(work, output):
    old = b.read(work / 'before/room.json')
    new = b.read(work / 'after/room.json')
    legacy = json.loads(gzip.decompress((REFERENCE / 'traces.json.gz').read_bytes()))
    rows = old['rows']
    for name in ['sweeps', 'rows', 'offsets', 'radius']:
        assert old[name] == new[name], name
    assert legacy['sweeps'] == old['sweeps']
    assert old['maps'][b.ROSE] == new['maps'][b.ROSE]
    assert old['maps'][b.COIL] != new['maps'][b.COIL]
    results = {k: {name: src[name] for name in ('server', 'maps')} for k, src in [('before', old), ('after', new)]}
    photosByStage = {stage: {} for stage in ('before', 'pilot', 'after')}
    allPoses = {}
    for area, other in [(b.COIL, 'after'), (b.ROSE, 'pilot')]:
        versions = {v: load(work / v, old, area) for v in ('before', other)}
        for stage, values in versions.items():
            photosByStage[stage].update(b.read(work / stage / f'{area}-photos.json'))
            for k, v in values.items():
                if stage == 'before':
                    assert legacy['visual'][k] == v, k
                allPoses.setdefault(k, dict(room=rows[k]))[stage] = v
        first, last = versions['before'], versions[other]
        # Changing cover must leave the target model and the two aim rays identical.
        for k in first:
            for part in PARTS:
                for prop in ('min', 'max', 'body', 'crosshair', 'eye'):
                    assert first[k][part][prop] == last[k][part][prop], (k, prop)
        if area == b.COIL:
            sweeps = [x for k, x in old['sweeps'].items() if k.startswith('counter/')]
            assert len(sweeps) == 84 and all(x == '.'*109 for x in sweeps)
            coil = results['coil'] = dict(denied=109*len(sweeps), shifted=sum(bool(rows[k]['step']) for k in first))
            for stage, values in versions.items():
                coil[stage] = {k: {p: v[p]['visible'] for p in PARTS} for k, v in values.items()}
            for k, entry in last.items():
                r = rows[k]
                assert r['stopped'] and r['index'] == 90 and not r['recipient']
                assert entry['full']['shotMesh']['d'] < r['entry']
                assert all(not any(entry[p]['visible']) for p in PARTS), k
            assert coil['shifted'] == 12
            coil.update(b.read(work / 'after/rail.json'))
            heights = coil['plainTopMm'] = b.read(work / 'after/height.json')
            assert all(max(v[0] for v in heights[mm].values()) > 0 for mm in ('1690', '1691'))
            assert not any(any(v) for v in heights['1692'].values())
        else:
            rose = results['rose'] = dict(browserOnly=dict(file='clockmakers-room.js', original=OLD, trial=NEW))
            for stage, values in versions.items():
                rose[stage] = dict(offsets=summarise(rows, values, False), moves=summarise(rows, values, True))
            for k, entry in last.items():
                if not k.startswith('relay/'):
                    assert first[k] == entry, k
                if not rows[k]['step'] and k.startswith('relay/'):
                    assert all(entry['body']['visible']) and not any(entry['gear']['visible']), k
                for part in PARTS:
                    assert all(a <= b1 for a, b1 in zip(first[k][part]['visible'], entry[part]['visible'])), k
            assert rose['before']['offsets']['body']['both'] == 0
            assert rose['pilot']['offsets']['body']['both'] == 36
            assert rose['pilot']['moves']['body']['both'] == 30
            assert rose['pilot']['offsets']['drawnBeforeEntry'] == 48
            assert len(rose['pilot']['moves']['invisibleHits']) == 2
    assert [len(x) for x in photosByStage.values()] == [32, 8, 24]
    for stage, images in photosByStage.items():
        folder = output / 'photos' / stage
        assert {p.name for p in folder.glob('*.webp')} == set(images)
        if stage == 'after':
            assert all(item['rgb'] == 0 for item in images.values())
        elif stage == 'pilot':
            assert all(item['high'] > 0 for item in images.values())
        for name, item in images.items():
            assert b.sha(folder / name) == item['sha256']
            assert stage in allPoses[item['key']]
    results['photos'] = photosByStage
    traces = output / 'traces.json.gz'
    traces.write_bytes(gzip.compress(json.dumps(dict(poses=allPoses, offsets=old['offsets'],
        sweeps=old['sweeps'], radius=old['radius']), separators=(',', ':')).encode(), mtime=0))
    results.update(exactRoomParity=True, shotsPerBuild=sum(map(len, old['sweeps'].values())),
                   pairedDetails=len(allPoses), traceSha256=b.sha(traces))
    b.write(output / 'receipt.json', results)
    print('Matched', results['shotsPerBuild'], 'shots.', len(allPoses), 'detailed render pairs. Verified 64 photographs.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['before', 'pilot', 'after', 'seal'])
    parser.add_argument('package', type=Path, nargs='?')
    parser.add_argument('url', nargs='?')
    parser.add_argument('--work', type=Path, default=WORK)
    parser.add_argument('--out', type=Path, default=WORK / 'verified')
    args = parser.parse_args()
    if args.stage == 'seal':
        seal(args.work, args.out)
    else:
        if args.package is None or not args.url:
            parser.error('Provide the matching published folder and local URL.')
        run(args.stage, args.package, args.url, args.work, args.out)
