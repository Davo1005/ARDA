"""Private paired warning and release trial against Boundleaf."""
import json
import hashlib
import os
from pathlib import Path
from argparse import ArgumentParser
import boundleaf_salt as b

a,d,q,bench,QA=b.a,b.d,b.q,b.bench,b.QA
HERE=bench.ARCHIVE/'stitchrail/salt'
RULES=('reserve','entry','release','both')
TAGS=(*b.TAGS,'dense')


def build(pub,work,initial=True):
    pub,work=pub.resolve(),work.resolve()
    if initial:
        b.build(pub,work)
    s=(work/'Long.cs').read_text()
    def swap(x,y):
        nonlocal s
        s=bench.replace(s,x,y)
    swap('BOUNDLEAF_MODE','STITCHRAIL_MODE')
    swap(json.dumps(b.RULES),json.dumps(RULES))
    swap('if (mode!="all")','if (mode!="all" && mode!="residual")')
    swap('bool extra=mode=="all"', '''if (mode=="residual" && (o.StartMs!=1400 || o.Slot!=0 || o.AllySlot!=5 ||
                o.BurstMs.Length!=0 || o.Group!="traffic" || o.Team!="amber")) continue;
            bool extra=mode=="residual" || mode=="all"''')
    swap('bool focus=mode=="focus"','bool focus=mode=="residual" || mode=="focus"')
    swap('i>=322 && i<=346','i>=310 && i<=375')
    swap('bool jitter=mode=="jitter"', 'bool dense=mode=="dense"; bool jitter=dense || mode=="jitter"')
    swap('int[][] templates=marker?', 'int[][] templates=dense?'+json.dumps(b.PAIRS)+':marker?')
    swap('jitter?326:', 'dense?325:jitter?326:')
    swap('jitter?335:', 'dense?328:jitter?335:')
    (work/'Second.cs').write_bytes(s.encode())
    warning=bench.replace((QA/'boundleaf_salt.cs').read_text(),
         '(rule=="reserve"?diameter+.06:diameter)', '(SecondPass.Early(rule)?diameter+.12:diameter+.06)')
    (work/'Warning.cs').write_bytes(warning.encode())
    hold=bench.replace((work/'Corner.cs').read_text(),'ExitTest.Hold("clear",','SecondPass.Hold(rule,')
    (work/'Hold.cs').write_bytes(hold.encode())
    exe=bench.original.tw.build(work,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        work/'Second.cs',QA/'loomshade_salt.cs',work/'Half.cs',work/'Hold.cs',QA/'quilltip_salt.cs',
        QA/'quilltip_salt_start.cs',QA/'nightpost_salt.cs',QA/'airwave_salt.cs',work/'Warning.cs',QA/'stitchrail_salt.cs'])
    (work/'stitchrail.txt').write_text(str(exe))


def capture(pub,work,modes):
    pub,work=pub.resolve(),work.resolve()
    assert (work/'server.sha256').read_text()==hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    for mode in modes:
        os.environ['STITCHRAIL_MODE']=mode
        bench.original.run('dotnet',(work/'stitchrail.txt').read_text(),pub,work/(mode+'.json'),'wide')

def matched(pub,work):
    # Only for the fixed 60 Hz departure. Compensate the earlier brake by
    # 50 ms so strategies can be compared at identical release instants.
    pub,work=pub.resolve(),work.resolve()
    sub=work/'matched'
    sub.mkdir(exist_ok=True)
    source=bench.replace((QA/'stitchrail_salt.cs').read_text(),
        'if (rule!="release" && rule!="both") return false;',
        'int bound=rule switch {"entry"=>1950, "release"=>2100, "both"=>2250, _=>1800};')
    source=bench.replace(source,'elapsed<2250','elapsed<bound')
    (sub/'Diagnostic.cs').write_bytes(source.encode())
    exe=bench.original.tw.build(sub,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        work/'Second.cs',QA/'loomshade_salt.cs',work/'Half.cs',work/'Hold.cs',QA/'quilltip_salt.cs',
        QA/'quilltip_salt_start.cs',QA/'nightpost_salt.cs',QA/'airwave_salt.cs',work/'Warning.cs',sub/'Diagnostic.cs'])
    os.environ['STITCHRAIL_MODE']='residual'
    bench.original.run('dotnet',exe,pub,work/'matched.json','wide')


