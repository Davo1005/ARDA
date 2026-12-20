"""Reproduce Tiller and Starboard with the original Bluewake contact schedule."""
from collections import Counter
from pathlib import Path
import gzip
import json
import sys

import caprail_trace as c
from caprail_smoke import CLOCKS, STEPS, SWEEP
from caprail_trace import QA, ARCH, PHASES, REFERENCE, check, gz, read, receipt, save, run

WORK = QA.parents[1]/'.local-check/tiller-sweep'
HERE = ARCH/'tiller/sweep'
c.WORK = WORK
MODES = ('regular','stress','vary','sweep')


def build(phase,publication):
    pub = Path(publication).resolve(strict=True)
    c.check_geometry(pub)
    folder = WORK/phase
    folder.mkdir(parents=True,exist_ok=True)
    project = folder/'Visitor.csproj'
    spec = (QA/'wheeltrack_checks.csproj').read_text()
    project.write_text(spec.replace('wheeltrack_checks.cs','Visitor.cs'))
    source = c.harness()
    anchor = 'intervals=[[3,90,36,100,5,43,2,56]];'
    check(source.count(anchor)==1 and source.count('"all90"')==2, 'visitor clock driver changed')
    source = source.replace(anchor, 'intervals='+json.dumps(CLOCKS)+';').replace('"all90"', '"sweep"')
    (folder/'Visitor.cs').write_text(source,encoding='utf8')
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj',
        '-o',folder/'bin',f'-p:GameDir={pub}','-v:q')
    frozen = folder/'bluewake.json'
    frozen.write_bytes(gzip.decompress((REFERENCE/'before-stress.json.gz').read_bytes()))
    for mode in MODES:
        output = WORK/f'{phase}-{mode}.json'
        run('dotnet',folder/'bin/BotNavigationChecks.dll',pub,output,mode,*([frozen] if mode=='vary' else []))
        print(phase,mode,flush=True)

    clean_tape(pub,phase)


def clean_tape(pub,phase):
    # Repeat the east visits that Sailframe cleared. Record releases of both
    # movement controls separately from actual stops and arrival.
    history = gz(SWEEP/'before.json.gz')['trials']
    keep = [i for i,r in enumerate(history) if r['east'] and not r['contacts']]
    folder = WORK/(phase+'-probe')
    folder.mkdir(exist_ok=True)
    src = WORK/phase
    driver = (src/'Visitor.cs').read_text(encoding='utf8')
    hook = 'route.Steer(actor,mesh,now,facing?1.27:null);'
    for old,new in [
        ('var trials=new List<object>();',
         'var trials=new List<object>();int ordinal=-1;HashSet<int> wanted=['+','.join(map(str,keep))+'];'),
        ('int maxDead=0,dead=0;',
         'int maxDead=0,dead=0;if(!wanted.Contains(++ordinal))continue;var stops=new List<object>();'),
        (hook,hook+'''
            if(!route.Arrived && Inputs.Forward(actor)==0 && Inputs.Strafe(actor)==0)
                stops.Add(new{tick,dt,actor.X,actor.Z,route.Cursor,goal=mesh.Point(route.Cells[route.Cursor])});'''),
        ('trials.Add(new{schedule,phase,east','trials.Add(new{stops,schedule,phase,east')
    ]:
        check(driver.count(old)==1,'unexpected visitor')
        driver = driver.replace(old,new)
    (folder/'Visitor.cs').write_text(driver,encoding='utf8')
    project = folder/'Visitor.csproj'
    project.write_bytes((src/'Visitor.csproj').read_bytes())
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj',
        '-o',folder/'bin',f'-p:GameDir={pub}','-v:q')
    run('dotnet',folder/'bin/BotNavigationChecks.dll',pub,WORK/f'{phase}-probe.json','sweep')
    print(phase,'clean east',flush=True)


def key(r):
    return (r['schedule'],r['phase'],r['east'],r['facing'],r['id'])


def stamp(doc):
    return {k:doc[k] for k in ('server','mapRevision')}


def verify_clock(doc):
    for r in doc['trials']:
        clock = doc['intervals'][r['schedule']]
        cycles,tail = divmod(r['tick']+1,len(clock))
        phase = r['phase']
        check(r['ms']==cycles*sum(clock)+sum((clock*2)[phase:phase+tail]), 'elapsed time')
        check(r['arrived'] and not r['contacts'] and len(r['plans'])==1 and r['miss']<.32,
              'approach failed')


def difference(values):
    counts = Counter(values)
    return dict(visits=len(values),earlier=sum(q<0 for q in values),same=counts[0],
                later=sum(q>0 for q in values),totalMs=sum(values),
                minMs=min(values),maxMs=max(values),
                deltasMs={str(ms):counts[ms] for ms in sorted(counts)})


