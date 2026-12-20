"""Undertow. Explain the late Cyan 5 eastern loft visits using native steering."""
from collections import Counter
from pathlib import Path
import gzip
import json
import math
import sys

import windlass_sweep as w
import keelson_sweep as k
from windlass_sweep import QA, ARCH, read, gz, save, receipt, check, visits, run

WORK = QA.parents[1]/'.local-check/undertow-quay'
HERE = ARCH/'undertow/quay'
TAGS = ('eyelet','keelson')
COLUMNS = ('tick','dt','ms','cursor','x','y','z','vx','vz','yaw','contacts')


def history():
    eyelet = gz(w.HERE/'before-probe.json.gz')
    windlass = gz(w.HERE/'after-probe.json.gz')
    published = gz(k.HERE/'changes.json.gz')
    trials = windlass['trials'].copy()
    for i,row in published['delta']['-probe']:
        trials[i] = row
    keelson = dict(windlass,trials=trials,**published['builds']['after'])
    check(receipt(keelson)==read(k.HERE/'comparison.json')['digests']['after-probe'], 'Keelson probes')
    return dict(eyelet=eyelet,windlass=windlass,keelson=keelson)


def clocks():
    docs = history()
    rows = {tag:visits(doc,True) for tag,doc in docs.items()}
    selected = []
    for key,before in rows['eyelet'].items():
        after = rows['keelson'][key]
        if after['ms']<=before['ms']:
            continue
        check(rows['windlass'][key]==after, 'later clock changed since Windlass')
        i,phase,fixed,east,seat,reference,duration = key
        check(seat=='c5' and east and not before['contacts'] and not after['contacts'], 'wrong case')
        selected.append([99+i,phase,int(fixed),reference,duration])
    check(len(selected)==124, 'delayed coverage')
    return sorted(selected)


def driver():
    src = (QA/'tiller_trace.cs').read_text(encoding='utf8')
    prefix = src[:src.index('int[] intervals')]
    body = src[src.index('var actor ='):src.index('File.WriteAllText')]
    body = body.replace('int dt = intervals[tick % intervals.Length];',
                        'int dt=tick==spec[3]-spec[1] ? spec[4] : intervals[(tick+spec[1])%8];')
    body = body.replace('route.Steer(actor, mesh, now, null);','route.Steer(actor, mesh, now, spec[2]==1 ? 1.27 : null);')
    return prefix + '''
var tests=JsonSerializer.Deserialize<int[][]>(File.ReadAllText(args[2]))!;
var traces=new List<object>();
foreach(var spec in tests) {
int[] intervals=[3,spec[0],36,100,5,43,2,56];
''' + body + '''
traces.Add(new { spec, plan, cells, goal, spawn, actor.Team, actor.Slot, actor.Model, ms, frames });
}
File.WriteAllText(args[1], JsonSerializer.Serialize(new {
    server, world.MapRevision, traces, radius=Arena.PlayerRadius, blocks=world.Blocks
},opts));
'''


def capture(tag,pub):
    folder = WORK/tag
    folder.mkdir(parents=True,exist_ok=True)
    proj = folder/'Visitor.csproj'
    proj.write_text((QA/'wheeltrack_checks.csproj').read_text().replace('wheeltrack_checks.cs','Visit.cs'))
    (folder/'Visit.cs').write_text(driver(),encoding='utf8')
    save(folder/'clocks.json',clocks())
    run('dotnet','build',proj,'-c','Release','--artifacts-path',folder/'obj','-o',folder/'bin',
        f'-p:GameDir={pub}','-v:q')
    run('dotnet',folder/'bin/BotNavigationChecks.dll',pub,WORK/(tag+'.json'),folder/'clocks.json')


