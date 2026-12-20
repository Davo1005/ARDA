"""Drydock. Compare ordinary pixels with exactly the same frame without airborne rain."""
import argparse
import gzip
from hashlib import sha256
import json
from math import atan2, pi
from pathlib import Path

from playwright.sync_api import sync_playwright
from breakwater_views import OPEN, LOAD, WORLD, VERIFY, player, read_book

ROOT = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'
OUT = ROOT / 'drydock/rain'
PHOTO = ROOT / 'breakwater/views/comparison.json'
TRACE = ROOT / 'breakwater/traces/after.json.gz'
SCRIPT = Path(__file__).with_suffix('.js')
SIZES = ((360, 204), (800, 450))
EAST = dict(x=18, z=17, y=3.2, w=1.75, h=2.35, alongZ=True)
# The near plane of each open wall, measured independently of the renderer.
# Positive offset means travel into the room, in metres.
DOORS = {
    'sail': (EAST, 1),
    'ice-quay': (dict(x=-20, z=13.75, y=0, w=2.5, h=2.8, alongZ=True), 1),
    'ice-yard': (dict(x=-14, z=17, y=0, w=2.4, h=2.8, alongZ=True), -1),
    'hall-south': (dict(x=0, z=-8.25, y=0, w=4, h=3.5, alongZ=False), 1),
    'hall-east': (dict(x=7.25, z=3, y=0, w=4, h=3.5, alongZ=True), -1),
    'repair-quay': (dict(x=-19, z=-18, y=1.6, w=2.6, h=3.15, alongZ=False), 1),
    'repair-market': (dict(x=-20.225, z=-10, y=1.6, w=2.45, h=3.15, alongZ=False), -1),
}
WINDOW = dict(x=18, z=18.785, y=6.28, w=1.55, h=1.76, alongZ=True)


def poses():
    photos = json.loads(PHOTO.read_bytes())
    trace, meta = read_book(TRACE)
    assert photos['editions']['after']['ledgerSha256'] == meta['ledgerSha256']
    cases = []

    def add(key, camera, time=16618, **kwargs):
        cases.append(dict(key=key, camera=camera, timeMs=time, reduced=False, **kwargs))

    for key in ('a2-rail', 'a2-wall', 'c4-rail', 'c4-wall'):
        row = photos['rows'][key]
        actor = row['after']['actor']
        frame = trace['traces'][row['seat']]['frames'][row['tick']]
        assert all(actor[k] == frame[k] for k in ('x', 'y', 'z', 'yaw'))
        time = 4500 + frame['ms'] + frame['dt']
        add(key, row['camera'], time, actor=actor, door=EAST)
        add(key+'-match', row['camera'], time, actor=actor, door=EAST, active=True)
    assert cases[0]['timeMs'] == 16618
    outside = player('a1', (14, 3.2, 17, -pi/2))
    for title, camera in [('open', outside), ('rail', cases[0]['camera'])]:
        for label, options in [('high', {}), ('balanced', dict(detail=.5)), ('low', dict(detail=0)),
                               ('scope', dict(active=True, scope=True)), ('zoom', dict(zoom=True)),
                               ('smooth', dict(smooth=True)), ('reduce', {})]:
            add(title+'-'+label, camera, door=EAST, **options)
            cases[-1]['reduced'] = label == 'reduce'
    for name, (door, sign) in DOORS.items():
        across = door['alongZ']
        angle = sign*pi/2 if across else (0 if sign>0 else pi)
        offsets = [-1.65, -1.2, -.90, -.60, -.45, -.30, -.15, 0, .30, .60, .90]
        if name == 'repair-market':
            offsets = offsets[2:]  # The approach is a short landing.
        for reverse in (False,True):
            for i, distance in enumerate(reversed(offsets) if reverse else offsets):
                x = door['x'] + (distance*sign if across else 0)
                z = door['z'] + (0 if across else distance*sign)
                y = door['y']
                if name == 'repair-quay':
                    y += min(0,distance)*1.6/6
                yaw = angle + (pi if reverse else 0)
                cam = player('a1' if reverse else 'c1', (x,y,z,yaw), reverse)
                key = f"{name}/{'out' if reverse else 'in'}/{round(100*distance)}"
                add(key, cam, 12000+i*50, door=door)
    for name, pos in [('window', (11.5,3.2,16.95,atan2(6.5,1.835))),
                      ('upper', (20.2,5.65,18.95,-pi/2)),
                      ('lower', (20.7,3.2,16.8,-pi/2)),
                      ('repair', (-17.9,1.6,-14,pi)),
                      ('ice', (-17.15,0,14.9,pi/2)),
                      ('produce', (0,0,-3,pi)), ('auction', (3,0,3,pi/2))]:
        for low in (False,True):
            key = name + ('-crouch' if low else '-stand')
            aperture = {'window':WINDOW, 'upper':WINDOW, 'lower':EAST,
                        'repair':DOORS['repair-quay'][0], 'ice':DOORS['ice-yard'][0],
                        'produce':DOORS['hall-south'][0], 'auction':DOORS['hall-east'][0]}[name]
            add(key, player('a1' if low else 'c1', pos, low), door=aperture)
    # Retain post-step feet at the real arrival times. Run the same samples
    # backwards with reversed yaw as a controlled exit, not a second bot run.
    for seat, delta in [('a2',0), ('c4',296)]:
        for group, first,last in [('bridge',265,281), ('stairs',333,350)]:
            for reverse in (False,True):
                frames = trace['traces'][seat]['frames'][first+delta:last+delta+1]
                if reverse:
                    frames = frames[::-1]
                for i, f in enumerate(frames):
                    x,y,z,yaw = (f[k] for k in ('x','y','z','yaw'))
                    cam = player(seat, (x,y,z,yaw + (pi if reverse else 0)))
                    cam.update(isMoving=f['isMoving'], team=trace['traces'][seat]['team'])
                    t = f['ms'] + f['dt']
                    if reverse:
                        t = 2*(frames[0]['ms'] + frames[0]['dt']) - t
                    key = f"{group}/{seat}/{'out' if reverse else 'in'}/{f['tick']}"
                    add(key, cam, 4500+t, door=WINDOW if group=='stairs' else EAST,
                        active=True, **{'continue':i!=0})
    return cases