def source(airwave,previous,tag):
    if tag=='dense':
        batch=a.read(b.HERE,tag)['rows']
    else:
        packet=previous['sweeps'][tag]
        batch=b.reconstruct(packet,b.source(airwave,tag))
    for row in batch:
        ref=row['results'][-1]
        assert ref['rule']=='reserve'
        ref.pop('log',None)
        row['results']=[dict(ref,rule=name) for name in RULES]
    return batch


def interval(rows):
    closest=min(rows,key=lambda w:w['min'])
    periods=q.spans(rows)
    return dict(step=closest['step'],atMs=closest['elapsed']/3+closest['atMs'],
                minimum=closest['min'],periods=periods,durationMs=sum(y-x for x,y in periods))


def detail(raw):
    left,right=raw['rows']
    assert left['results']==right['results'] and left['order']['startMs']==1400
    old=a.read(b.HERE,'residual')['rows']
    assert all(r['results'][0]==prior['results'][-1] for r,prior in zip(raw['rows'],old,strict=True))
    profile=q.profile(left)
    for t in left['results']:
        info=profile[t['rule']]
        start,finish=info['command'][0],info['release'][0]
        windows=t['samples']['windows']
        info['whileBraking']=interval([w for w in windows if start<=w['step']<finish])
        info['afterRelease']=interval([w for w in windows if w['step']>=finish])
        info['delayMs']=info['allyArrivalMs']-profile['reserve']['allyArrivalMs']
        assert info['spans']==info['whileBraking']['periods']+info['afterRelease']['periods']
        assert all(t[k]==left['results'][0][k] for k in ('plans','allyPlans','hits','allyHits','bookings','thirds'))
    assert [len(z['spans']) for z in profile.values()]==[2,1,1,0]
    assert profile['reserve']['afterRelease']['step']==368 and profile['reserve']['release'][0]==352
    assert profile['reserve']['whileBraking']==profile['release']['whileBraking']
    assert profile['entry']['whileBraking']['durationMs']==profile['release']['afterRelease']['durationMs']==0
    assert profile['both']['minimum']>.9
    warnings=[b.decision(z) for z in left['results'][0]['log'] if 313<=z['step']<=316]
    return dict(outcomes=profile,warnings=warnings)


def stats(rows):
    info=d.stats(rows)
    for j,k in enumerate(RULES):
        pairs=[(row['results'][0],row['results'][j]) for row in rows]
        result=info[k]
        result['duringPause']=sum(z['held'] and 392<=z['follower']['brake']<=414 for before,z in pairs)
        result['laterA1']=sum(z['thirds']>before['thirds'] for before,z in pairs)
        result['totalDelayMs']=sum((z['finish']-before['finish'])/3 for before,z in pairs if z['finish'] and before['finish'])
        if result['misses']:
            result['examples']=b.failed(rows,j)
    return info


def evaluate(tag,rows,report):
    for i,name in enumerate(q.ORDERS):
        visits=rows[i::2]
        assert all(r['allyFirst']==bool(i) for r in visits)
        for row in visits:
            assert [r['rule'] for r in row['results']]==list(RULES)
            if tag=='marker':
                assert all(r['tape']==row['results'][0]['tape'] for r in row['results'][1:])
            else:
                for r in row['results']:
                    assert r['gap']==min(r['minGap'],r['sample'][3] if r['sample'] else float('inf'))
                    assert r['withinMs']==sum(y-x for x,y in r['spans'])
                    if tag=='idle':
                        assert r['still']>=17
        report[name][tag]=stats(visits)
        if tag=='all':
            row=next(r for r in visits if r['order']['group']=='traffic' and r['order']['slot']==0 and
                r['order']['startMs']==1400 and r['order']['allySlot']==5 and not r['order']['burstMs'])
            for r in row['results']:
                ref=report['focus']['outcomes'][r['rule']]
                assert ref['minimum']==r['gap'] and ref['arrivalMs']==r['thirds']/3 and ref['allyArrivalMs']==r['finish']/3
        if tag=='pairs':
            for ms in (2640,2750):
                report[name][str(ms)]=stats([r for r in visits if r['order']['startMs']==ms])


