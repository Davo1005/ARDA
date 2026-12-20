"""Fairlead. Recheck Quay controls and the 95–100 ms approach to wall 40."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

import undertow_quay as u
from undertow_quay import k,w,QA,ARCH,read,save,check,gz,receipt,visits,run,store

WORK = QA.parents[1]/'.local-check/fairlead-sweep'
HERE = ARCH/'fairlead/sweep'
PHASES = ('before','after')
DENSE = dict(dense=99,near=97,extra=95)
MODES = ('primary','stress','vary','regular','probe',*DENSE)


def extended(root,pub,key):
    start = DENSE[key]
    folder = root/key
    folder.mkdir(parents=True,exist_ok=True)
    project = folder/'Visit.csproj'
    spec = (QA/'wheeltrack_checks.csproj').read_text().replace('wheeltrack_checks.cs','Visit.cs')
    visitor = k.dense_driver()
    for i in (99,100):
        visitor = visitor.replace('[3,'+str(i)+',36,100,5,43,2,56]',
                                  '[3,'+str(i+start-99)+',36,100,5,43,2,56]')
    (folder/'Visit.cs').write_text(visitor,encoding='utf8')
    project.write_text(spec)
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj','-o',folder/'bin',
        f'-p:GameDir={pub}','-v:q')
    w.extra(folder,pub,'probe')


def capture(phase,pub):
    root = WORK/phase
    k.WORK = w.WORK = root/'core'
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(w.build,phase,pub)]
        jobs.extend(pool.submit(extended,root,pub,key) for key in ('extra','near','dense'))
        for job in jobs:
            job.result()


def path(phase,key):
    root = WORK/phase
    if key in DENSE:
        return root/key/'probe.json'
    if key=='primary':
        return root/'core'/phase/'raw.json'
    return root/'core/extra'/phase/(key+'.json')


def reference(key):
    release = gz(u.HERE/'publication.json.gz')
    if key in ('near','dense','probe'):
        trial = gz(u.HERE/'trials.json.gz')
        base = trial['control'] if key=='near' else u.earlier(key)
        rows = trial['changes']['limit5'][key]
    else:
        base = u.earlier(key)
        rows = release['rows'].get(key,[])
    field = 'runs' if key=='vary' else 'trials'
    if key!='regular':
        for i,row in rows:
            base[field][i] = row
    base = dict(base,**release['build'])
    check(receipt(base)==release['hashes'][key], 'Undertow reference '+key)
    return base


def coverage(doc,mode,primary,probes):
    start = DENSE[mode]
    check(doc['intervals']==w.t.STEPS[start-1:start+1], 'dense intervals')
    rows = visits(doc,True)
    from itertools import product
    check(rows.keys()==set(product(range(2),range(8),[False,True],[True],['c5'],
                                   k.REFERENCES,k.DURATIONS)), 'dense coverage')
    unchanged = 0
    shared = 0
    for key,row in rows.items():
        i,p,facing,east,seat,ref,dt = key
        ordinary = primary[start-1+i,p,facing,east,seat]
        check(row['plans']==ordinary['plans'], 'replanned probe')
        if dt==doc['intervals'][i][ref%8]:
            check(row==dict(ordinary,schedule=i,reference=ref,replacement=dt), 'no-op replacement')
            unchanged += 1
        if mode=='dense' and key in probes:
            check(row==probes[key], 'C5 cross-check')
            shared += 1
    check(unchanged==256 and shared==(1920 if mode=='dense' else 0), 'repeated controls')
    return rows


def groups(a,b,start):
    ranges = {}
    for key,x in a.items():
        y = b[key]
        if not x['contacts'] and not y['contacts'] and x['ms']==y['ms']:
            continue
        clock,p,facing,_,_,ref,dt = key
        k0 = (start+clock,ref)
        ranges.setdefault(k0,[]).append((x,y))
    answer = []
    for (interval,ref),rows in sorted(ranges.items()):
        record = dict(second=interval,reference=ref,visits=len(rows))
        for tag,idx in zip(PHASES,(0,1)):
            touched = [r[idx]for r in rows if r[idx]['contacts']]
            record[tag] = dict(contacts=w.cap.b.counts(touched),
                               phases=sorted({r['phase']for r in touched}),
                               replacements=sorted({r['replacement']for r in touched}),
                               updates=sorted({h['tick']+r['phase'] for r in touched for h in r['contacts']}))
        delta = Counter(y['ms']-x['ms']for x,y in rows)
        answer.append(dict(record,durationsMs={str(d):n for d,n in sorted(delta.items())}))
    return answer


def compare(a,b):
    result = w.differences(a,b)
    touched = [key for key,x in a.items() if x['contacts']]
    changes = Counter(b[key]['ms']-a[key]['ms'] for key in touched)
    check(not (result['later'] or result['addedByVisit']), 'delay or new wall contact')
    contact_only = sum(a[key]['contacts']!=b[key]['contacts'] and
                       dict(a[key],contacts=b[key]['contacts'])==b[key] for key in touched)
    return dict(result,touched=len(touched),cleared=sum(not b[key]['contacts'] for key in touched),
                contactsOnly=contact_only,
                maxDistanceChangeM=max(abs(x['miss']-b[key]['miss']) for key,x in a.items()),
                contactClocks={str(i):n for i,n in sorted(changes.items())},
                sameEvents=sum(a[key]['contacts']==b[key]['contacts']for key in touched))


def old_losses(probes):
    early = {name:visits(doc,True) for name,doc in u.history().items()}
    old = early['eyelet']
    rows = {key:probes['before'][key]for key in old if early['keelson'][key]['ms']>old[key]['ms']}
    recovered = {key for key,r in rows.items() if r['ms']==old[key]['ms']}
    check(len(rows)==124 and len(recovered)==52, 'prior 124 losses')
    status = {}
    for phase in PHASES:
        table = probes[phase]
        status[phase] = dict(equal=sum(table[key]['ms']==old[key]['ms']for key in rows),
                             faster=sum(table[key]['ms']<old[key]['ms']for key in rows),
                             slower=sum(table[key]['ms']>old[key]['ms']for key in rows),
                             preserved=sum(table[key]['ms']<=old[key]['ms']for key in recovered),
                             sameResult=sum(table[key]==rows[key]for key in recovered))
    check(status['after']['preserved']==52, 'lost Undertow recovery')
    return status


def report(data):
    identities = {}
    digests = {}
    primary,probes,variations = {},{},{}
    historical = gz(w.CAP)
    for phase in PHASES:
        docs = data[phase]
        identity = {key:docs['primary'][key] for key in ('server','mapRevision')}
        check(all(all(doc[key]==val for key,val in identity.items()) for doc in docs.values()),
              'mixed builds')
        identities[phase] = identity
        digests[phase] = {key:receipt(doc) for key,doc in docs.items()}
        primary[phase],probes[phase] = w.grid(dict(((phase if key=='primary' else phase+'-'+key),doc)
                                                   for key,doc in docs.items()),phase)
        w.cap.clocks(docs['vary']['runs'])
        variations[phase] = w.cap.b.variations(docs['vary'],docs['stress'],historical)
    prior = read(u.HERE/'release.json')
    check(identities['before']==prior['build'] and
          all(digests['before'][key]==value for key,value in prior['hashes'].items()), 'Undertow publication')
    paired = lambda key: [data[p][key] for p in PHASES]
    clock = w.t.compare(*paired('primary'))
    jitter = w.cap.k.jitter(*paired('stress'))
    main = compare(*(visits(doc) for doc in paired('stress')))
    check(not (main['before'] or main['after']), 'main contacts')
    vary = w.cap.summarize_variations(*variations.values())
    check(not (vary['later'] or vary['original'] or vary['candidate']), 'historical regression')
    regular = w.cap.b.regular(paired('regular'))
    sweep = compare(*primary.values())
    sparse = compare(*probes.values())
    check(not (sweep['after'] or sparse['after']), 'primary or probe contact')
    results = {}
    for key,start in DENSE.items():
        grids = {p:coverage(data[p][key],key,primary[p],probes[p]) for p in PHASES}
        a,b = grids.values()
        stats = compare(a,b)
        expected = {'near':520,'extra':336,'dense':0}[key]
        check(stats['touched']==expected and sum(stats['before'].values())==expected,
              'baseline collision groups')
        axes = {p:k.wall_evidence(rows) for p,rows in grids.items()}
        by_interval = {}
        for i in range(2):
            by_interval[str(start+i)] = compare(*(
                {q:row for q,row in rows.items() if q[0]==i} for rows in grids.values()))
        results[key] = dict(**stats,axes=axes,intervals=by_interval,groups=groups(a,b,start))
    return dict(builds=identities,digests=digests,clock=clock,primary=sweep,main=main,jitter=jitter,
                fixed=regular,bluewake=receipt(historical),variations=vary,probe=sparse,
                priorLosses=old_losses(probes),**results)


def load_recording():
    return {p:{key:read(path(p,key)) for key in MODES} for p in PHASES}


def show(result):
    for key in ('primary','main','probe',*DENSE):
        q = result[key]
        print(key,q['visits'],'earlier',q['earlier'],'same time',q['equal'],'later',q['later'],
              'contacts',q['before'],q['after'],'same result',q['sameResult'])
    print('Historical',result['variations']['earlier'],result['variations']['later'],
          'prior delays',result['priorLosses'])


def seal(dest):
    docs = load_recording()
    result = report(docs)
    changes = {}
    for mode in MODES:
        before,after = [docs[phase][mode] for phase in PHASES]
        if mode=='regular':
            check(dict(before,**result['builds']['after'])==after,'fixed controls')
            continue
        field = 'runs' if mode=='vary' else 'trials'
        check(dict(before,**result['builds']['after'],**{field:after[field]})==after,'schema')
        changes[mode] = [[i,b] for i,(a,b) in enumerate(zip(before[field],after[field],strict=True))
                         if a!=b]
    dest.mkdir(exist_ok=True,parents=True)
    store(dest,'before-extra',docs['before']['extra'])
    store(dest,'changes',dict(builds=result['builds'],rows=changes))
    save(dest/'comparison.json',result)
    del docs,changes,before,after
    verify(dest)


def verify(dest):
    archive = gz(dest/'changes.json.gz')
    docs = {phase:{} for phase in PHASES}
    for key in MODES:
        before = gz(dest/'before-extra.json.gz') if key=='extra' else reference(key)
        after = dict(before,**archive['builds']['after'])
        if key!='regular':
            field = 'runs' if key=='vary' else 'trials'
            after[field] = before[field].copy()
            last = -1
            for i,row in archive['rows'][key]:
                check(last<i<len(after[field]) and before[field][i]!=row, 'invalid replacement')
                after[field][i] = row
                last = i
        docs['before'][key] = before
        docs['after'][key] = after
    result = report(docs)
    check(result==read(dest/'comparison.json') and result['builds']==archive['builds'], 'archive drift')
    show(result)


def baseline():
    for mode in MODES:
        fresh = read(path('before',mode))
        if mode!='extra':
            check(fresh==reference(mode), 'different native baseline '+mode)
        print('Undertow',mode,receipt(fresh))


if __name__=='__main__':
    op = sys.argv[1]
    if op in PHASES:
        capture(op,Path(sys.argv[2]).resolve(strict=True))
    elif op=='baseline':
        baseline()
    elif op=='compare':
        show(report(load_recording()))
    elif op in ('seal','verify'):
        (seal if op=='seal' else verify)(Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
    else:
        raise ValueError(op)