def people_in_front():
    # A camera sheltered in the kitchen faces the yard. Put the same opponent
    # either in the near kitchen or beyond the doorway on the bridge.
    cases = []
    for location,x in [('kitchen',18.88),('bridge',16.82)]:
        for side in ('c1','a1'):
            low = side == 'a1'
            cam = player(side, (20.56,3.2,16.8,-pi/2), low)
            peer = player('c1' if low else 'a1', (x,3.2,16.94,pi/2))
            for i in range(3):
                cases.append(dict(key=f'{location}/{side}/{i}', camera=cam, actor=peer,
                                  door=EAST, timeMs=16618+i*179, reduced=False, active=True))
    return cases


def capture(url,people=False,edge=False):
    batch = people_in_front() if people else poses()
    if edge:
        batch = [dict(q,audit=True) for q in batch if q['key']=='produce-stand']
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        p = browser.new_page(viewport=dict(width=800, height=450))
        p.goto(url.rstrip('/') + '/health')
        p.evaluate(OPEN)
        rev = p.evaluate(LOAD.replace('view.art.skyline', 'view.art?.skyline'), WORLD)
        assert p.evaluate('view.scene.atmosphere.weather') == 'rain'
        out = dict(chrome=browser.version, mapRevision=rev, measurements={})
        check = p.evaluate(VERIFY.replace('Math.abs(x-b.x)', 'b.h>y&&Math.abs(x-b.x)'),
                           [[r['camera'][k] for k in ('x','y','z')] for r in batch])
        assert all(check), [row['key'] for row, ok in zip(batch,check) if not ok]
        for w,h in SIZES:
            for software in (False, True):
                name = f"{w}-{'canvas' if software else 'webgl'}"
                raw = []
                for reduced in (False, True):
                    p.emulate_media(reduced_motion='reduce' if reduced else 'no-preference')
                    group = [q for q in batch if q['reduced']==reduced]
                    raw += p.evaluate(SCRIPT.read_text('utf8'), dict(width=w, height=h, software=software, batch=group))
                records = out['measurements'][name] = {r.pop('key'):r for r in raw}
                print(name, rev[:12], records[batch[0]['key']]['rain'], flush=True)
    return out


