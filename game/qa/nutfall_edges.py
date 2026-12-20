"""Replay Rosevault occupied shots and compare west walnut against trial jambs."""
import argparse
import base64
import gzip
import io
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
import brassline_edges as b
import shutterfin_edges as s
from prismline_art import FRAME, LOAD

WORK = Path('.local-check/nutfall-art')
HISTORY = b.ARCHIVE / 'shutterfin/edges'
WEST = (s.OLD, s.NEW)
SOUTH = [
    ('entry.x+1.22*side,1.32,entry.z,.094,2.64,.32',
     'entry.x+.005+1.296*side,1.32,entry.z,.094,2.64,.252'),
    ('entry.x+1.45*side,1.57,entry.z-.088,.28,3.13,.30',
     'entry.x+1.45*side,1.57,entry.z-.03,.28,3.13,.25')]
GATE = [('u,head/2,0,.165,head,depth+.103', 'u,head/2,0,.165,head,shelf?.422:.452')]


def pilot(route):
    response = route.fetch()
    src = response.text()
    changes = GATE if 'karas-yard.js' in response.url else [WEST, *SOUTH]
    for old, new in changes:
        assert src.count(old) == 1
        src = src.replace(old, new)
    route.fulfill(response=response, body=src)


def override(ctx):
    for name in ('clockmakers-room.js', 'karas-yard.js'):
        ctx.route('**/' + name + '*', pilot)


def render(browser, data, url, work, trial):
    ctx = browser.new_context(viewport=dict(width=640, height=360))
    if trial:
        override(ctx)
    work.mkdir(exist_ok=True, parents=True)
    for part in s.PARTS:
        v = b.capture(ctx, data, url, b.ROSE, part)
        b.write(work / f'{b.ROSE}-{part}.json', v)
        print(part, len(v), flush=True)
    ctx.close()


TAGS = {**s.shots(b.ROSE),
        'relay-step': 'relay/6/amber/SS/-5/21',
        'relay-low': 'relay/5/cyan/CC/0/94',
        'clock': 'clock/0/amber/SS/0/14',
        'north-west': 'north/9/cyan/SS/0/21',
        'north-east': 'north/11/cyan/SS/0/14',
        'north-control': 'north/12/cyan/SS/0/105',
        'fired-south': 'fired/3/cyan/SS/0/14',
        'fired-north': 'fired/7/cyan/SS/0/21',
        'fired-control': 'fired/7/amber/SS/0/101'}


# The horizontal silhouette of a single native wall is the cone through
# its two extreme corners. Check that the whole posed rival is farther
# away before comparing its projected extent with the radius in plan.
LIMITS = """async ([cfg,r,block])=>{
  const {brasslineJoints}=await import('/world-renderer.js');
  const [x,,z]=r.source, [dx,,dz]=r.ray;
  function project([u,,v]){
    return [(u-x)*dx+(v-z)*dz, (u-x)*dz-(v-z)*dx];
  }
  const edges=[];
  for(const i of [-.5,.5]) for(const j of [-.5,.5])
    edges.push(project([block.x+i*block.w,0,block.z+j*block.d]));
  if(!edges.every(([f])=>f>0)) throw Error('Projected wall behind shooter');
  const slopes=edges.map(([f,l])=>l/f);
  const lo=Math.min(...slopes), hi=Math.max(...slopes);
  function margin([f,l]){
    return Math.min((l-lo*f)/Math.hypot(1,lo),(hi*f-l)/Math.hypot(1,hi));
  }
  const actor={id:'target',...cfg.targets[0],team:cfg.targetTeam,modelId:cfg.model,grounded:true,
    activeSlot:cfg.slot,y:0,walkAmount:0,walkPhase:0,yaw:cfg.heading};
  let nearest=Infinity,part,nearestDepth=Infinity;
  for(const joint of brasslineJoints(actor,4500,view.floorAt.heightAt)){
    for(const face of joint.faces)for(const i of face.indices){
      const p=project(joint.vertices[i]);
      nearestDepth=Math.min(nearestDepth,p[0]);
      const d=margin(p);
      if(d<nearest){nearest=d;part=joint.id}
    }
  }
  if(nearestDepth<=Math.max(...edges.map(p=>p[0])))throw Error('Depth overlap');
  const centre=margin(project(r.goal));
  return {block:block.id,part,centreMm:centre*1000,insideMm:nearest*1000};
}"""