def packed(data):
    schedules = clocks()
    docs = history()
    index = {tag:visits(docs[tag],True) for tag in TAGS}
    results = []
    for tag in TAGS:
        check(data[tag]['server']==docs[tag]['server'] and
              data[tag]['mapRevision']==docs[tag]['mapRevision'], 'published server')
    for spec,x,y in zip(schedules,data['eyelet']['traces'],data['keelson']['traces'],strict=True):
        clock,phase,fixed,ref,dt = spec
        check(x['spec']==y['spec']==spec and x['cells']==y['cells'], 'clock or cell change')
        first = next(i for i,(a,b) in enumerate(zip(x['frames'],y['frames'])) if a!=b)
        samples = {}
        for tag,tape in zip(TAGS,[x,y]):
            row = index[tag][clock-99,phase,bool(fixed),True,'c5',ref,dt]
            check(row['plans']==[tape['plan']] and tape['ms']==row['ms'] and
                  row['tick']+1==len(tape['frames']), 'archived visit')
            end = tape['frames'][-1]
            check(abs(row['miss']-math.hypot(end['x']-tape['goal']['x'],end['z']-tape['goal']['z']))<1e-9,
                  'arrival position')
            check(not end['contacts'] and all(p['grounded'] for p in tape['frames']), 'unsafe motion')
            marks = {str(j):next(p['tick'] for p in tape['frames'] if p['cursor']>=j)
                     for j in (75,76,77,80,87,100,110,130,131,135,138,152,163)}
            saved = set(range(first-1,first+15))|set(marks.values())
            samples[tag] = dict(digest=receipt(tape),marks=marks,
                frames=[[tape['frames'][i][k] for k in COLUMNS] for i in sorted(saved)])
        results.append(dict(spec=spec,first=first,**samples))
    return results


def analyze(results):
    docs = history()
    index = {tag:visits(docs[tag],True) for tag in TAGS}
    distributions = {}
    examples = []
    for spec,row in zip(clocks(),results,strict=True):
        clock,phase,fixed,ref,dt = spec
        i = row['first']
        check(row['spec']==spec and i+phase in (204,212), 'first change')
        sample = {}
        for tag in TAGS:
            frames = {r[0]:dict(zip(COLUMNS,r,strict=True)) for r in row[tag]['frames']}
            for tick,p in frames.items():
                interval = [3,clock,36,100,5,43,2,56]
                steps = tick+1
                cycles,rest = divmod(steps,8)
                total = cycles*sum(interval)+sum((interval*2)[phase:phase+rest])
                if ref-phase<=tick:
                    total += dt-interval[ref%8]
                check(total==p['ms'] and p['dt']==interval[(tick+phase)%8] and not p['contacts'],
                      'sample clock')
            key = clock-99,phase,bool(fixed),True,'c5',ref,dt
            end = index[tag][key]
            check(frames[end['tick']]['ms']==end['ms'] and frames[end['tick']]['cursor']==163,
                  'last step')
            sample[tag] = frames
        a,b = sample.values()
        check(a[i-1]==b[i-1] and a[i]!=b[i] and a[i]['dt']==5 and
              a[i]['cursor']==b[i]['cursor']==75, 'approach')
        def speed(frame):
            return math.hypot(frame['vx'],frame['vz'])
        def mm(frame):
            return math.hypot(frame['x']-12,frame['z']-3.6)*1000
        check(abs(speed(a[i-1])-speed(a[i])-.3)<1e-10 and
              abs(math.hypot(b[i]['vx']-b[i-1]['vx'],b[i]['vz']-b[i-1]['vz'])-.15)<1e-10,
              'braking versus steering')
        check(mm(a[i+12])<75<mm(b[i+12]) and a[i+13]['cursor']==77 and b[i+13]['cursor']==76,
              'second turn')
        def delta(j):
            return b[row['keelson']['marks'][str(j)]]['ms']-a[row['eyelet']['marks'][str(j)]]['ms']
        check(delta(163)==sum(interval) and delta(80)==104, 'cycle loss')
        for j in (76,77,80,87,100,110,130,131,135,138,152,163):
            distributions.setdefault(str(j),Counter())[str(delta(j))]+=1
        if not fixed and phase==0 and (ref,dt) in ((199,33),(201,70)):
            examples.append(dict(spec=spec,first=i,remainingMm=1000*(3.6-a[i-1]['z']),
                                 speedIn=speed(a[i-1]),speedOut=[speed(f[i]) for f in (a,b)],
                                 distanceMm=[mm(f[i+12]) for f in (a,b)],
                                 elapsedMs=[index[tag][key]['ms'] for tag in TAGS]))
    return dict(examples=examples,delaysMs=distributions)