def same_release(raw):
    left,right=raw['rows']
    assert left['results']==right['results']
    info=q.profile(left)
    assert [z['command'][0] for z in info.values()]==[316,313,316,313]
    assert [z['release'][0] for z in info.values()]==[352,352,358,358]
    for trial in left['results']:
        assert all(trial[k]==left['results'][0][k] for k in ('plans','allyPlans','hits','allyHits','bookings','thirds'))
        key=trial['rule']
        when=info[key]['release'][0]
        windows=trial['samples']['windows']
        info[key]['whileBraking']=interval([w for w in windows if info[key]['command'][0]<=w['step']<when])
        info[key]['afterRelease']=interval([w for w in windows if w['step']>=when])
    return info


def analyze(archive,residual,diagnostic,work=None):
    previous=a.read(b.HERE,'replay')
    airwave=a.read(a.HERE,'replay')
    assert previous['mapRevision']==archive['mapRevision']==residual['mapRevision']==airwave['mapRevision']
    report=dict(server=archive['server'],mapRevision=archive['mapRevision'],
                focus=detail(residual),sameRelease=same_release(diagnostic),**{name:{} for name in q.ORDERS})
    for tag in TAGS:
        base=source(airwave,previous,tag)
        if work is not None:
            current=b.prep(bench.load(work/(tag+'.json')),tag)
            assert current['mapRevision']==archive['mapRevision']
            rows=current['rows']
            archive['sweeps'][tag]=b.compact(rows,base)
        else:
            rows=b.reconstruct(archive['sweeps'][tag],base)
        evaluate(tag,rows,report)
    for name in q.ORDERS:
        paired=[report[name][tag] for tag in ('stress','grid','jitter','dense')]
        assert sum(s['count'] for s in paired)==1202
        assert sum(report[name][k]['count'] for k in TAGS)==7191
        report[name]['paired']={rule:{k:sum(s[rule][k] for s in paired)
            for k in ('active','misses','noBrakeClose','delayed','earlier','laterA1','walls','plans','reservations')}
            for rule in RULES}
    return report


def seal(work,out):
    out.mkdir(parents=True,exist_ok=True)
    residual=bench.load(work/'residual.json')
    focus=bench.load(work/'focus.json')
    for row in focus['rows']:
        for r in row['results']:
            del r['log'],r['samples'],r['tape']
    data=dict(mapRevision=focus['mapRevision'],server=(work/'server.sha256').read_text(),sweeps={})
    diagnostic=bench.load(work/'matched.json')
    report=analyze(data,residual,diagnostic,work)
    for key,group in zip(('replay','focus','residual','matched'),(data,focus,residual,diagnostic)):
        q.zipped(out/(key+'.json.gz'),group)
    a.write(out/'comparison.json',report)


def rotation(out):
    labels=dict(zip(RULES,d.RULES))
    def view(data):
        return dict(data,rows=[dict(row,results=[dict(r,rule=labels[r['rule']]) for r in row['results']])
                              for row in data['rows']])
    inputs=[a.read(out,k) for k in ('timing','profile','focus')]
    report=d.rotation(*(view(data) for data in inputs))
    for k in ('all','case1700'):
        report[k]={key:report[k][labels[key]] for key in RULES}
    return report


def timing(pub,work,out):
    out.mkdir(exist_ok=True,parents=True)
    capture(pub,work,['timing','profile'])
    for mode in ('timing','profile'):
        q.zipped(out/(mode+'.json.gz'),bench.load(work/(mode+'.json')))
    measurements=rotation(out)
    a.write(out/'cost.json',measurements)
    assert measurements==bench.load(out/'cost.json')
    print(measurements['all'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','timing','verify'))
    parser.add_argument('paths',type=Path,nargs='*')
    parser.add_argument('--out',type=Path,default=HERE)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        build(*args.paths)
        capture(*args.paths,['residual','focus',*TAGS])
        matched(*args.paths)
    elif args.action=='timing':
        timing(*args.paths,args.out)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    else:
        assert analyze(a.read(args.out,'replay'),a.read(args.out,'residual'),a.read(args.out,'matched'))==bench.load(args.out/'comparison.json')
        assert rotation(args.out)==bench.load(args.out/'cost.json')
        print('Verified both passages, 7,191 visits per order and matched timing.')