def limits(browser, data, url, package, work):
    page = browser.new_page()
    page.route('**/world-renderer.js*', lambda route: b.hook(route, 'full'))
    page.goto(url.rstrip('/') + '/health')
    page.evaluate(b.OPEN)
    assert page.evaluate(b.SETUP.replace('montreal', b.ROSE), [])['revision'] == data['maps'][b.ROSE]
    blocks = b.read(package / 'wwwroot/assets/maps/yerevan.json')['blocks']
    margins = {}
    for key, row in data['rows'].items():
        if key.startswith('counter/') or not key.endswith('/8') or not row['stopped']:
            continue
        gate = not row['step'] and key.startswith(('north/12/cyan/', 'fired/7/amber/'))
        if not gate and key != 'relay/0/amber/SS/-5/8':
            continue
        cfg = b.configure(key, row)
        v = page.evaluate(LIMITS, [cfg, row, blocks[row['index']]])
        v['exposedRadiusMm'] = data['radius']*1000 - v['centreMm']
        margins[key] = v
    assert len(margins) == 9 and all(v['insideMm'] > 0 and v['exposedRadiusMm'] > 0 for v in margins.values())
    b.write(work / 'limits.json', margins)
    page.close()


def captures(browser, rows, url, stage, output, work):
    """Record occupied RGB bounds in the same render pass as the lossless frame."""
    output.mkdir(exist_ok=True, parents=True)
    page = browser.new_page(viewport=dict(width=640, height=360))
    if stage == 'pilot':
        page.route('**/clockmakers-room.js*', s.recess)
    page.goto(url.rstrip('/') + '/health')
    page.evaluate(b.OPEN)
    revision = page.evaluate(LOAD.replace('view.art.skyline', 'view.art?.skyline'), b.ROSE)
    assert revision == rows['maps'][b.ROSE]
    images = {}
    for label, key in TAGS.items():
        r = rows['rows'][key]
        cfg = b.configure(key, r)
        common = dict(y=0, modelId='wayfinder', grounded=True, activeSlot=19,
                      activeSkinId='m4a4-base', walkAmount=0, walkPhase=0)
        origin = dict(common, **{k: v for k, v in cfg['camera'].items() if k not in ('y', 'id')},
                      id=r['shooter'], team='amber' if r['shooter'] == 'a1' else 'cyan')
        rival = dict(common, **cfg['targets'][0], yaw=r['heading'], team=cfg['targetTeam'], id=r['target'])
        pose = dict(camera=origin, actors=[rival], active=True, timeMs=4500)
        for mode in ('webgl', 'canvas'):
            shot = page.evaluate(FRAME, dict(q=pose, gpu=mode == 'webgl'))
            image = Image.open(io.BytesIO(base64.b64decode(shot['pixels']))).convert('RGB')
            assert image.size == (640, 360)
            path = output / f'{label}-{mode}.webp'
            if not path.exists() or image.tobytes() != Image.open(path).convert('RGB').tobytes():
                image.save(path, lossless=True, method=1)
            assert image.tobytes() == Image.open(path).convert('RGB').tobytes()
            bbox = None
            if shot['support']:
                ys, xs = zip(*(divmod(i, 640) for i in shot['support']))
                bbox = [min(xs), min(ys), max(xs)-min(xs)+1, max(ys)-min(ys)+1]
            images[path.name] = dict(key=key, rgb=len(shot['support']), high=len(shot['salient']),
                                     bbox=bbox, sha256=b.sha(path))
    page.close()
    b.write(work / f'{b.ROSE}-photos.json', images)


def run(stage, package, url, work, output):
    folder = work / stage
    folder.mkdir(exist_ok=True, parents=True)
    if stage == 'pilot':
        data = b.read(work / 'before/room.json')
    else:
        data = b.native(package.resolve(), folder.resolve())
    chosen = s.split(data, b.ROSE)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        if stage == 'pilot':
            # Photograph the isolated west fit. Measure the additional
            # south and pottery recesses with all three overrides active.
            render(browser, chosen, url, work / 'fitted', True)
        else:
            render(browser, chosen, url, folder, False)
        captures(browser, chosen, url, stage, output / 'photos' / stage, folder)
        if stage == 'after':
            limits(browser, data, url, package, folder)


def summary(rows, data):
    result = dict(offsets=s.summarise(rows, data, False), moves=s.summarise(rows, data, True))
    for item in result.values():
        misses = item['invisibleHits']
        item['invisible'] = len(misses)
        if item['total'] == 120:
            del item['invisibleHits']
    return result


