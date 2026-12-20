"""Salt Archive. Compare current occupancy, route reservations and crossing times."""
from argparse import ArgumentParser
from pathlib import Path
from math import dist,ceil
from statistics import median
from latchmark_salt import spans
import hashlib
import os
import json
import sealwake_salt as previous
from sealwake_salt import QA,ORDERS,bench,horizon,foil,zipped
HERE=bench.ARCHIVE/'twinfoil/salt'


def build(pub,work):
    horizon.build(pub,work)
    previous.adapt(work)
    source=(work/'Traffic.cs').read_text(encoding='utf8')
    source=source[:source.index('    private static void Check(')]+'}\n'
    source=source.replace('class Traffic','class Schedules').replace('private sealed record','internal sealed record')
    source=source.replace('private static IEnumerable','internal static IEnumerable')
    (work/'Schedules.cs').write_bytes(source.encode())
    replay=work/'Replay.cs'
    replay.write_bytes(bench.replace(replay.read_text(encoding='utf8'),'Traffic.Run(', 'Crossing.Run(').encode())
    exe=bench.original.tw.build(work,pub,[work/'TrialRoute.cs',replay,QA/'undertow_forecast.cs',
              work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',
              QA/'sealwake_salt.cs',QA/'twinfoil_salt.cs'])
    (work/'exe.txt').write_text(str(exe))
    (work/'server.sha256').write_text(hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest())


def capture(pub,work,mode):
    pub,work=pub.resolve(),work.resolve()
    if mode=='focus':
        build(pub,work)
    assert (work/'server.sha256').read_text()==hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    os.environ['TWINFOIL_MODE']=mode
    bench.original.run('dotnet',(work/'exe.txt').read_text(),pub,work/(mode+'.json'),'wide')


RULES=('native','any','cross','cell','brief')
EDGE=('native','cell','brief')


def pack(raw):
    # Only keep extra samples after a branch actually changes its input.
    # Coalesce repeated baseline payloads after matching all motion outcomes.
    for row in raw['rows']:
        b=row['results'][0]
        for r in row['results']:
            if r is not b:
                for field in ('bookings','hits','allyHits','plans','allyPlans','restore'):
                    assert r[field]==b[field],(row['order'],r['rule'],field)
                    del r[field]
                if not r['brake']:
                    for field in ('allyDone','steps','thirds','end','minGap','finish'):
                        assert r[field]==b[field]
                    assert not r['samples']['windows'] and not r['tape']
            if not r['tape']:
                # Retain step minima and exact 90 cm crossings. The full
                # sample count and grid are separately archived on the focus.
                windows=r.pop('samples')
                assert not windows['track']
                r['checks']=windows['endChecks']
                r['windows']=[[q['step'],q['elapsed'],q['min'],q['atMs'],q['spans']]
                               for q in windows['windows']]
    return raw


def record(row,base=None):
    o=row['order']
    names=RULES if base else EDGE
    first=row['results'][0]
    baseline=[]
    if base:
        assert o==base['order']
        v=base['original']
        assert all(first[k]==v[k] for k in ('steps','thirds','hits','plans','restore','end'))
        t=v['traffic']
        assert t['nearest']==first['minGap']
        assert t['allyHits']==first['allyHits'] and t['allyPlans']==first['allyPlans']
        assert t['routes']==first['bookings']
        baseline=base['probes'][0]['windows']
    result=dict(departure=o['startMs'],burst=o['burstMs'],ally=o['allySlot']+1,
                hits=len(first['hits']),allyHits=len(first['allyHits']))
    for rule,r in zip(names,row['results'],strict=True):
        assert rule==r['rule'] and r['steps']>=first['restore']
        assert bool(r['brake'])==bool(r['resume'])==(r['forecast'] is not None)
        assert dist(list(r['end'].values()),list(o['goal'].values()))<.5
        if r['brake']:
            assert r['brake']>first['restore'] and r['calls']>0 and r['forecast']<.9
            assert (r['resume']-r['brake'])==dict(any=13,cross=13,cell=11,brief=8)[rule]
            held=max((q for q in first['bookings'] if q['step']<=r['brake']),key=lambda q:q['step'])
            assert held['shared'] and first['restore']<held['step']
            if rule in ('cell','brief'):
                assert r['forecast']<=.4
        if rule!='native' and not r['brake']:
            assert all(r[k]==first[k] for k in ('steps','thirds','end','minGap','finish','allyDone'))
            result[rule]=dict(result['native'],calls=r['calls'])
            continue
        if 'samples' in r:
            windows=r['samples']['windows']
            assert r['samples']['endChecks']==r['steps']
        else:
            windows=[dict(step=s,elapsed=e,min=d,atMs=t,spans=intervals)
                     for s,e,d,t,intervals in r['windows']]
            if rule=='native' and base:
                assert not windows
                windows=baseline
            elif r['brake']:
                prefix=baseline if base else original
                assert r['checks']==r['steps']-r['brake']+1
                windows=[q for q in prefix if q['step']<r['brake']]+windows
            else:
                assert rule=='native' and r['checks']==r['steps']-first['restore']+1
        if rule=='native':
            original=windows
        drift=[q for q in windows if q['elapsed']>=8400]
        periods=spans(drift)
        near=sum(b-a for a,b in periods)
        minimum=min([r['minGap']]+[q['min'] for q in drift])
        assert (near>0)==(minimum<.9)
        result[rule]=dict(brake=r['brake'],resume=r['resume'],predicted=r['forecast'],
                          calls=r['calls'],arrival=r['thirds']/3,minimum=minimum,postMs=near,
                          spans=periods,allyFinished=r['allyDone']/3 or None)
    return result