def matrix(past,before,after,probes):
    # The middle publication already has Caprail's corner braking.
    a,b,d = (table['trials'] for table in (past,before,after))
    check(past['intervals']==before['intervals']==after['intervals']==CLOCKS, 'clock matrix')
    check(len(a)==len(set(map(key,a)))==8192, 'matrix shape')
    records,clear = [],[]
    for old,x,y in zip(a,b,d,strict=True):
        check(key(old)==key(x)==key(y) and old['plans']==x['plans']==y['plans'], 'clock or plan')
        check(old['arrived'] and y['maxDead']<=56, 'arrival or stationary interval')
        schedule = STEPS[x['schedule']]
        if not x['east'] or schedule==71:
            check(x==y, 'west or original schedule changed')
        row = dict(step=schedule,phase=x['phase'],east=x['east'],facing=x['facing'],seat=x['id'],
                   sailframe=old['ms'],starboard=x['ms'],tiller=y['ms'],deltaMs=y['ms']-x['ms'],
                   wasClear=not old['contacts'])
        if not old['contacts']:
            clear.append(row)
            check(old['ms']==x['ms']==y['ms'], 'clean arrival changed')
        records.append(row)
    check(len(clear)==5052 and sum(r['east'] for r in clear)==956, 'clean coverage')
    check(sum(len(t['contacts']) for t in a)==5536, 'historic contacts')
    overlaps,releases = [],[]
    for phase,samples in zip(PHASES,(b,d),strict=True):
        data = probes[phase]
        check(data['intervals']==CLOCKS and len(data['trials'])==956, 'clean probe coverage')
        selected = [r for h,r in zip(a,samples,strict=True) if not h['contacts'] and r['east']]
        for row,r in zip(data['trials'],selected,strict=True):
            check({k:v for k,v in row.items() if k!='stops'}==r, 'clean probe visit')
            for brake in row['stops']:
                check(brake['dt']==CLOCKS[r['schedule']][(brake['tick']+r['phase'])%8],
                      'braking time')
        by_input = Counter((r['id'],STEPS[r['schedule']],p['dt'],
                            round(p['goal']['x'],4),round(p['goal']['z'],4))
                           for r in data['trials'] for p in r['stops'])
        releases.append([dict(seat=seat,step=step,dt=dt,goal=[x,z],count=n)
                         for (seat,step,dt,x,z),n in sorted(by_input.items())])
        overlaps.append([row['stops'] for row in data['trials']])
    focus = [r for r in records if r['east'] and r['seat']=='c5' and r['step']==100]
    check(len(focus)==16 and all(t['starboard']-t['sailframe']==645 for t in focus), 'C5 baseline')
    comparison = {}
    for source,target in (('sailframe','starboard'),('sailframe','tiller'),('starboard','tiller')):
        delta = [t[target]-t[source] for t in records]
        comparison[target+'Vs'+source.title()] = dict(**difference(delta),
            latest=records[delta.index(max(delta))],earliest=records[delta.index(min(delta))])
    per_step = {str(ms):difference([r['deltaMs'] for r in records if r['step']==ms])for ms in STEPS}
    clean = dict(clocks=len(clear),west=4096,east=956,releases=dict(zip(PHASES,releases,strict=True)),
                 sameAsSailframe=[sum(old==r for old,r in zip(a,rows,strict=True) if not old['contacts'])
                                  for rows in (b,d)],
                 sameAsStarboard=sum(x==y for old,x,y in zip(a,b,d,strict=True) if not old['contacts']),
                 eastBrakeVisits=[sum(bool(brakes) for brakes in projection) for projection in overlaps],
                 changedBrakeVisits=sum(x!=y for x,y in zip(*overlaps,strict=True)))
    changes = [r for r in records if r['deltaMs']]
    check(changes and all(r['step']==100 and r['deltaMs']<0 for r in changes), 'arrival regression')
    check(all(u==v for u,v in zip(*overlaps,strict=True)), 'clean turn input changed')
    check(all(x==y for h,x,y in zip(a,b,d,strict=True) if not h['contacts']), 'clean control changed')
    check(all(x==dict(y,miss=x['miss']) for x,y in zip(b,d,strict=True) if x['ms']==y['ms']),
          'unexpected difference on an unchanged clock')
    return dict(**comparison,clean=clean,focus=focus,steps=per_step,plans=len(a),
                movements=[sum(r['tick']+1 for r in table)for table in (b,d)],
                identical=sum(x==y for x,y in zip(b,d,strict=True)),
                peakIdleMs=max(r['maxDead'] for r in d),maxMissM=max(r['miss'] for r in d)),changes


def overlap(sweep,main,cases):
    rows = {(STEPS[r['schedule']],r['east'],c.b.label(r)):r for r in sweep['trials']}
    check(len(rows)==8192, 'unique clocks')
    normal = [r for r in main['trials'] if r['schedule']==3]
    for r in normal:
        check(r==dict(rows[71,r['east'],c.b.label(r)],schedule=3), '71 ms control')
    count = 0
    for (label,kind,step),t in cases.items():
        if kind!='whole71':
            continue
        r = rows[step,True,label]
        check(all(t[k]==r[k] for k in ('ms','tick','arrived','miss','plans','maxDead','contacts')),
              'whole-clock variation')
        count += 1
    check(count==576 and len(normal)==512, 'repeated clocks')
    return dict(intervals=[CLOCKS[STEPS.index(90)]],trials=[
        dict(t,schedule=0) for t in sweep['trials'] if STEPS[t['schedule']]==90],**stamp(sweep))


