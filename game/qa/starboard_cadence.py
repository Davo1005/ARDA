"""Small Canvas playback at Spindle Quay. Reuse the production Sailframe draw loop."""
from argparse import ArgumentParser
from gzip import compress, decompress
import json
from math import ceil
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/starboard'
ORDER = ('before', 'after', 'control', 'control', 'after', 'before')
POSITIONS = ('entry', 'stairs')
COLUMNS = ('submit', 'interval', 'wall', 'wait', 'world', 'transfer', 'readback')


def capture(before, after):
    from playwright.sync_api import sync_playwright
    from drydock_cost import LOAD, OPEN, WORLD, CAMERAS
    from sailframe_times import PLAY, COLUMNS as ORIGINAL
    assert ORIGINAL == COLUMNS
    runs = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        for i, edition in enumerate(ORDER):
            # Create an independent page for the unchanged control, with no other tabs open.
            url = after if edition == 'after' else before
            page = browser.new_page(viewport=dict(width=360, height=204))
            assert len(browser.contexts) == len(page.context.pages) == 1
            errors = []
            page.on('pageerror', lambda err:errors.append(str(err)))
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            revision = page.evaluate(LOAD.replace('view.art.skyline', 'view.art?.skyline'), WORLD)
            page.evaluate("view.depot=null; view.canvas.style.cssText='width:360px;height:204px;display:block'")
            for pos in (POSITIONS if i < 3 else POSITIONS[::-1]):
                args = dict(pose=CAMERAS[pos], kind='canvas', count=108, warmup=10, width=360, height=204)
                result = page.evaluate(PLAY, args)
                runs.append(dict(edition=edition, pose=pos, revision=revision, **result))
                print(edition, pos, 'longest callback gap', max(r[2] for r in result['rows']), flush=True)
            assert not errors, errors
            page.close()
        return dict(chrome=browser.version, columns=COLUMNS, warmup=10, size=[360,204],
                    poses={name:CAMERAS[name] for name in POSITIONS}, runs=runs)


def summarize(raw):
    assert tuple(raw['columns']) == COLUMNS
    editions = ('before','control','after')
    expected = json.loads((HERE/'atlas.json').read_bytes())['sectors']['cape-town']
    groups = {e:{p:[] for p in POSITIONS} for e in editions}
    spikes = []
    for n, run in enumerate(raw['runs']):
        edition, pos = run['edition'], run['pose']
        assert edition == ORDER[n//2] and len(run['rows']) == 108
        assert run['revision'] == expected['after' if edition == 'after' else 'before']
        for frame,row in enumerate(run['rows']):
            draw, interval, wall, wait, *diagnostics = row
            assert not any(diagnostics) and min(draw, interval, wall, wait) >= 0
            assert wall - draw - wait >= -.002
            if max(wall, interval, draw, wait) >= 200:
                spikes.append(dict(run=n, frame=frame, edition=edition, pose=pos, timings=row))
            groups[edition][pos].append(row)
    def stats(rows):
        assert len(rows) == 216
        table = {}
        for i,k in enumerate(COLUMNS[:4]):
            values = sorted(r[i] for r in rows)
            table[k] = dict(median=round(median(values),3), p95=values[ceil(.95*len(values))-1], max=values[-1])
        return table
    return dict(chrome=raw['chrome'], order=list(ORDER), frames=1296, spikes=spikes,
                summary={k:{p:stats(rows) for p,rows in poses.items()} for k,poses in groups.items()})


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('capture','verify'))
    parser.add_argument('--before',default='http://127.0.0.1:5081')
    parser.add_argument('--after',default='http://127.0.0.1:7240')
    args=parser.parse_args()
    path=HERE/'cadence.json.gz'
    report=HERE/'cadence.json'
    if args.action=='capture':
        data=capture(args.before,args.after)
        path.write_bytes(compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
        report.write_bytes((json.dumps(summarize(data),indent=2)+'\n').encode())
    result=summarize(json.loads(decompress(path.read_bytes())))
    assert result == json.loads(report.read_bytes())
    print('Verified', result['frames'], 'frames and', len(result['spikes']), 'long gaps')