def pilot(pub,source,limit,name,mode):
    folder=WORK/name/mode
    folder.mkdir(parents=True,exist_ok=True)
    project=folder/'Visit.csproj'
    spec=(QA/'wheeltrack_checks.csproj').read_text().replace('wheeltrack_checks.cs','Visit.cs')
    spec=spec.replace('<Compile Include="Visit.cs"/>','<Compile Include="Visit.cs"/><Compile Include="Pilot.cs"/>')
    project.write_text(spec)
    code=source.read_text(encoding='utf8')
    marker='if (!parallelExit || remaining <= 0 || side * next >= 0) return true;'
    check(code.count(marker)==1 and 'remaining > 5 * ArrivalRadius' not in code,
          'provide unmodified Keelson BotRoute.cs for the private trials')
    code=code.replace(marker,marker+'\n                if (remaining > '+limit+' * ArrivalRadius) return true;')
    (folder/'Pilot.cs').write_text(code.replace('BotRoute','PilotRoute'),encoding='utf8')
    visitor=w.harness() if mode=='probe' else k.dense_driver()
    (folder/'Visit.cs').write_text(visitor.replace('BotRoute','PilotRoute'),encoding='utf8')
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj','-o',folder/'bin',
        f'-p:GameDir={pub}','-v:q')
    run('dotnet',folder/'bin/BotNavigationChecks.dll',pub,folder/'raw.json','probe')
    return read(folder/'raw.json')

def dense_base():
    base = gz(k.HERE/'before-dense.json.gz')
    prior = gz(k.HERE/'changes.json.gz')
    for i,row in prior['delta']['-dense']:
        base['trials'][i] = row
    return dict(base,**prior['builds']['after'])

def near(phase,pub):
    folder=WORK/'near'/phase
    folder.mkdir(parents=True,exist_ok=True)
    project=folder/'Visit.csproj'
    template=(QA/'wheeltrack_checks.csproj').read_text().replace('wheeltrack_checks.cs','Visit.cs')
    visitor=k.dense_driver()
    for i in (99,100):
        visitor=visitor.replace('[3,'+str(i)+',36,100,5,43,2,56]','[3,'+str(i-2)+',36,100,5,43,2,56]')
    if phase=='pilot':
        template=template.replace('<Compile Include="Visit.cs"/>','<Compile Include="Visit.cs"/><Compile Include="Pilot.cs"/>')
        visitor=visitor.replace('BotRoute','PilotRoute')
        (folder/'Pilot.cs').write_bytes((WORK/'limit5/dense/Pilot.cs').read_bytes())
    project.write_text(template)
    (folder/'Visit.cs').write_text(visitor,encoding='utf8')
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj','-o',folder/'bin',
        f'-p:GameDir={pub}','-v:q')
    run('dotnet',folder/'bin/BotNavigationChecks.dll',pub,folder/'raw.json','probe')
    return read(folder/'raw.json')

LIMITS = {'limit4':'4','limit475':'4.75','limit5':'5'}


def test(pub,source):
    for mode in ('dense','probe'):
        for name,limit in LIMITS.items():
            pilot(pub,source,limit,name,mode)
    for name in ('control','pilot'):
        near(name,pub)


def changes(a,b):
    rows = []
    check(a['intervals']==b['intervals'], 'different intervals')
    for i,(x,y) in enumerate(zip(a['trials'],b['trials'],strict=True)):
        if x!=y:
            rows.append([i,y])
    return rows


def restore(base,delta):
    rows = base['trials'].copy()
    prev = -1
    for i,v in delta:
        check(prev<i<len(rows) and rows[i]!=v, 'changed rows')
        rows[i] = v
        prev = i
    return visits(dict(base,trials=rows),True)


