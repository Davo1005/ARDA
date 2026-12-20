"""Salt Archive private replay. Compare a short movement input under scripted traffic."""

from argparse import ArgumentParser
from collections import Counter
from itertools import product
from math import dist, isclose
from pathlib import Path
import gzip
import hashlib
import json

import fairlead_salt as old
import undertow_routes as bench

QA = Path(__file__).resolve().parent
HERE = bench.ARCHIVE/'chalkline/salt'
BURSTS = [(), (1,100,1,100), (100,1,100,1), (3,71,36,99,5,43,2,54), (54,2,43,5,99,36,71,3)]
PAIR = (1,3,5,16,17,33,36,50,54,60,70,71,90,94,99,100)
SHELF = (30.5,-2.85)


def capture(pub, work):
    pub, work = pub.resolve(), work.resolve()
    folder = work/'control'
    old.capture(pub, folder)
    replay = folder/'Replay.cs'
    source = bench.replace(replay.read_text(encoding='utf8'), 'SaltClock.Run(', 'Traffic.Run(')
    replay.write_bytes(source.encode())
    exe = bench.original.tw.build(folder, pub, [folder/'TrialRoute.cs', replay,
                                  QA/'undertow_forecast.cs', QA/'chalkline_salt.cs'])
    bench.original.run('dotnet', exe, pub, work/'traffic.json', 'wide')
    (work/'server.sha256').write_text(hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest())


def controls(folder=None):
    wide = bench.load(bench.OUTPUT/'wide.json.gz')
    clock = bench.load(old.HERE/'clock.json.gz')
    if folder is not None:
        assert wide == bench.load(folder/'wide.json')
        assert clock == bench.load(folder/'clock.json')
    assert len(wide) == 5608 and old.analyze(clock)[0] == bench.load(old.HERE/'comparison.json')
    def reference(items):
        body = json.dumps(items, sort_keys=True, separators=(',',':')).encode()
        return dict(visits=len(items), sha256=hashlib.sha256(body).hexdigest())
    return dict(entry=reference(wide), restored=reference(clock))


def schedules():
    for west,a,b in product((False,True),PAIR,PAIR):
        yield 'pairs','amber',0,SHELF,False,2250,550,(a,b),west,-1,-1,None
    aisles = [SHELF, (30.5,2.85), (23,-5), (23,5), (18,-5), (18,5), (-6,-5), (-6,5)]
    for team,slot,point,inbound,clock,burst in product(('amber','cyan'), (0,1,3,5), aisles,
            (False,True), ((1300,50),(1900,600),(2250,550)), BURSTS):
        if slot == 0 and point == (18, -5 if team=='cyan' else 5):
            continue
        yield 'aisles',team,slot,point,inbound,*clock,burst,False,-1,-1,None
    for (slot,point),delay,burst in product([(1,(16,5)),(1,(22,-6)),(2,(27,5)),(3,(19,5)),(5,(20,-6))],
                                             range(0,2801,100),BURSTS):
        yield 'traffic','amber',0,SHELF,False,2250,550,burst,False,slot,delay,point


def xy(point):
    return None if point is None else (point['x'],point['z'])


def summarize(distances, diameter):
    """Store the closest sample and every sub-diameter update in a shared window."""
    return dict(minimum=min(distances), step=169+distances.index(min(distances)),
                below=[i for i,d in enumerate(distances,169) if d < diameter])


def compact(raw):
    for r in raw['rows']:
        samples = r.pop('samples')
        if samples is None:
            continue
        stop = min(len(track) for track in samples)
        for key,track in zip(('original','side'), samples, strict=True):
            v = r[key]
            t = v['traffic']
            assert len(track) == v['steps']-168
            assert (min(track),track.index(min(track))+169) == (t['nearest'],t['closest'])
            assert sum(d < raw['diameter'] for d in track) == t['close']
            t['matched'] = summarize(track[:stop],raw['diameter'])


def check_frame_track(row, frames):
    for key in ('original', 'side'):
        v, tape = row[key], frames[key]
        assert len(tape) == 589 and tape[0] == [0,0,18,5,29,15]+[False]*6
        assert [f[0] for f in tape if f[6]] == v['plans']
        assert [f[0] for f in tape if f[7]] == v['traffic']['allyPlans'] == [109]
        assert [f[0] for f in tape if f[8]] == list(range(v['steps'],589))
        assert not any(f[9] for f in tape)
        assert [f[0] for f in tape if f[10]] == v['hits']
        assert [f[0] for f in tape if f[11]] == v['traffic']['allyHits']
        assert tuple(tape[v['steps']][2:4]) == xy(v['end'])
        for i,f in enumerate(tape):
            assert len(f) == 12 and f[:2] == [i,i*50/3]
            assert all(isinstance(flag,bool) for flag in f[6:])
            if i:
                assert max(dist(tape[i-1][j:j+2],f[j:j+2]) for j in (2,4)) < .101
        distances = [dist(f[2:4],f[4:6]) for f in tape[169:547]]
        metrics = summarize(distances,.9)
        expected = v['traffic']['matched']
        assert isclose(metrics.pop('minimum'),expected['minimum'],abs_tol=1e-12)
        assert all(expected[k] == val for k,val in metrics.items())
    assert frames['original'][:169] == frames['side'][:169]
    assert [f[4:6] for f in frames['original']] == [f[4:6] for f in frames['side']]


