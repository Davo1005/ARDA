"""Private Salt Archive approach check. Compare one-step anticipation to Loomshade."""
from pathlib import Path
from argparse import ArgumentParser
import json
import os
import hashlib
import loomshade_salt as salt
from loomshade_salt import QA,ORDERS,bench,zipped,prior,spans
HERE=bench.ARCHIVE/'loomshade/brake'
RULES=('native','radius','ahead','urgent')


def build(pub,work,stress=False,extended=False):
    salt.build(pub,work,stress)
    source=(work/'Crossing.cs').read_text()
    if extended:
        source=bench.replace(source,'target=405;target<=425','target=398;target<=404')
    source=bench.replace(source,json.dumps(salt.RULES),json.dumps(RULES))
    source=bench.replace(source,'var phase=new Phase();','var phase=new Phase(); int scans=0; bool early=false;')
    source=bench.replace(source,'forecast=Threat(phase,a,b,rule,points);',
        '''forecast=Threat(phase,a,b,"radius",points);
                            if (forecast==null && (rule=="ahead" || rule=="urgent"))
                            {
                                forecast=Brake.Check(phase,a,b,world,points,rule=="urgent",ref scans);
                                early=forecast!=null;
                            }''')
    source=bench.replace(source,'phase.Decisions,phase.Probes,','phase.Decisions,phase.Probes,scans,early,')
    (work/'BrakeDriver.cs').write_bytes(source.encode())
    executable=bench.original.tw.build(work,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        work/'BrakeDriver.cs',QA/'loomshade_salt.cs',QA/'loomshade_brake.cs'])
    (work/'exe.txt').write_text(str(executable))


def capture(pub,work,mode):
    pub,work=pub.resolve(),work.resolve()
    stress=mode in ('stress','extended')
    if stress:
        work=work/mode
    if stress or mode=='all':
        build(pub,work,stress,mode=='extended')
    os.environ['LOOMSHADE_MODE']='focus' if stress else mode
    assert hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()==(work/'server.sha256').read_text()
    bench.original.run('dotnet',(work/'exe.txt').read_text(),pub,work/(mode+'.json'),'wide')


def pack(part):
    # Keep exact changes to either route or wall contact sequence. Repeated
    # prefixes use the previous replay only after validating all common keys.
    for row in part['rows']:
        first=row['results'][0]
        for r in row['results']:
            if r is not first:
                for k in ('bookings','plans','allyPlans','hits','allyHits','restore'):
                    if r[k]==first[k]:
                        del r[k]
            assert not r['tape'] and not r['decisions']
            probe=r.pop('samples')
            r['checks']=probe['endChecks']
            r['windows']=[[z[k] for k in ('step','elapsed','min','atMs','spans')] for z in probe['windows']]
    return part


def readings(values):
    return [dict(step=s,elapsed=e,min=d,atMs=t,spans=p) for s,e,d,t,p in values]


def evaluate(row,old,base):
    o=row['order']
    if old is not None:
        assert o==old['order'] and row['allyFirst']==old['allyFirst']
    out=dict(departure=o['startMs'],burst=o['burstMs'],ally=o['allySlot']+1)
    if 'target' in row:
        out.update(target=row['target'],change=row['change'])
        if old is not None:
            assert (row['target'],row['change'])==(old['target'],old['change'])
    first=row['results'][0]
    out.update(hits=len(first['hits']),allyHits=len(first['allyHits']))
    prefix=base['probes'][0]['windows'] if base else readings(first['windows'])
    for typ,r in zip(RULES,row['results'],strict=True):
        assert typ==r['rule'] and not r['decisions']
        if old is not None and typ in ('native','radius'):
            ref=old['results'][0 if typ=='native' else -1]
            assert all(r[k]==v for k,v in ref.items()),(typ,o)
        if r['brake']:
            assert r['brake']<r['resume'] and r['checks']==r['steps']-r['brake']+1
            windows=[q for q in prefix if q['step']<r['brake']]+readings(r['windows'])
        else:
            assert not r['early'] and not r['resume']
            assert all(first[k]==r[k] for k in ('steps','thirds','minGap','end','allyDone'))
            windows=prefix
        windows=[q for q in windows if q['elapsed']>=8400]
        intervals=spans(windows)
        minimum=min([r['minGap']]+[q['min'] for q in windows])
        assert (minimum<.9)==bool(intervals)
        out[typ]=dict(brake=r['brake'],resume=r['resume'],early=r['early'],forecast=r['forecast'],
                      minimum=minimum,postMs=sum(b-a for a,b in intervals),spans=intervals,
                      arrival=r['thirds']/3,calls=r['calls'],scans=r['scans'],probes=r['probes'],
                      newPlans=int(any(k in r for k in ('bookings','plans','allyPlans')) and typ!='native'),
                      changedHits=int(any(k in r for k in ('hits','allyHits')) and typ!='native'))
    return out


