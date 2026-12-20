"""Windlass. Replay the eastern loft on every 1–100 ms second interval."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import gzip
import json
import sys

import caprail_trace as cap
import tiller_clocks as t
from caprail_trace import QA, ARCH, check, read, save, gz, run, receipt

WORK = QA.parents[1]/'.local-check/windlass-sweep'
HERE = ARCH/'windlass/sweep'
PHASES = ('before','after')


def quick(pub):
    # Compare a local publication against the matching Windlass baseline.
    WORK.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=WORK,prefix='pilot-') as tmp:
        rows = t.capture(Path(tmp)/'clock',pub.resolve(strict=True))
    path = WORK/'before/raw.json'
    baseline = read(path) if path.is_file() else gz(HERE/'before.json.gz')
    print('Baseline',baseline['server'],'trial',rows['server'])
    diff,contact = Counter(),Counter()
    plans = missing = changed = 0
    bad = []
    for a,b in zip(baseline['trials'],rows['trials'],strict=True):
        check(all(a[k]==b[k] for k in ('id','phase','facing','schedule')), 'trial order')
        delta = b['ms']-a['ms']
        changed += a!=b
        plans += a['plans']!=b['plans']
        missing += not b['arrived']
        contact.update(i for hit in b['contacts'] for i in hit['blocks'])
        diff[delta] += 1
        if delta>0 or b['contacts']:
            bad.append((b['id'],b['schedule']+1,b['phase'],b['facing'],delta))
        if (b['id'],b['schedule'],b['phase'],b['facing'])==('c5',99,0,False):
            print('C5 100',a['ms'],b['ms'],delta)
    print('Visits',sum(diff.values()),'changed',changed,'earlier',sum(n for d,n in diff.items()if d<0),
          'same',diff[0],'later',sum(n for d,n in diff.items()if d>0),'min/max',min(diff),max(diff))
    print('Changed plans',plans,'missing',missing,'walls',dict(contact),'first delays or contacts',bad[:8])


AT = [199,201,203,204,205,207,209,401,403,405,407,409,411,417,419,425,427,429]
DURATIONS = [1,2,3,5,16,33,36,43,56,70,71,80,90,99,100]
CAP = cap.REFERENCE/'before-stress.json.gz'


def harness():
    source = cap.harness().replace('new[]{0,71,90}', 'new[]{0,71,90,100}')
    start = source.index('if(args.Length==3&&(args[2]=="stress"')
    stop = source.index('if(args.Length==3&&args[2]=="bench")')
    grid = source[start:stop]
    # Run a separate C5 visitor changing one update only. Reverse the
    # starting phase shift so the same interval is changed on each tape.
    variant = '''if(args.Length==3 && args[2]=="probe"){
    int[][] intervals=[[3,99,36,100,5,43,2,56],[3,100,36,100,5,43,2,56]];
    var trials=new List<object>();
    string team="cyan";
    int slot=4;
    bool east=true;
    for(int schedule=0;schedule<intervals.Length;schedule++)
    for(int phase=0;phase<8;phase++)
    foreach(bool facing in new[]{false,true})
    foreach(int reference in new int[]''' + json.dumps(AT).replace('[','{').replace(']','}') + ''')
    foreach(int replacement in new int[]''' + json.dumps(DURATIONS).replace('[','{').replace(']','}') + '''){
        int at=reference-phase;
'''
    variant += grid[grid.index('        var actor=new Player'):]
    variant = variant.replace('var now=TimeSpan.FromMilliseconds(ms);',
        'if(tick==at)dt=replacement;var now=TimeSpan.FromMilliseconds(ms);')
    variant = variant.replace('trials.Add(new{schedule,','trials.Add(new{reference,replacement,schedule,')
    return source[:start]+variant+source[start:]


def compile_extra(folder,pub):
    folder.mkdir(exist_ok=True,parents=True)
    project = folder/'Visit.csproj'
    spec = (QA/'wheeltrack_checks.csproj').read_text().replace('wheeltrack_checks.cs','Visit.cs')
    visitor = harness()
    (folder/'Visit.cs').write_text(visitor,encoding='utf8')
    project.write_text(spec)
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj','-o',folder/'bin',
        f'-p:GameDir={pub}','-v:q')


def extra(folder,pub,mode):
    output = folder/(mode+'.json')
    args = []
    if mode=='vary':
        frozen = folder/'bluewake.json'
        frozen.write_bytes(gzip.decompress(CAP.read_bytes()))
        args.append(frozen)
    run('dotnet',folder/'bin/BotNavigationChecks.dll',pub,output,mode,*args)
    print(folder.name,mode,flush=True)
    return read(output)


def supplementary(phase,pub):
    folder = WORK/'extra'/phase
    compile_extra(folder,pub)
    for mode in ('probe','stress','vary','regular'):
        extra(folder,pub,mode)


def build(phase,pub):
    cap.check_geometry(pub)
    WORK.mkdir(parents=True,exist_ok=True)
    # Compile the expanded clock grid and the supplementary cases separately.
    with TemporaryDirectory(dir=WORK,prefix='visit-') as tmp, ThreadPoolExecutor(2) as pool:
        future = pool.submit(supplementary,phase,pub)
        data = t.capture(Path(tmp)/'clock',pub)
        folder = WORK/phase
        folder.mkdir(exist_ok=True)
        (folder/'raw.json').write_bytes((Path(tmp)/'clock/raw.json').read_bytes())
        future.result()
    print(phase,data['server'],data['mapRevision'],len(data['trials']))


def bench(before,after,core='4'):
    cap.WORK = WORK/'extra'
    cap.bench(before,after,core)


def cpu(data):
    bench = data['bench']
    result = {}
    for cadence,name in ((0,'fixed60'),(71,'whole71'),(90,'whole90'),(100,'whole100')):
        runs = [dict(run,batches=[s for s in run['batches'] if s['cadence']==cadence])
                for run in bench['runs']]
        stats = result[name] = cap.k.performance(dict(bench,runs=runs))
        for i,phase in enumerate(cap.k.ORDER):
            for east,direction in ((True,'east'),(False,'west')):
                batch = stats[direction][i]
                check(batch['maxSteerBytes']==0 and batch['contactsPerBatch']==0, 'allocation or contact')
                count = batch['ticksPerBatch']
                check(all(s['n']==count and not s['hits'] for s in runs[i]['batches'] if s['east']==east),
                      'unstable timing route')
                if not cadence:
                    check(count==(20554 if east else 12401), 'fixed timing clock')
                elif cadence==71 or east:
                    suffix = '-stress' if cadence==71 else ''
                    index = 3 if cadence==71 else cadence-1
                    samples = [q for q in data[phase+suffix]['trials'] if q['east']==east
                               and q['phase']==0 and not q['facing'] and q['schedule']==index]
                    check(len(samples)==16 and sum(q['tick']+1 for q in samples)==count, 'timing clock')
        check(len({q['ticksPerBatch'] for q in stats['west']})==1, 'west timing route')
    return result


def summary(a,b):
    old,new = list(a),list(b)
    delta = Counter()
    added = Counter()
    removed = Counter()
    for x,y in zip(old,new,strict=True):
        check(x['plans']==y['plans'] and len(x['plans'])==1, 'changed plan')
        delta[y['ms']-x['ms']] += 1
        left,right = (Counter(cap.b.counts([r])) for r in (x,y))
        added.update(right-left)
        removed.update(left-right)
    return dict(visits=len(old),steps=[sum(r['tick']+1 for r in rows) for rows in (old,new)],
                maxMissM=[max(r['miss'] for r in rows) for rows in (old,new)],
                maxStationaryMs=[max(r['maxDead'] for r in rows) for rows in (old,new)],
                earlier=sum(n for d,n in delta.items() if d<0),equal=delta[0],
                later=sum(n for d,n in delta.items() if d>0),
                durationsMs={str(d):n for d,n in sorted(delta.items())},
                before=cap.b.counts(old),after=cap.b.counts(new),
                addedByVisit=dict(added),removedByVisit=dict(removed),
                distanceOnly=sum(x['miss']!=y['miss'] and dict(x,miss=y['miss'])==y
                                 for x,y in zip(old,new,strict=True)),
                sameResult=sum(x==y for x,y in zip(old,new,strict=True)))


def visits(raw,probe=False):
    intervals = raw['intervals']
    out = {}
    for row in raw['trials']:
        schedule = row['schedule']
        phase = row['phase']
        key = (schedule,phase,row['facing'],row['east'],row['id'])
        tape = intervals[schedule]
        change = 0
        at = -1
        if probe:
            ref = row['reference']
            at = ref-phase
            check(0<=at<row['tick'], 'probe not reached')
            change = row['replacement']-tape[ref%len(tape)]
            key += (ref,row['replacement'])
        def elapsed(n):
            cycles,tail = divmod(n,len(tape))
            return cycles*sum(tape)+sum((tape+tape)[phase:phase+tail])+(change if n>at else 0)
        check(row['ms']==elapsed(row['tick']+1) and row['arrived'] and row['miss']<=.8, 'visit end')
        for hit in row['contacts']:
            check(hit['blocks'] and elapsed(hit['tick'])==hit['ms'] and
                  elapsed(hit['tick']+1)-hit['ms']==hit['dt'], 'contact time')
        check(key not in out, 'duplicate visit')
        out[key] = row
    return out


def grid(data,phase):
    base = visits(data[phase])
    ids = [f'{side}{slot}' for side in 'ca' for slot in range(1,9)]
    check(base.keys()==set(product(range(100),range(8),[False,True],[True],ids)), 'grid coverage')
    doc = data[phase+'-probe']
    check(doc['intervals']==t.STEPS[98:], 'supplementary intervals')
    probes = visits(doc,True)
    check(probes.keys()==set(product(range(2),range(8),[False,True],[True],['c5'],AT,DURATIONS)),
          'supplementary coverage')
    for (i,phaseIndex,facing,east,seat,ref,dt),row in probes.items():
        ordinary = base[98+i,phaseIndex,facing,east,seat]
        check(row['plans']==ordinary['plans'], 'probe replan')
        if dt==doc['intervals'][i][ref%8]:
            check(row==dict(ordinary,schedule=i,reference=ref,replacement=dt), 'no-op probe')
    main = data[phase+'-stress']
    for (i,ph,heading,east,seat),row in visits(main).items():
        if east and i==3:
            check(row==dict(base[70,ph,heading,east,seat],schedule=3), '71 ms replay')
    return base,probes


def differences(left,right):
    check(left.keys()==right.keys(), 'case mismatch')
    return summary(left.values(),(right[k] for k in left))


def changed(base,probes):
    times = []
    for key,old in base['before'].items():
        new = base['after'][key]
        if old['ms']!=new['ms']:
            times.append(dict(second=key[0]+1,phase=key[1],facing=key[2],id=key[-1],
                              elapsedMs=[old['ms'],new['ms']],deltaMs=new['ms']-old['ms']))
    exceptions = []
    for key,old in probes['before'].items():
        new = probes['after'][key]
        if new['contacts'] or new['ms']>old['ms']:
            exceptions.append(dict(second=key[0]+99,phase=key[1],facing=key[2],
                                   reference=key[-2],replacement=key[-1],
                                   elapsedMs=[old['ms'],new['ms']],deltaMs=new['ms']-old['ms'],
                                   walls=cap.b.counts([new])))
    return dict(changedClocks=times,slowerOrTouchedProbes=exceptions)


def compare(data):
    historical = gz(CAP)
    standard = gz(ARCH/'keelturn/traces/after.json.gz')
    sets,probes,servers,varied = {},{},{},{}
    for phase in PHASES:
        raw,stress,vary = (data[phase+suffix] for suffix in ('','-stress','-vary'))
        identity = servers[phase] = {k:raw[k] for k in ('server','mapRevision')}
        checks = [stress,vary,data[phase+'-probe']]
        check(all(all(s[k]==value for k,value in identity.items()) for s in checks), 'mixed editions')
        check(receipt(dict(standard,**identity))==data['regular'][phase], '60 Hz replay')
        sets[phase],probes[phase] = grid(data,phase)
        cap.clocks(vary['runs'])
        varied[phase] = cap.b.variations(vary,stress,historical)

    clock = t.compare(data['before'],data['after'])
    loft = differences(*sets.values())
    check(loft['earlier']==clock['earlier'] and loft['later']==clock['later'], 'clock comparison')
    identities = {}
    for interval in (93,99,100):
        k = interval-1,0,False,True,'c5'
        identities[str(interval)] = [s[k] for s in sets.values()]
    east = {}
    for seat in sorted({k[-1] for k in sets['before']}):
        east[seat] = differences(*({k:v for k,v in s.items() if k[-1]==seat} for s in sets.values()))
    jitter = cap.k.jitter(data['before-stress'],data['after-stress'])
    main = summary(*(data[phase+'-stress']['trials'] for phase in PHASES))
    variations = cap.summarize_variations(*varied.values())
    check(not (loft['later'] or main['earlier'] or main['later'] or
               variations['earlier'] or variations['later']), 'unexpected clock change')
    steps = {}
    for ref in AT:
        steps[str(ref)] = differences(*({k:v for k,v in s.items() if k[-2]==ref} for s in probes.values()))
    focus = differences(*probes.values())
    check(focus['before']=={'40':60,'20':36}, 'baseline contacts')
    check(not main['before'] and not main['after'] and not variations['candidate'], 'control contact')
    check(not focus['addedByVisit'], 'new probe contacts')
    return dict(servers=servers,clock=clock,loft=loft,seats=east,phaseZero=identities,probe=focus,
                steps=steps,main=main,jitter=jitter,historical=variations,bluewakeSha256=receipt(historical),
                fixed=cap.b.regular([standard]),**changed(sets,probes))


def report(data):
    result = compare(data)
    for item in data['bench']['runs']:
        check(all(item[k]==v for k,v in result['servers'][item['label']].items()), 'mixed timing editions')
    return dict(result,cpu=cpu(data),sha256={k:receipt(v) for k,v in data.items()})


FILES = {phase:WORK/phase/'raw.json' for phase in PHASES}
FILES.update({phase+'-'+mode:WORK/'extra'/phase/(mode+'.json') for phase in PHASES
              for mode in ('probe','stress','vary')})
FILES['bench'] = WORK/'extra/bench.json'


def recordings(timing=True):
    fixed = {phase:read(WORK/'extra'/phase/'regular.json') for phase in PHASES}
    cap.b.regular(list(fixed.values()))
    raw = {key:read(source) for key,source in FILES.items() if timing or key!='bench'}
    raw['regular'] = {phase:receipt(item) for phase,item in fixed.items()}
    return raw


def seal(dest):
    data = recordings()
    result = report(data)
    dest.mkdir(parents=True,exist_ok=True)
    for key,source in FILES.items():
        (dest/(key+'.json.gz')).write_bytes(gzip.compress(source.read_bytes(),compresslevel=6,mtime=0))
    save(dest/'regular.json',data['regular'])
    save(dest/'comparison.json',result)
    verify(dest)


def verify(dest):
    raw = {name:gz(dest/(name+'.json.gz')) for name in FILES}
    raw['regular'] = read(dest/'regular.json')
    result = report(raw)
    check(result==read(dest/'comparison.json'), 'archived results differ')
    print('Verified 25,600 eastern loft clocks, 8,640 C5 probes, 2,048 main, 3,456 historical variations,')
    print('20,554 fixed east steps and four pinned timing passes.')
    for key in ('loft','probe','main'):
        print(key,result[key])

if __name__=='__main__':
    op = sys.argv[1]
    if op=='quick':
        quick(Path(sys.argv[2]))
    elif op in PHASES:
        build(op,Path(sys.argv[2]).resolve(strict=True))
    elif op=='compare':
        result = compare(recordings(False))
        for key in ('loft','probe','main'):
            print(key,result[key])
    elif op=='bench':
        bench(*sys.argv[2:])
    elif op in ('seal','verify'):
        (seal if op=='seal' else verify)(Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
    else:
        raise ValueError(op)