def save(data, file):
    file.parent.mkdir(exist_ok=True, parents=True)
    encoded = json.dumps(data, separators=(',', ':')).encode()
    file.write_bytes(gzip.compress(encoded, mtime=0))


def summary(folder):
    editions = {}
    measurements = []
    for key in ['before','after']:
        raw = gzip.decompress((folder / (key + '.json.gz')).read_bytes())
        data = json.loads(raw)
        measurements.append(data.pop('measurements'))
        editions[key] = dict(**data, uncompressedSha256=sha256(raw).hexdigest())
    assert editions['before']['chrome'] == editions['after']['chrome']
    assert editions['before']['mapRevision'] != editions['after']['mapRevision']
    cases = {r['key']:r for r in poses()}
    result = dict(world=WORLD, readings=editions, groups={}, perMode=len(cases),
                  inputs={str(p.relative_to(ROOT).as_posix()):sha256(p.read_bytes()).hexdigest()
                          for p in [PHOTO, TRACE]})
    raw = gzip.decompress((folder/'sill.json.gz').read_bytes())
    audit = json.loads(raw)
    assert audit['mapRevision']==editions['after']['mapRevision']
    editions['after']['sillSha256'] = sha256(raw).hexdigest()
    assert all(set(book)=={f'{w}-{engine}' for w,_ in SIZES for engine in ('webgl','canvas')}
               for book in measurements)
    for mode in measurements[0]:
        left,right = (measure[mode] for measure in measurements)
        assert left.keys() == cases.keys() == right.keys()
        rows = {}
        for key, q in cases.items():
            a,b = left[key],right[key]
            assert all(a[field]==b[field] for field in ('sheltered','eye')), (mode,key)
            assert a.get('actor') == b.get('actor'), (mode,key,'target')
            for row in [a,b]:
                assert (row['dry']==row['wet']) == (row['rain']['pixels']==0), (mode,key)
                assert row['rain']['centre'] == 0, (mode,key,row['rain'])
                if q.get('actor'):
                    assert row['actor']['strong'] > 20, (key,row['actor'])
                if q['reduced'] or q.get('detail')==0 or q.get('scope') or q.get('zoom'):
                    assert row['rain']['pixels']==row['streaks']==0, (mode,key)
            rows[key] = [a['rain']['pixels'],b['rain']['pixels']]
        assert all(rows['open-high'][j] > rows['open-balanced'][j] > 0 for j in [0,1])
        assert all(rows[k][0]>0 and rows[k][1]==0 for k in ['a2-rail','a2-rail-match','rail-balanced'])
        assert all(left[k]['wet']==right[k]['wet'] for k in cases if k.startswith('open-'))
        interior = []
        for k,(old,new) in rows.items():
            if k.startswith('stairs/'):
                assert old == 0 and new == right[k]['rain']['through'], (k,old,new)
            if k.endswith(('-stand','-crouch')) and not k.startswith('window-'):
                interior.append(k)
                assert old == 0 and new > 0, k
                if k!='produce-stand':
                    assert new == right[k]['rain']['through'], (k,new,right[k]['rain'])
        edge = audit['measurements'][mode]['produce-stand']
        ref = right['produce-stand']
        misses = ref['rain']['pixels']-ref['rain']['through']
        assert misses==len(edge['edge'])
        if misses:
            assert mode.startswith('800-') and misses==1
            for point in edge['edge']:
                # y=0 is the sill itself. A strict inequality deliberately
                # excludes its centre even where the pixel covers the opening.
                assert abs(point['height'])<1e-10 and abs(point['offset'])<2,point
                assert point['y']==367,point
        strict = dict(checked=len(interior), total=sum(rows[k][1] for k in interior),
                      strictlyInside=sum(right[k]['rain']['through'] for k in interior),
                      excluded=misses, boundarySample=edge['edge'])
        assert all(left[k]['dry']==right[k]['dry'] for k in cases), mode
        for name in DOORS:
            a,b = rows[name+'/in/-60']
            assert b == 0, (name, 'inwards', a, b)
            a,b = rows[name+'/out/90']
            assert b>0 and b==right[name+'/out/90']['rain']['through'], (name,'outwards',a,b)
        def totals(prefix, suffix=None):
            subset = [k for k in cases if k.startswith(prefix) and (not suffix or k.endswith(suffix))]
            return dict(n=len(subset),
                        wet=[sum(rows[k][i]>0 for k in subset) for i in [0,1]],
                        pixels=[sum(rows[k][i] for k in subset) for i in [0,1]],
                        through=[sum(stage[k]['rain']['through'] for k in subset) for stage in [left,right]])
        doors = {k:{side:totals(k+'/'+side+'/') for side in ['in','out']} for k in DOORS}
        result['groups'][mode] = dict(doors=doors, bridge=totals('bridge/'), stairs=totals('stairs/'),
            interiors=strict,
            actors={k:dict(pixels=rows[k], visible=left[k]['actor']['strong']) for k,v in cases.items() if v.get('actor')},
            settings={k:v for k,v in rows.items() if k.startswith(('open-','rail-'))},
            rooms={k:v for k,v in rows.items() if k.endswith(('-stand','-crouch'))},
            unchangedDry=sum(left[k]['dry']==right[k]['dry'] for k in cases),
            changes=sum(left[k]['wet']!=right[k]['wet'] for k in cases))
    people = []
    for stage in ('before','after','pilot'):
        # The intermediate build was retired. Keep its observations for
        # reference when repeating the two public release measurements.
        source = folder / (stage+'-people.json.gz')
        if stage=='pilot' and not source.exists():
            source = OUT / source.name
        raw = gzip.decompress(source.read_bytes())
        book = json.loads(raw)
        if stage=='pilot':
            editions[stage] = {k:book[k] for k in ['mapRevision','chrome']}
        assert all(book[k]==editions[stage][k] for k in ['mapRevision','chrome'])
        editions[stage]['peopleSha256'] = sha256(raw).hexdigest()
        people.append(book['measurements'])
    for mode, report in result['groups'].items():
        left, right, pilot = (book[mode] for book in people)
        assert left.keys()==right.keys()==pilot.keys()=={r['key'] for r in people_in_front()}
        stats = report['foreground'] = {}
        for location in ('kitchen','bridge'):
            keys = [k for k in right if k.startswith(location+'/')]
            for k in keys:
                a,b = left[k],right[k]
                assert a['dry']==b['dry']==pilot[k]['dry'] and a['actor']==b['actor'] and a['actor']['strong']>20
                assert a['rain']['pixels']==0 and b['rain']['pixels']==b['rain']['through']
                assert b['rain']['centre']==0
                assert a['sheltered']==b['sheltered'] and a['eye']==b['eye']
                if location == 'kitchen':
                    assert b['rain']['overlap']==0
                else:
                    assert b['wet']==pilot[k]['wet']
            stats[location] = dict(n=len(keys), pixels=sum(right[k]['rain']['pixels'] for k in keys),
                                   pilotOverlap=sum(pilot[k]['rain']['overlap'] for k in keys),
                                   overlap=sum(right[k]['rain']['overlap'] for k in keys),
                                   minStrong=min(right[k]['actor']['strong'] for k in keys))
            assert stats[location]['pixels'] > 0
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['before', 'after', 'pilot', 'sill', 'compare', 'verify'])
    parser.add_argument('--out', type=Path, default=OUT)
    parser.add_argument('--url')
    args = parser.parse_args()
    if args.action in ['before','after','pilot','sill']:
        if not args.url:
            parser.error('supply the published origin using --url')
        if args.action != 'sill':
            save(capture(args.url,True), args.out / (args.action + '-people.json.gz'))
        if args.action in ['after','sill']:
            save(capture(args.url,edge=True), args.out / 'sill.json.gz')
        if args.action in ('before','after'):
            save(capture(args.url), args.out / (args.action + '.json.gz'))
    else:
        report = summary(args.out)
        dest = args.out / 'comparison.json'
        if args.action == 'verify':
            assert json.loads(dest.read_bytes()) == report
        else:
            dest.write_bytes((json.dumps(report, indent=2)+'\n').encode())
        count = (report['perMode']+len(people_in_front()))*len(report['groups'])
        print('Verified', count, 'paired exposures')