def report(records,archive):
    info = analyze(records)
    sparse = history()['keelson']
    baselines = dict(probe=sparse,dense=dense_base(),near=archive['control'])
    cases = {(i-99,p,bool(fixed),True,'c5',ref,d) for i,p,fixed,ref,d in clocks()}
    pilots = {}
    for name,tables in archive['changes'].items():
        output = pilots[name] = {}
        for mode,delta in tables.items():
            doc = baselines[mode]
            a,b = visits(doc,True),restore(doc,delta)
            check(len(a)==(8640 if mode=='probe' else 25600), 'grid length')
            if mode=='near':
                check(doc['intervals']==w.t.STEPS[96:98], '97/98 clock')
            result = w.differences(a,b)
            if mode!='near':
                result['recovered'] = sum(b[key]['ms']<a[key]['ms'] for key in cases)
            result['laterAt'] = dict(sorted(Counter(
                f"{doc['intervals'][key[0]][1]}/{key[-2]}={key[-1]}"
                for key in a if a[key]['ms']<b[key]['ms']).items()))
            output[mode] = result
    return dict(diagnostics=info,pilots=pilots,framesHash=receipt(records),trialsHash=receipt(archive))


def store(dest,key,obj):
    (dest/(key+'.json.gz')).write_bytes(gzip.compress(json.dumps(obj,separators=(',',':')).encode(),
                                                       compresslevel=6,mtime=0))


def seal(dest):
    dest.mkdir(parents=True,exist_ok=True)
    samples = packed({tag:read(WORK/(tag+'.json')) for tag in TAGS})
    store(dest,'samples',samples)
    control = read(WORK/'near/control/raw.json')
    baselines = dict(probe=history()['keelson'],dense=dense_base())
    pilots = {}
    for name in LIMITS:
        pilots[name] = {key:changes(base,read(WORK/name/key/'raw.json')) for key,base in baselines.items()}
    pilots['limit5']['near'] = changes(control,read(WORK/'near/pilot/raw.json'))
    evidence = dict(control=control,changes=pilots)
    store(dest,'trials',evidence)
    save(dest/'comparison.json',report(samples,evidence))
    verify(dest)


def verify(dest):
    result=report(gz(dest/'samples.json.gz'),gz(dest/'trials.json.gz'))
    check(result==read(dest/'comparison.json'), 'archive drift')
    for name,modes in result['pilots'].items():
        print(name,[(key,stats['earlier'],stats['later'],stats['after']) for key,stats in modes.items()])
    if (dest/'publication.json.gz').is_file():
        verify_release(dest)


def release(pub):
    capture('undertow',pub)
    k.WORK = w.WORK = WORK/'release'
    # Reuse the published visitors directly, without pilot source replacement.
    with k.ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(w.build,'after',pub),pool.submit(k.dense,'after',pub),
                pool.submit(near,'release',pub)]
        for job in jobs:
            job.result()


def official_path(key):
    folder = WORK/'release'
    if key=='primary':
        return folder/'after/raw.json'
    if key=='dense':
        return folder/'dense/after/probe.json'
    if key=='near':
        return WORK/'near/release/raw.json'
    return folder/'extra/after'/(key+'.json')


def earlier(key):
    if key=='probe':
        return history()['keelson']
    if key=='dense':
        return dense_base()
    if key=='regular':
        return gz(ARCH/'keelturn/traces/after.json.gz')
    suffix = '' if key=='primary' else '-'+key
    baseline = gz(w.HERE/('after'+suffix+'.json.gz'))
    old = gz(k.HERE/'changes.json.gz')
    rows = 'runs' if key=='vary' else 'trials'
    for i,row in old['delta'][suffix or '-loft']:
        baseline[rows][i] = row
    doc = dict(baseline,**old['builds']['after'])
    check(receipt(doc)==read(k.HERE/'comparison.json')['digests']['after'+suffix], 'Keelson '+key)
    return doc


