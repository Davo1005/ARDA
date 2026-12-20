"""Recheck the east-loft schedules, including the two wall 40 encounters."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
import gzip
import json
import sys

import windlass_sweep as w
from windlass_sweep import (
    QA, ARCH, PHASES, CAP, cap, t, check, read, save, gz, run, receipt,
    summary, visits, differences, grid
)

WORK = QA.parents[1]/'.local-check/keelson-sweep'
HERE = ARCH/'keelson/sweep'
w.WORK = WORK
REFERENCES = [198,199,200,201,207,208,209,210]
DURATIONS = list(range(1,101))


def dense_driver():
    source = w.harness()
    for old,new in ((w.AT,REFERENCES),(w.DURATIONS,DURATIONS)):
        def table(rows):
            return 'new int[]{'+', '.join(map(str,rows))+'}'
        check(source.count(table(old))==1, 'interval visitor changed')
        source = source.replace(table(old),table(new))
    return source


def dense(phase,pub):
    folder = WORK/'dense'/phase
    folder.mkdir(parents=True,exist_ok=True)
    project = folder/'Visit.csproj'
    spec = (QA/'wheeltrack_checks.csproj').read_text().replace('wheeltrack_checks.cs','Visit.cs')
    (folder/'Visit.cs').write_text(dense_driver(),encoding='utf8')
    project.write_text(spec)
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj','-o',folder/'bin',
        f'-p:GameDir={pub}','-v:q')
    w.extra(folder,pub,'probe')


def build(phase,pub):
    with ThreadPoolExecutor(2) as pool:
        extra = pool.submit(dense,phase,pub)
        w.build(phase,pub)
        extra.result()
    compile_timer(phase,pub)

def benchmark_driver():
    # Time the regular control batches and two representative Cyan 5 cases.
    source = w.harness()
    i = source.index('if(args.Length==3&&args[2]=="bench")')
    j = source.index('if(args.Length==3&&args[2]=="regular")')
    block = source[i:j]
    edits = [
        ('new[]{0,71,90,100}', 'new[]{0,71,90,100,199,209}'),
        ('long plan=0', '''bool focus=cadence>100;
        if(focus && !east)continue;
        int phase=cadence==209 ? 2 : 0;
        long plan=0'''),
        ('new Player("Visitor",team,slot:slot)', 'new Player("Visitor",focus?"cyan":team,slot:focus?4:slot)'),
        ('int dt=benchmarkIntervals[tick%8];\n                if (dt==71) dt=cadence;',
         '''int dt=benchmarkIntervals[(tick+phase)%8];
                if (dt==71)dt=focus?(cadence==209 ? 99 : 100):cadence;
                if(focus && tick==cadence-phase)dt=cadence==209?70:16;''')
    ]
    for old,new in edits:
        check(block.count(old)==1, 'benchmark code changed')
        block = block.replace(old,new)
    return source[:i]+block+source[j:]


def compile_timer(phase,pub):
    folder = WORK/'timing'/phase
    folder.mkdir(parents=True,exist_ok=True)
    project = folder/'Visit.csproj'
    project.write_text((QA/'wheeltrack_checks.csproj').read_text().replace('wheeltrack_checks.cs','Visit.cs'))
    (folder/'Visit.cs').write_text(benchmark_driver(),encoding='utf8')
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj','-o',folder/'bin',
        f'-p:GameDir={pub}','-v:q')


def bench(before,after,core='4'):
    cap.WORK = WORK/'timing'
    cap.bench(before,after,core)


def focus_cost(data):
    from statistics import median
    result = {}
    for ref,i,ph,dt in ((199,1,0,16),(209,0,2,70)):
        stats = result[str(ref)] = []
        for phase,batch in zip(cap.k.ORDER,data['bench']['runs'],strict=True):
            rows = [r for r in batch['batches'] if r['cadence']==ref]
            check([r['round'] for r in rows]==list(range(13)), 'C5 timed rounds')
            trial, = [r for r in data[phase+'-probe']['trials'] if not r['facing']
                      and (r['schedule'],r['phase'],r['reference'],r['replacement'])==(i,ph,ref,dt)]
            steps = 16*(trial['tick']+1)
            contacts = 16*len(trial['contacts'])
            check(all(s['east'] and s['n']==steps and s['hits']==contacts and not s['allocated']
                      for s in rows), 'timed C5 visit')
            def measure(key,unit,denom):
                return round(median(s[key] for s in rows)*unit/batch['frequency']/denom,3)
            stats.append(dict(phase=phase,steps=steps,hits=contacts,planUs=measure('plan',1e6,16),
                              steerNs=measure('steer',1e9,steps),steerUsPerVisit=measure('steer',1e6,16),
                              moveNs=measure('move',1e9,steps),maxSteerBytes=0))
    return result


def check_dense(document,base,probes):
    check(document['intervals']==t.STEPS[98:], 'dense clocks')
    rows = visits(document,True)
    check(rows.keys()==set(product(range(2),range(8),[False,True],[True],['c5'],REFERENCES,DURATIONS)),
          'dense coverage')
    controls = shared = 0
    for key,row in rows.items():
        schedule,phase,facing,east,seat,ref,dt = key
        ordinary = base[schedule+98,phase,facing,east,seat]
        check(row['plans']==ordinary['plans'], 'dense plan')
        if dt==document['intervals'][schedule][ref%8]:
            check(row==dict(ordinary,schedule=schedule,reference=ref,replacement=dt), 'unchanged interval')
            controls += 1
        if key in probes:
            check(row==probes[key], 'dense overlap')
            shared += 1
    check(controls==256 and shared==1920, 'overlap count')
    return rows


def previous(probes):
    prior = visits(gz(w.HERE/'before-probe.json.gz'),True)
    before,after = probes.values()
    delayed = []
    touches = []
    check(prior.keys()==before.keys()==after.keys(), 'Windlass probe conditions')
    for k,old in prior.items():
        x,y = before[k],after[k]
        record = dict(second=k[0]+99,phase=k[1],fixed=k[2],reference=k[-2],replacement=k[-1],
                      eyeletMs=old['ms'],beforeMs=x['ms'],afterMs=y['ms'],
                      before=cap.b.counts([x]),after=cap.b.counts([y]))
        if old['ms']<x['ms']:
            delayed.append(record)
        if x['contacts']:
            touches.append(record)
    check(len(delayed)==124 and len(touches)==20, 'previous cases')
    check(all(r['before']=={'40':1} for r in touches), 'different retained wall')
    return dict(delayed=delayed,touched=touches,
                recovered=sum(r['afterMs']<=r['eyeletMs'] for r in delayed),
                improved=sum(r['afterMs']<r['beforeMs'] for r in delayed),
                cleared=sum(not r['after'] for r in touches),
                vsEyelet=differences(prior,after))


def cluster(before,after):
    groups = []
    for i,ref in product(range(2),REFERENCES):
        keys = [k for k in before if k[0]==i and k[-2]==ref]
        result = summary((before[k] for k in keys),(after[k] for k in keys))
        def touched(rows):
            return sorted({k[-1] for k in keys if rows[k]['contacts']})
        groups.append(dict(second=i+99,reference=ref,stats=result,
                           beforeDurations=touched(before),afterDurations=touched(after)))
    return groups


def subsets(before,after):
    # Report every interval where a crossing survives, a new wall appears
    # or the same runner spends longer reaching the loft.
    affected = Counter()
    for k,x in before.items():
        y = after[k]
        if x['contacts'] or y['contacts'] or x['ms']<y['ms']:
            affected[(k[0]+99,k[1],k[-2],k[-1],y['ms']-x['ms'],
                      tuple(w for c in x['contacts'] for w in c['blocks']),
                      tuple(w for c in y['contacts'] for w in c['blocks']))] += 1
    return [dict(second=i,phase=p,reference=r,replacement=d,deltaMs=delta,
                 before=list(a),after=list(b),headings=count)
            for (i,p,r,d,delta,a,b),count in sorted(affected.items())]

def wall_evidence(rows):
    # Block 40 is centred at (11,5.0833), width .3, depth 1.9667. The
    # player has a .45 m radius. The movement solver sweeps X, then Z.
    plane = 5.0833-1.9667/2-.45
    directions = Counter()
    for row in rows.values():
        for hit in row['contacts']:
            start = hit['from']
            along_x = (abs(hit['x']-11.6)<1e-9 and start['x']>11.6 and
                       abs(start['z']-5.0833)<=1.9667/2+.45+1e-9)
            along_z = (abs(hit['z']-plane)<1e-9 and start['z']<plane and
                       abs(hit['x']-11)<=.6+1e-9)
            check(hit['blocks']==[40] and along_x!=along_z, 'unexplained contact')
            directions[(hit['cursor'],hit['dt'],'x' if along_x else 'z')] += 1
    return [dict(cursor=c,interval=d,axis=a,events=n) for (c,d,a),n in sorted(directions.items())]


def compare(data):
    bluewake = gz(CAP)
    fixed = gz(ARCH/'keelturn/traces/after.json.gz')
    tables,probes,detailed,builds,variations = {},{},{},{},{}
    for p in PHASES:
        identity = builds[p] = {k:data[p][k] for k in ('server','mapRevision')}
        for suffix in ('','-stress','-vary','-probe','-dense'):
            doc = data[p+suffix]
            check(all(doc[k]==v for k,v in identity.items()), 'mixed release')
            if p=='before' and suffix!='-dense':
                check(doc==dict(gz(w.HERE/f'after{suffix}.json.gz'),**identity), 'Windlass reference')
        check(receipt(dict(fixed,**identity))==data['regular'][p], '60 Hz replay')
        tables[p],probes[p] = grid(data,p)
        detailed[p] = check_dense(data[p+'-dense'],tables[p],probes[p])
        cap.clocks(data[p+'-vary']['runs'])
        variations[p] = cap.b.variations(data[p+'-vary'],data[p+'-stress'],bluewake)
    clock = t.compare(*(data[p] for p in PHASES))
    loft = differences(*tables.values())
    check(loft['earlier']==clock['earlier'] and loft['later']==clock['later'], 'primary arrivals')
    jitter = cap.k.jitter(*(data[p+'-stress'] for p in PHASES))
    main = summary(*(data[p+'-stress']['trials'] for p in PHASES))
    historical = cap.summarize_variations(*variations.values())
    probe = differences(*probes.values())
    dense = differences(*detailed.values())
    check(not main['before'] and not main['after'] and not historical['candidate'], 'control contact')
    check(not (loft['later'] or main['later'] or main['earlier'] or historical['later'] or
               historical['earlier']), 'unexpected control time')
    check(probe['before']=={'40':20} and dense['before']=={'40':244}, 'original walls')
    check(not probe['addedByVisit'] and not dense['addedByVisit'], 'new contact')
    check(not (probe['later'] or dense['later']), 'new delay')
    extra = differences(*({k:r for k,r in rows.items() if k not in probes[p]}
                          for p,rows in detailed.items()))
    check(extra['visits']==23680, 'dense overlap')
    return dict(builds=builds,clock=clock,loft=loft,main=main,jitter=jitter,
                historical=historical,bluewakeSha256=receipt(bluewake),
                fixed=cap.b.regular([fixed]),probe=probe,dense=dense,extra=extra,
                earlierIssues=previous(probes),denseGroups=cluster(*detailed.values()),
                wall40={p:wall_evidence(s) for p,s in detailed.items()},
                affected=subsets(*detailed.values()),**w.changed(tables,probes))


def report(data):
    result = compare(data)
    for run_ in data['bench']['runs']:
        check(all(run_[k]==v for k,v in result['builds'][run_['label']].items()), 'timing build')
    return dict(result,cpu=w.cpu(data),focusCost=focus_cost(data),digests={k:receipt(v) for k,v in data.items()})


def preview(result):
    for k in ('loft','main','probe','dense','extra'):
        group = result[k]
        print(k,{s:group[s] for s in ('visits','earlier','equal','later','before','after','sameResult')})
    print('Prior exceptions',{k:result['earlierIssues'][k] for k in ('cleared','improved','recovered')})


def recordings(timing):
    data = {}
    for phase in PHASES:
        data[phase] = read(WORK/phase/'raw.json')
        data[phase+'-dense'] = read(WORK/'dense'/phase/'probe.json')
        for mode in ('stress','vary','probe'):
            data[phase+'-'+mode] = read(WORK/'extra'/phase/(mode+'.json'))
    fixed = {phase:read(WORK/'extra'/phase/'regular.json') for phase in PHASES}
    cap.b.regular(list(fixed.values()))
    data['regular'] = {p:receipt(doc) for p,doc in fixed.items()}
    if timing:
        data['bench'] = read(WORK/'timing/bench.json')
    return data


def pack(path,obj):
    path.write_bytes(gzip.compress(json.dumps(obj,separators=(',',':')).encode(),compresslevel=6,mtime=0))


def seal(dest):
    data = recordings(True)
    result = report(data)
    dest.mkdir(parents=True,exist_ok=True)
    for key in ('before-dense','bench'):
        pack(dest/(key+'.json.gz'),data[key])
    delta = {}
    for suffix in ('','-probe','-dense','-stress','-vary'):
        old,new = (data[p+suffix] for p in PHASES)
        key = 'runs' if suffix=='-vary' else 'trials'
        check(dict(old,**{key:new[key]},**result['builds']['after'])==new, 'schema change')
        delta[suffix or '-loft'] = [[i,y] for i,(x,y) in enumerate(zip(old[key],new[key],strict=True))
                                    if x!=y]
    pack(dest/'changes.json.gz',dict(builds=result['builds'],regular=data['regular'],delta=delta))
    save(dest/'comparison.json',result)
    del data,old,new
    verify(dest)


def verify(dest):
    archive = gz(dest/'changes.json.gz')
    data = dict(bench=gz(dest/'bench.json.gz'),regular=archive['regular'])
    for suffix in ('','-probe','-dense','-stress','-vary'):
        if suffix=='-dense':
            before = gz(dest/'before-dense.json.gz')
        else:
            before = dict(gz(w.HERE/f'after{suffix}.json.gz'),**archive['builds']['before'])
        key = 'runs' if suffix=='-vary' else 'trials'
        rows = before[key].copy()
        last = -1
        for i,row in archive['delta'][suffix or '-loft']:
            check(last<i<len(rows) and row!=rows[i], 'duplicate or unchanged record')
            rows[i] = row
            last = i
        data['before'+suffix] = before
        data['after'+suffix] = dict(before,**{key:rows},**archive['builds']['after'])
    result = report(data)
    check(result==read(dest/'comparison.json'), 'archive drift')
    preview(result)


if __name__=='__main__':
    op = sys.argv[1]
    if op in PHASES:
        build(op,Path(sys.argv[2]).resolve(strict=True))
    elif op=='bench':
        bench(*sys.argv[2:])
    elif op=='compare':
        preview(compare(recordings(False)))
    elif op in ('seal','verify'):
        (seal if op=='seal' else verify)(Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
    else:
        raise ValueError(op)