def compare(raw):
    historical = gz(SWEEP/'before.json.gz')
    fixed = gz(ARCH/'keelturn/traces/after.json.gz')
    frozen = gz(REFERENCE/'before-stress.json.gz')
    builds,cases,probe = {},{},{}
    for phase in PHASES:
        m,v,s,p = (raw[phase+'-'+k] for k in ('stress','vary','sweep','probe'))
        builds[phase] = stamp(m)
        check(all(stamp(t)==builds[phase] for t in [v,s,p]), 'mixed builds')
        check(receipt(dict(fixed,**builds[phase]))==raw['regular'][phase], '60 Hz input tape')
        if phase=='before':
            for k,t in [('stress',m),('vary',v),('sweep',s)]:
                archived = SWEEP/'after.json.gz' if k=='sweep' else c.HERE/f'after-{k}.json.gz'
                check(t==dict(gz(archived),**builds[phase]), 'Caprail reference '+k)
        verify_clock(m)
        verify_clock(s)
        c.clocks(v['runs'])
        cases[phase] = c.b.variations(v,m,frozen)
        check(all(not x['contacts'] for x in cases[phase].values()), 'variation wall contact')
        probe[phase] = p
        raw[phase+'-all90'] = overlap(s,m,cases[phase])
    check(builds['before']['mapRevision']==builds['after']['mapRevision'], 'map change')
    check(builds['before']['server']!=builds['after']['server'], 'same server')
    groups = c.k.jitter(raw['before-stress'],raw['after-stress'])
    check(raw['before-stress']['trials']==raw['after-stress']['trials'], 'main visit change')
    main = dict(visits=2048,steps=sum(r['tick']+1 for r in raw['after-stress']['trials']),
                identical=sum(g['unchanged'] for g in groups),groups=groups)
    variants = c.summarize_variations(*cases.values())
    shifts = [dict(seat=label[0],phase=label[1],facing=label[2],window=kind,replacement=ms,
                   starboard=row['ms'],tiller=cases['after'][label,kind,ms]['ms'])
              for (label,kind,ms),row in cases['before'].items()
              if row['ms']!=cases['after'][label,kind,ms]['ms']]
    check(not shifts and all(v==dict(cases['after'][k],miss=v['miss']) for k,v in cases['before'].items()),
          'unexpected variation change')
    variants['identical'] = sum(v==cases['after'][k] for k,v in cases['before'].items())
    extra = c.all_seats(raw,cases)
    sweep,delta = matrix(historical,raw['before-sweep'],raw['after-sweep'],probe)
    changes = dict(sweep=delta,variations=shifts)
    result = dict(builds=builds,sailframe=stamp(historical),bluewake=receipt(frozen),
                  fixed=c.b.regular([fixed]),main=main,variations=variants,all90=extra,sweep=sweep,
                  changes=receipt(changes))
    return result,changes


def report(raw):
    result,changes = compare(raw)
    for run_ in raw['bench']['runs']:
        check(stamp(run_)==result['builds'][run_['label']], 'mixed benchmark')
    result['cpu'] = c.cpu(raw)
    result['digests'] = {k:receipt(raw[k]) for k in STEMS}
    return result,changes


STEMS = [f'{phase}-{k}' for phase in PHASES for k in ('stress','vary','sweep','probe')]+['bench']


def path(dest,stem):
    return dest/(stem.removesuffix('-sweep')+'.json.gz')


def seal(dest):
    raw = {k:read(WORK/(k+'.json')) for k in STEMS}
    fixed = {p:read(WORK/(p+'-regular.json')) for p in PHASES}
    c.b.regular(list(fixed.values()))
    raw['regular'] = {k:receipt(r) for k,r in fixed.items()}
    result,changes = report(raw)
    dest.mkdir(exist_ok=True,parents=True)
    for k in STEMS:
        path(dest,k).write_bytes(gzip.compress((WORK/(k+'.json')).read_bytes(),compresslevel=6,mtime=0))
    path(dest,'changes').write_bytes(gzip.compress(json.dumps(changes,separators=(',',':')).encode(),mtime=0))
    save(dest/'regular.json',raw['regular'])
    save(dest/'comparison.json',result)
    verify(dest)


def verify(dest):
    raw = {k:gz(path(dest,k)) for k in STEMS}
    raw['regular'] = read(dest/'regular.json')
    result,changes = report(raw)
    check(changes==gz(path(dest,'changes')), 'arrival deltas')
    check(result==read(dest/'comparison.json'), 'archive drift')
    print('Verified 2,048 main, 3,456 variations, 8,192 clock matrix, 5,052 clean clocks.')
    print('Sweep vs Starboard',result['sweep']['tillerVsStarboard'])

if __name__=='__main__':
    op = sys.argv[1]
    if op in PHASES:
        build(op,sys.argv[2])
    elif op=='bench':
        c.bench(*sys.argv[2:])
    elif op in ('seal','verify'):
        (seal if op=='seal' else verify)(Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
    else:
        raise ValueError(op)