def record_publication():
    actual = read(WORK/'undertow.json')
    release_id = {key:actual[key] for key in ('server','mapRevision')}
    hashes,updates = {},{}
    for key in ('primary','stress','vary','regular','probe','dense','near'):
        doc = read(official_path(key))
        check(all(doc[s]==v for s,v in release_id.items()), 'different native release')
        hashes[key] = receipt(doc)
        if key in ('primary','stress','vary'):
            field = 'runs' if key=='vary' else 'trials'
            old = earlier(key)[field]
            updates[key] = [[i,b] for i,(a,b) in enumerate(zip(old,doc[field],strict=True)) if a!=b]
    traces = [dict(spec=t['spec'],digest=receipt(t),elapsedMs=t['ms'],steps=len(t['frames']),
                   plan=t['plan'],contacts=t['frames'][-1]['contacts']) for t in actual['traces']]
    return dict(build=release_id,hashes=hashes,rows=updates,traces=traces)


def published(native,archive,samples):
    identity = native['build']
    old_id = history()['keelson']
    check(identity['server']!=old_id['server'] and identity['mapRevision']==old_id['mapRevision'],
          'published identity')
    metrics = {}
    sparse = None
    for key,digest in native['hashes'].items():
        base = archive['control'] if key=='near' else earlier(key)
        trial = key in ('probe','dense','near')
        candidate = dict(base,**identity)
        if key!='regular':
            field = 'runs' if key=='vary' else 'trials'
            indices = archive['changes']['limit5'][key] if trial else native['rows'][key]
            candidate[field] = base[field].copy()
            for i,row in indices:
                candidate[field][i] = row
        check(receipt(candidate)==digest, 'official results differ from '+key+' evidence')
        if key=='regular':
            stats = w.cap.b.regular([candidate])
        elif key=='vary':
            w.cap.clocks(candidate['runs'])
            check(candidate['runs']==base['runs'], 'historical variation changed')
            stats = dict(visits=3456,identical=3456)
        else:
            x,y = visits(base,trial),visits(candidate,trial)
            stats = w.differences(x,y)
            check(not stats['addedByVisit'] and not stats['later'], 'new contact or delay')
            if key=='probe':
                sparse = y
            if key=='near':
                check(all(entry['contacts']==y[k]['contacts'] for k,entry in x.items()),
                      '97/98 changed contacts')
        metrics[key] = stats
    exact,durations = Counter(),Counter()
    for row,sample in zip(native['traces'],samples,strict=True):
        spec = sample['spec']
        clock,p,fixed,ref,dt = spec
        case = sparse[clock-99,p,bool(fixed),True,'c5',ref,dt]
        check(spec==row['spec'] and row['contacts']==0 and [row['plan']]==case['plans']
              and row['steps']==case['tick']+1 and row['elapsedMs']==case['ms'], 'release sample')
        for tag in TAGS:
            exact[tag] += row['digest']==sample[tag]['digest']
            durations[tag] += row['elapsedMs']==sample[tag]['frames'][-1][2]
    check(durations=={'eyelet':52,'keelson':72}, 'release timing')
    return dict(build=identity,hashes=native['hashes'],controls=metrics,
                exactTraces=dict(exact),arrivalMatches=dict(durations))

def verify_release(dest):
    result = published(gz(dest/'publication.json.gz'),gz(dest/'trials.json.gz'),gz(dest/'samples.json.gz'))
    check(result==read(dest/'release.json'), 'publication drift')
    print('Release',result['build']['server'],result['arrivalMatches'])


def seal_release(dest):
    native = record_publication()
    result = published(native,gz(dest/'trials.json.gz'),gz(dest/'samples.json.gz'))
    store(dest,'publication',native)
    save(dest/'release.json',result)
    verify_release(dest)


if __name__=='__main__':
    cmd = sys.argv[1]
    if cmd in TAGS:
        capture(cmd,Path(sys.argv[2]).resolve(strict=True))
    elif cmd=='release':
        release(Path(sys.argv[2]).resolve(strict=True))
    elif cmd in ('seal-release','verify-release'):
        action = seal_release if cmd=='seal-release' else verify_release
        action(Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
    elif cmd=='test':
        test(Path(sys.argv[2]).resolve(strict=True),Path(sys.argv[3]).resolve(strict=True))
    elif cmd in ('seal','verify'):
        (seal if cmd=='seal' else verify)(Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
    else:
        raise ValueError(cmd)
