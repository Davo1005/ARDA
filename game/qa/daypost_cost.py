"""Benchmark the two Parallax radio stops at their actual story framing."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import gzip
import json

from chalkline_cost import MEASURE, MODES, LOAD, OPEN, ORDERS, summarize, sync_playwright

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/daypost'
WORLD = 'observatory'
STOPS = ('letter', 'clear')
DRAW = MEASURE.replace('clinic-camera', 'radio-camera')


def write(path, value):
    path.write_bytes((json.dumps(value, indent=2, ensure_ascii=False)+'\n').encode())


def read(path):
    return json.loads(path.read_bytes())


def cameras():
    tour = read(ROOT/'tour.json')
    result = {}
    for stage in ('before', 'after'):
        run = tour['builds'][stage]['runs'][0]
        result[stage] = {}
        for name in STOPS:
            camera = next(row['camera'] for row in run['visits'] if row['step']==name)
            assert camera['zoom']==camera['crouch']==(stage=='before')
            result[stage][name] = {k:camera[k] for k in ('x','y','z','yaw')}
            result[stage][name]['yaw'] = round(camera['yaw'],12)
            result[stage][name]['mirrorSignal'] = dict(stage=name, elapsed=2000, still=True, turning=False)
    assert result['before']==result['after']
    return result['before']


def capture(browser, urls, mode, poses, reverse):
    w, h = MODES[mode]
    load = LOAD.replace('view.art.skyline','view.art?.skyline').replace(
        '640px;height:360px',f'{w}px;height:{h}px')
    pages, versions, samples = {}, {}, []
    for tag in ORDERS[-1 if reverse else 0]:
        page = pages[tag] = browser.new_page()
        page.goto(urls[tag].rstrip('/')+'/health')
        page.evaluate(OPEN)
        versions[tag] = page.evaluate(load, WORLD)
        expected = tag == 'after'
        assert page.evaluate("""async () => (await (await fetch('/frontline-tour.js')).text())
            .includes('stop(radio,"letter",')""") == expected
    assert len(set(versions.values()))==1
    for index, name in enumerate(STOPS):
        for tier in (0,1):
            def block(tag, first):
                return pages[tag].evaluate(DRAW, dict(width=w, height=h, canvas=mode=='canvas',
                    pose=poses[name], zoom=1 if tag=='after' else 2, tier=tier, first=first))
            for tag in pages:
                block(tag, -6)
            for i in range(6):
                order = ORDERS[(i+index+tier)%6]
                if reverse:
                    order = order[::-1]
                row = dict(view=name, tier=tier, order=order, reverse=reverse, first=i*6)
                for tag in order:
                    row[tag] = block(tag, i*6)
                samples.append(row)
    for page in pages.values():
        page.close()
    return versions['after'], samples


def report(blocks):
    assert set(blocks)==set(MODES)
    result = {}
    for mode, rows in blocks.items():
        assert len(rows)==48
        for name in STOPS:
            for tier in (0,1):
                for reverse in (False,True):
                    group = [r for r in rows if (r['view'], r['tier'], r['reverse'])==(name,tier,reverse)]
                    assert sorted(tuple(r['order']) for r in group)==sorted(ORDERS)
                    assert all(len(r[t]['out'])==6 for r in group for t in r['order'])
        result[mode] = dict(size=list(MODES[mode]), summary=summarize(rows),
            byStop={name:summarize([r for r in rows if r['view']==name]) for name in STOPS})
    return result


def measure(urls):
    blocks, poses, revisions = {}, cameras(), set()
    with sync_playwright() as pw:
        for mode in MODES:
            rows = blocks[mode] = []
            for reverse in (False,True):
                with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
                    revision, sample = capture(browser, urls, mode, poses, reverse)
                    revisions.add(revision)
                    version = browser.version
                    rows.extend(sample)
            print(mode,len(rows),flush=True)
    assert len(revisions)==1
    raw = gzip.compress(json.dumps(blocks,separators=(',',':')).encode(),mtime=0)
    (ROOT/'timing.json.gz').write_bytes(raw)
    write(ROOT/'timing.json',dict(browser=version, revision=revisions.pop(), poses=poses,
        zoom=dict(before=2, after=1, control=2), blocksSha256=sha256(raw).hexdigest(), modes=report(blocks)))


if __name__=='__main__':
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('action', choices=('capture','verify'))
    ap.add_argument('--before')
    ap.add_argument('--after')
    args = ap.parse_args()
    if args.action=='capture':
        measure(dict(before=args.before,after=args.after,control=args.before))
    raw = (ROOT/'timing.json.gz').read_bytes()
    data = read(ROOT/'timing.json')
    assert data['blocksSha256']==sha256(raw).hexdigest()
    assert data['poses']==cameras()
    assert data['modes']==report(json.loads(gzip.decompress(raw)))
    for name, mode in data['modes'].items():
        print(name, mode['summary']['game']['pairedBlockMedianDelta'])