def totals(rows,names):
    out=dict(count=len(rows),contacts=sum(r['hits'] for r in rows),
             allyContacts=sum(r['allyHits'] for r in rows))
    for name in names:
        pairs=[(r['native'],r[name]) for r in rows]
        active=[(a,b) for a,b in pairs if b['brake']]
        out[name]=dict(applied=len(active),calls=sum(b['calls'] for a,b in pairs),
             near=sum(b['postMs']>0 for a,b in pairs),shorter=sum(b['postMs']<a['postMs']-1e-8 for a,b in pairs),
             longer=sum(b['postMs']>a['postMs']+1e-8 for a,b in pairs),
             newNear=sum(b['postMs']>0==a['postMs'] for a,b in pairs),
             cleared=sum(a['postMs']>0==b['postMs'] for a,b in pairs),
             alreadyClear=sum(a['postMs']==0 for a,b in active),
             closerNear=sum(b['minimum']<min(.9,a['minimum']-1e-8) for a,b in pairs),
             minGap=min(b['minimum'] for a,b in pairs),
             minApplied=min((b['minimum'] for a,b in active),default=None),
             totalPostMs=sum(b['postMs'] for a,b in pairs),
             later=sum(b['arrival']>a['arrival'] for a,b in pairs),
             earlier=sum(b['arrival']<a['arrival'] for a,b in pairs),
             maxDelayMs=max(b['arrival']-a['arrival'] for a,b in pairs),
             totalDelayMs=sum(b['arrival']-a['arrival'] for a,b in pairs))
    return out