def summary(rows):
    result=prior.totals(rows,RULES)
    for rule in RULES[2:]:
        pairs=[(r['radius'],r[rule]) for r in rows]
        values=[v['arrival']-old['arrival'] for old,v in pairs]
        result[rule].update(scans=sum(v['scans'] for old,v in pairs),
                  releaseChecks=sum(v['probes'] for old,v in pairs),
                  earlyTriggers=sum(v['early'] for old,v in pairs),
                  additional=sum(bool(v['brake']) and not old['brake'] for old,v in pairs),
                  skipped=sum(bool(old['brake']) and not v['brake'] for old,v in pairs),
                  changedPlans=sum(v['newPlans'] for old,v in pairs),
                  changedHits=sum(v['changedHits'] for old,v in pairs),
                  laterVsRadius=sum(d>0 for d in values),earlierVsRadius=sum(d<0 for d in values),
                  totalVsRadiusMs=sum(values),maxDelayVsRadiusMs=max(values),minDelayVsRadiusMs=min(values),
                  longerVsRadius=sum(v['postMs']>old['postMs']+1e-7 for old,v in pairs),
                  closerNearVsRadius=sum(v['minimum']<min(.9,old['minimum']-1e-7) for old,v in pairs))
        row=result[rule]
        assert row['additional']==row['skipped']==0
        assert row['changedPlans']==row['changedHits']==0
        assert row['longerVsRadius']==row['closerNearVsRadius']==0
        assert row['applied']==row['cleared']
    return result


def analyze(data,extra,stress,extended):
    previous=[bench.load(salt.HERE/(name+'.json.gz')) for name in ('schedules','extra','stress')]
    out=dict(server=data['server'],mapRevision=data['mapRevision'])
    assert previous[0]['server']==data['server']
    assert all(d['mapRevision']==data['mapRevision'] for d in [extra,stress,extended,*previous])
    sources=prior.previous.archive()
    for i,name in enumerate(ORDERS):
        hist=prior.previous.references(sources,name)
        def collect(part,old=None,refs=None):
            entries=part['rows'][i::2]
            control=old['rows'][i::2] if old else [None]*len(entries)
            original=[r[0] for r in refs] if refs else [None]*len(entries)
            assert all(r['allyFirst']==bool(i) for r in entries)
            return [evaluate(r,t,b) for r,t,b in zip(entries,control,original,strict=True)]
        controls=collect(data,previous[0],hist)
        fine=collect(extra,previous[1])
        cases=collect(stress,previous[2])
        more=collect(extended)
        assert [len(a)for a in (controls,fine,cases,more)]==[2735,1505,252,84]
        assert [(z['departure'],z['target'],z['change']) for z in more]==[
            (d,s,h) for d in (2628,2734,2750) for s in range(398,405) for h in (1,33,75,100)]
        original=[r for r in cases if r['radius']['brake'] and r['radius']['postMs']]
        assert len(original)==6 and all(not z[k]['postMs'] for z in original for k in RULES[2:])
        focus,=(z for z in original if z['target']==409 and z['change']==100)
        assert [focus[k]['brake'] for k in RULES]==[0,410,404,406]
        simultaneous=[z for z in controls if z['departure']==2800]
        assert len(simultaneous)==25
        out[name]=dict(controls=summary(controls),simultaneous=summary(simultaneous),extra=summary(fine),
                       stress=summary(cases),extended=summary(more),focus=focus,
                       previousMisses=[[z['target'],z['change'],*[z[k]['minimum'] for k in RULES]] for z in original],
                       tightest=min(fine,key=lambda v:v['ahead']['minimum']),
                       weakestActive=min((z for z in cases+more if z['urgent']['brake']),
                                         key=lambda v:v['urgent']['minimum']))
    return out


FILES=('schedules','extra','stress','extended')


def seal(work,out):
    out.mkdir(exist_ok=True,parents=True)
    inputs=[pack(bench.load(work/p)) for p in ('all.json','edge.json','stress/stress.json','extended/extended.json')]
    inputs[0]['server']=(work/'server.sha256').read_text()
    assert all((work/k/'server.sha256').read_text()==inputs[0]['server'] for k in FILES[2:])
    report=analyze(*inputs)
    for name,obj in zip(FILES,inputs,strict=True):
        zipped(out/(name+'.json.gz'),obj)
    (out/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('capture','seal','verify'))
    p.add_argument('paths',type=Path,nargs='*')
    p.add_argument('--out',type=Path,default=HERE)
    args=p.parse_args()
    if not __debug__:
        p.error('Enable assertions')
    if args.action=='capture':
        for mode in ('stress','all','edge','extended'):
            capture(*args.paths,mode)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    else:
        report=analyze(*(bench.load(args.out/(name+'.json.gz')) for name in FILES))
        assert report==bench.load(args.out/'comparison.json')
        print('Verified early braking on 2,735 controls, 1,505 A6 departures and 252 + 84 perturbations per order.')