def bends(cells):
    return sum(b-a != c-b for a,b,c in zip(cells,cells[1:],cells[2:]))


def analyze(raw, frames):
    assert raw['diameter'] == .9 and raw['controls'] == controls()
    report = {k:raw[k] for k in ('server','mapRevision','controls','diameter')}
    records = raw['rows']
    assert len(records) == 3097
    stats = {key:Counter() for key in ('pairs','aisles','traffic')}
    matched = Counter()
    losses = []
    witness = None
    for r,expected in zip(records,schedules(),strict=True):
        o,a,b = r['order'],r['original'],r['side']
        kind = o['group']
        burst = tuple(o['burstMs'])
        assert (kind,o['team'],o['slot'],xy(o['goal']),o['inbound'],o['flipMs'],o['gapMs'],
                burst,o['faceWest'],o['allySlot'],o['startMs'],xy(o['allyGoal'])) == expected
        start = (o['flipMs']+o['gapMs'])*3//50+1
        assert a['response'] == 0
        assert all(a[k]==b[k] for k in ('from','goal','prelude','initialHits','restore','first','forecast','reversePlans'))
        for v in (a,b):
            assert v['arrived'] and dist(xy(v['end']),xy(v['goal'])) < .5
            assert (v['prelude'] > 0) == o['inbound']
            assert v['steps'] >= start+len(burst)-1
            assert v['thirds'] == 50*(v['steps']-len(burst))+sum(burst)*3
            assert v['reversePlans'] > 0 and start <= v['restore'] == v['forecast']['step']
            assert v['restore'] in v['plans']
            assert (v['traffic'] is not None) == (kind == 'traffic')
        active = bool(b['response'])
        assert active == b['forecast']['danger']
        if active:
            assert b['response'] == b['restore']
            assert b['hits'] == a['hits'][:-1] and b['plans'] == a['plans'][:-1]
            assert a['hits'][-1] >= a['restore'] and a['plans'][-1] > a['hits'][-1]
        else:
            assert a == b
        delay = b['thirds']-a['thirds']
        stats[kind].update(visits=1, applied=int(active), earlier=int(delay<0),
            later=int(delay>0), tied=int(delay==0), delayedRetry=int(a['restore']>start),
            controlUpdates=a['steps'], originalContacts=len(a['hits']), sideContacts=len(b['hits']),
            originalPlans=len(a['plans']),sidePlans=len(b['plans']))
        if kind != 'traffic':
            assert delay <= 0
            if active:
                assert not o['inbound'] and o['team'] == 'amber' and o['slot']==0
                assert o['goal']['x']==30.5 and (o['flipMs'],o['gapMs'])==(2250,550)
            continue
        ta,tb = a['traffic'],b['traffic']
        assert a['restore'] == 169 and ta['routes'][0] == tb['routes'][0] and ta['atTurn'] == tb['atTurn']
        stop = min(a['steps'],b['steps'])
        for v in (a,b):
            t = v['traffic']
            assert t['moving'] > 0 and t['allyPlans'][0] == 1+o['startMs']*3//50
            assert [q['step'] for q in t['routes']] == [i for i in v['plans'] if i >= 169]
            for q in t['routes']:
                assert q['shared'] == [cell for cell in q['cells'] if cell in q['allyCells']]
            q = t['routes'][0]
            assert t['remaining'] == len(set(q['allyCells'])) and t['shared'] == len(q['shared'])
            m = t['matched']
            assert t['nearest'] <= m['minimum'] and 169 <= m['step'] <= stop
            assert m['below'] == sorted(set(m['below'])) and all(169<=i<=stop for i in m['below'])
            assert (m['minimum'] < .9) == (m['step'] in m['below']) == bool(m['below'])
        ca,cb = (bool(t['matched']['below']) for t in (ta,tb))
        shared = ta['shared'] > 0
        moving = ta['atTurn']['speed'] > 1e-8
        assert moving == bool(ta['remaining'])
        matched.update(movingAtTurn=int(moving), reserved=int(ta['remaining']>0), shared=int(shared),
            originalNear=int(ca), sideNear=int(cb), retained=int(ca and cb), avoided=int(ca and not cb),
            introduced=int(cb and not ca), introducedWithSharedCell=int(cb and not ca and shared),
            introducedWithoutReservation=int(cb and not ca and not ta['remaining']))
        if cb and not ca and not shared:
            assert o['startMs']==2800 and o['allySlot']==1 and not ta['remaining']
        if delay > 0:
            assert shared and moving and ta['shared'] == 1
            first,retry = ta['routes']
            assert [first] == tb['routes']
            assert len(first['cells'])==43 and len(retry['cells'])==44
            corners = [bends(x['cells']) for x in (first,retry)]
            assert corners[0] > corners[1]
            losses.append(dict(ally=o['allySlot']+1, departureMs=o['startMs'], burstMs=burst,
                bends=corners, retryShared=retry['shared'],
                delayThirds=delay, sharedCell=ta['routes'][0]['shared'][0], retry=a['plans'][-1]))
        if o['allySlot']==5 and o['startMs']==1800 and not burst:
            check_frame_track(r,frames)
            assert (a['steps'],b['steps']) == (546,588)
            witness = dict(originalSteps=a['steps'], sideSteps=b['steps'], remaining=ta['remaining'],
                plans=[dict(step=q['step'], length=len(q['cells']), bends=bends(q['cells']), shared=q['shared']) for q in ta['routes']],
                original=ta['matched'],side=tb['matched'])
    assert witness and len(losses)==35 and matched['introduced']==100 and matched['avoided']==115
    report.update(suites=stats,proximity=matched,delayRangeThirds=[f(x['delayThirds'] for x in losses) for f in (min,max)],
                  witness=witness,losses=losses)
    return report