def costs(raw,focus):
    assert raw['mask'] and not raw['mask']&(raw['mask']-1)
    assert len(raw['rows'])==60
    entries={name:[] for name in RULES}
    for i,row in enumerate(raw['rows']):
        offset=(i//2)%5
        ref=focus['rows'][i%2]
        assert row['order']==ref['order'] and row['allyFirst']==ref['allyFirst']
        for name,r in zip(RULES[offset:]+RULES[:offset],row['results'],strict=True):
            baseline=ref['results'][RULES.index(name)]
            for k in ('rule','brake','steps','calls'):
                assert r[k]==baseline[k]
            assert r['bytes']>0 and r['span']>0
            if i>=10:
                entries[name].append(r)
    def summary(items):
        values=sorted(r['span']/10 for r in items)
        return dict(samples=len(items),medianUs=median(values),p95Us=values[ceil(.95*len(items))-1],
                    medianBytes=median(r['bytes'] for r in items))
    return dict(mask=raw['mask'],**{k:summary(v) for k,v in entries.items()})


def detail(focus):
    b=focus['rows'][0]['results'][0]
    assert focus['rows'][0]['results']==focus['rows'][1]['results']
    line=b['tape']
    assert b['hits']==[47,178] and b['plans']==[1,108,136,169,230]
    def closest(point,at):
        return min([dist(r[at:at+2],point),r[0],r[1]] for r in line)
    cells=[]
    for q in b['bookings']:
        key,=q['shared']
        p=[(key%297-148)*.4,(key//297-148)*.4]
        cells.append(dict(step=q['step'],cell=key,xz=p,sharedStepStartMs=line[q['step']-1][1],
                          a1GapStepTime=closest(p,2),a6GapStepTime=closest(p,4)))
    assert [r['cell'] for r in cells]==[44765,45953]
    turns=[r for prev,r in zip(line,line[1:]) if 380<=r[0]<=460 and prev[-2:]!=r[-2:]]
    assert [turn[0] for turn in turns]==[393,407,453]
    scenarios={}
    for r in focus['rows'][0]['results']:
        win=r['samples']['windows']
        q=min(win,key=lambda z:z['min'])
        scenarios[r['rule']]=dict(activation=r['brake'],resume=r['resume'],steps=r['steps'],
            a1ArrivalMs=r['thirds']/3,allyArrivalMs=r['finish']/3,minGap=q['min'],closestStep=q['step'],
            offsetMs=q['atMs'],atMs=q['elapsed']/3+q['atMs'],periods=spans(win))
        assert r['finish']==36700
    previous_gap=bench.load(previous.HERE/'comparison.json')['closestUnchanged']
    assert previous_gap['visit']['minimum']==scenarios['native']['minGap']
    assert previous_gap['nativeStep']==scenarios['native']['closestStep']
    return dict(cells=cells,turns=turns,scenarios=scenarios)


def analyze(data,edge,focus,timing):
    revision=focus['mapRevision']
    assert revision==data['mapRevision']==edge['mapRevision']==timing['mapRevision']
    prior=bench.load(previous.HERE/'comparison.json')
    assert prior['mapRevision']==revision
    out=dict(server=data['server'],mapRevision=revision,focus=detail(focus),timing=costs(timing,focus))
    assert len(edge['rows'])==3010 and len(data['rows'])==5470
    controls=previous.archive()
    for i,order in enumerate(ORDERS):
        source=previous.references(controls,order)
        cached=data['rows'][i::2]
        assert all(row['allyFirst']==bool(i) for row in cached)
        rows=[record(row,base) for row,(base,_,_) in zip(cached,source,strict=True)]
        assert len(rows)==2735
        assert all(r['ally']==6 for r in rows if r['cell']['brake'])
        assert all(r['cell']['brake']==r['brief']['brake'] for r in rows)
        measures=totals(rows,RULES)
        assert measures['cell']['applied']==measures['cell']['cleared']==7
        assert measures['brief']['cleared']==7
        assert measures['any']['closerNear']==1+5*i and measures['cross']['closerNear']==5*i
        assert measures['cross']['longer']==5*i
        extra=edge['rows'][i::2]
        assert all(row['allyFirst']==bool(i) for row in extra)
        fine=[record(row) for row in extra]
        assert [r['departure'] for r in fine]==[d for d in range(2500,2801) for _ in range(5)]
        assert all(r['ally']==6 and r['cell']['brake']==r['brief']['brake'] for r in fine)
        # The four exactly aligned starts are also part of the historical set.
        repeated=[r for r in rows[:725] if r['ally']==6 and r['departure']>=2500]
        shared=[r for r in fine if not r['departure']%100]
        assert len(repeated)==len(shared)==20
        for first,again in zip(repeated,shared,strict=True):
            assert all(first[k]==again[k] for k in ('departure','burst','hits','allyHits'))
            for k in EDGE:
                for field in ('brake','resume','arrival','spans','allyFinished','predicted'):
                    assert first[k][field]==again[k][field]
        stats=totals(fine,EDGE)
        assert stats['cell']['applied']==stats['cell']['later']==555+80*i
        assert stats['cell']['cleared']==498+16*i and stats['brief']['cleared']==475
        assert stats['cell']['closerNear']==stats['brief']['closerNear']==0
        assert stats['cell']['longer']==stats['brief']['longer']==0
        assert all(r['cell']['arrival']>=r['brief']['arrival']>=r['native']['arrival'] for r in fine)
        assert all(r['cell']['predicted']==r['brief']['predicted'] for r in fine)
        def worst(cases,key):
            return min(cases,key=lambda r:r[key]['minimum'])
        active=[r for r in fine if r['cell']['brake']]
        out[order]=dict(controls=measures,initial=totals(rows[:725],RULES),
                    first=totals(rows[725:1730],RULES),second=totals(rows[1730:],RULES),
                    simultaneous=totals([r for r in rows if r['departure']==2800],RULES),
                    extra=stats,tightest=worst(fine,'native'),after=worst(fine,'cell'),
                    weakestBrake=worst(active,'cell'),
                    largestLoss=min(rows,key=lambda r:r['any']['minimum']-r['native']['minimum']))
    return out


def seal(work,out):
    out.mkdir(exist_ok=True,parents=True)
    data=bench.load(work/'all.json')
    focus=bench.load(work/'focus.json')
    assert [q for q in data['rows'] if q['results'][0]['tape']]==focus['rows']
    data['server']=(work/'server.sha256').read_text()
    pack(data)
    edge=pack(bench.load(work/'edge.json'))
    timing=bench.load(work/'time.json')
    report=analyze(data,edge,focus,timing)
    for name,obj in [('schedules',data),('extra',edge),('focus',focus),('timing',timing)]:
        zipped(out/(name+'.json.gz'),obj)
    (out/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('capture','timing','seal','verify'))
    p.add_argument('paths',type=Path,nargs='*')
    p.add_argument('--out',type=Path,default=HERE)
    args=p.parse_args()
    if not __debug__:
        p.error('Enable assertions')
    if args.action=='capture':
        for mode in ('focus','all','edge'):
            capture(*args.paths,mode)
    elif args.action=='timing':
        capture(*args.paths,'time')
    elif args.action=='seal':
        seal(*args.paths,args.out)
    else:
        report=analyze(*(bench.load(args.out/(name+'.json.gz'))
                         for name in ('schedules','extra','focus','timing')))
        assert report==bench.load(args.out/'comparison.json')
        print('Verified 2,735 Salt controls and 1,505 A6 departures in each planning order.')