def seal(work, output):
    old = b.read(work / 'before/room.json')
    new = b.read(work / 'after/room.json')
    prev = json.loads(gzip.decompress((HISTORY / 'traces.json.gz').read_bytes()))
    assert old['maps'][b.ROSE] == b.read(HISTORY / 'receipt.json')['after']['maps'][b.ROSE]
    assert new['maps'][b.ROSE] != old['maps'][b.ROSE]
    assert new['maps'][b.COIL] == old['maps'][b.COIL]
    assert prev['sweeps'] == old['sweeps']
    for field in ('rows', 'sweeps', 'offsets', 'radius'):
        assert new[field] == old[field], field
    rows = s.split(old, b.ROSE)['rows']
    results = {stage: s.load(work / stage, old, b.ROSE) for stage in ('before', 'fitted', 'after')}
    results['pilot'] = {k: prev['poses'][k]['pilot'] for k in rows}
    assert all(prev['poses'][k]['before'] == results['before'][k] for k in rows)
    stages = ('before', 'pilot', 'fitted', 'after')
    stats = {v: summary(rows, results[v]) for v in stages}
    assert [stats[v]['offsets']['body']['both'] for v in stages] == [0, 36, 96, 96]
    assert [stats[v]['moves']['body']['both'] for v in stages] == [29, 30, 31, 31]
    assert [stats[v]['offsets']['drawnBeforeEntry'] for v in stages] == [80, 48, 0, 0]
    assert [stats[v]['moves']['hits'] for v in stages] == [32]*4
    assert [stats[v]['moves']['gear']['both'] for v in stages] == [18, 20, 21, 21]
    assert all(row['recipient'] == row['target'] for row in rows.values() if not row['step'])
    for k, r in rows.items():
        for p in s.PARTS:
            a, w, t, z = [results[v][k][p] for v in stages]
            for field in ('min', 'max', 'body', 'crosshair', 'eye'):
                assert a[field] == w[field] == t[field] == z[field], (k, p, field)
            assert t['visible'] == z['visible'], (k, p, t['visible'], z['visible'])
            assert all(i <= j <= n for i, j, n in zip(a['visible'], w['visible'], z['visible'])), k
        if not r['step']:
            remains = k.startswith(('north/12/cyan/', 'fired/7/amber/'))
            assert all(bool(n) != remains for n in results['after'][k]['body']['visible']), k
            assert not any(results['after'][k]['gear']['visible'])
    photos = {}
    for stage in ('before', 'pilot', 'after'):
        images = photos[stage] = b.read(work / stage / f'{b.ROSE}-photos.json')
        folder = output / 'photos' / stage
        assert set(images) == {p.name for p in folder.glob('*.webp')}
        assert len(images) == 2*len(TAGS)
        for name, item in images.items():
            assert b.sha(folder / name) == item['sha256']
            label = name.rsplit('-', 1)[0]
            assert item['key'] == TAGS[label]
            expected = '-control' not in name and (stage == 'after' or stage == 'pilot' and label.startswith('relay'))
            assert (item['rgb'] > 0) == bool(item['bbox']) == expected, (name, stage, item['rgb'])
            if expected:
                x, y, w, h = item['bbox']
                assert 0 <= x < x+w <= 640 and 0 <= y < y+h <= 360 and item['rgb'] <= w*h
    margins = b.read(work / 'after/limits.json')
    assert len(margins) == 9
    assert all(m['part'] == 'torso' and m['insideMm'] > 0 and m['exposedRadiusMm'] > 0 for m in margins.values())
    archive = output / 'traces.json.gz'
    shots = {k: v for k, v in old['sweeps'].items() if not k.startswith('counter/')}
    pairs = {k: dict(room=r, **{stage: results[stage][k] for stage in stages}) for k, r in rows.items()}
    trace = dict(poses=pairs, margins=margins, offsets=old['offsets'], radius=old['radius'], sweeps=shots)
    archive.write_bytes(gzip.compress(json.dumps(trace, separators=(',', ':')).encode(), mtime=0))
    report = dict(before=dict(server=old['server'], maps=old['maps']),
                  after=dict(server=new['server'], maps=new['maps']),
                  exactRoomParity=True, roseShots=sum(map(len, shots.values())),
                  shotsPerBuild=sum(map(len, old['sweeps'].values())),
                  contacts=len(old['rows']), pairedDetails=len(rows), summary=stats, margins=margins,
                  overrides=dict(west=WEST, south=SOUTH, pottery=GATE),
                  fittedMatchesRelease=True, traceSha256=b.sha(archive), photos=photos)
    assert report['roseShots'] == 14388
    b.write(output / 'receipt.json', report)
    print('Verified', report['roseShots'], 'Rosevault shots,', len(rows), 'poses and', 6*len(TAGS), 'photos.')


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
            parser.error('Supply the published folder and local URL.')
        run(args.stage, args.package, args.url, args.work, args.out)