def compare_disjoint(raw, rerun=None):
    """Restrict the pilot to an ally with a known, non-overlapping path."""
    rows = [row for row in raw['rows'] if row['order']['group']=='traffic']
    if rerun is not None:
        assert rerun['mapRevision'] == raw['mapRevision']
        assert len(rerun['rows']) == len(rows)
        compact(rerun)
    counts, longer, chosen = Counter(), [], []
    for i,row in enumerate(rows):
        a = row['original']
        traffic = a['traffic']
        eligible = bool(traffic['remaining']) and not traffic['shared']
        b = row['side'] if eligible else a
        if rerun is not None:
            observed = rerun['rows'][i]
            assert observed['order'] == row['order']
            for name,expected in [('original',a),('side',b)]:
                actual = observed[name]
                # When steering is withheld both visits have the original
                # length. The earlier common cutoff may now be different.
                if not eligible:
                    assert observed['original'] == observed['side']
                    actual = dict(actual,traffic=dict(actual['traffic'],matched=expected['traffic']['matched']))
                assert actual == expected, (i,name)
        chosen.append(b)
        old = traffic['matched']['below']
        new = b['traffic']['matched']['below']
        counts.update(visits=1, eligible=int(eligible), applied=int(bool(b['response'])),
                      earlier=int(b['thirds']<a['thirds']), later=int(b['thirds']>a['thirds']),
                      introduced=int(bool(new) and not old), avoided=int(bool(old) and not new),
                      contactsSaved=len(a['hits'])-len(b['hits']))
        if len(new)>len(old):
            order = row['order']
            longer.append(dict(ally=order['allySlot']+1, departure=order['startMs'],
                               burst=order['burstMs'], before=len(old), after=len(new)))
    digest = hashlib.sha256(json.dumps(chosen,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return dict(counts=counts, longer=longer, selectionsSha256=digest)


def seal(work,out):
    raw = bench.load(work/'traffic.json')
    raw['server'] = (work/'server.sha256').read_text()
    raw['controls'] = controls(work/'control')
    compact(raw)
    tape = work/'traffic.timeline.json'
    report = analyze(raw,bench.load(tape))
    out.mkdir(parents=True, exist_ok=True)
    disjoint = compare_disjoint(raw,bench.load(work/'traffic.disjoint.json'))
    (out/'disjoint.json').write_bytes((json.dumps(disjoint,indent=2)+'\n').encode())
    (out/'timeline.json').write_bytes(tape.read_bytes())
    (out/'visits.json.gz').write_bytes(gzip.compress(json.dumps(raw,separators=(',',':')).encode(),mtime=0))
    (out/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['capture','seal','verify'])
    parser.add_argument('paths',type=Path,nargs='*')
    parser.add_argument('--out',type=Path,default=HERE)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Run with assertions enabled')
    if args.action == 'capture':
        capture(*args.paths)
    elif args.action == 'seal':
        seal(*args.paths,args.out)
    else:
        report = analyze(bench.load(args.out/'visits.json.gz'),bench.load(args.out/'timeline.json'))
        assert json.loads(json.dumps(report)) == bench.load(args.out/'comparison.json')
        assert compare_disjoint(bench.load(args.out/'visits.json.gz')) == bench.load(args.out/'disjoint.json')
        print('Verified 5,608 entry controls, 1,736 restored visits and 3,097 paired Salt Archive schedules.')
