"""Private 1,400 ms burst comparison, controlling the warning and release clocks."""
import os
import json
import hashlib
from pathlib import Path
from argparse import ArgumentParser
import stitchrail_salt as s
import stitchrail_salt_limited as prior

b,a,d,q,QA,bench=s.b,s.a,s.d,s.q,s.QA,s.bench
HERE=bench.ARCHIVE/'crestmail/salt'
RULES=('reserve','limited','cross','wait')
TAGS=s.TAGS


def build(pub,work,initial=True):
    pub,work=pub.resolve(),work.resolve()
    if initial:
        s.build(pub,work)
    base=(work/'Second.cs').read_text()
    def swap(old,new):
        nonlocal base
        base=bench.replace(base,old,new)
    swap('STITCHRAIL_MODE','CRESTMAIL_MODE')
    swap(json.dumps(s.RULES),json.dumps(RULES))
    swap('mode=="edge"?2500:1600','mode=="edge"?2500:1400')
    swap('mode=="edge"?301:1201','mode=="edge"?301:1401')
    swap('StartMs=ms,Group="fine"','StartMs=ms,Group=ms==1400?"traffic":"fine"')
    swap('1629 or 1700 when focus || timing=>0,','1700 when focus || timing=>0,')
    swap('2734=>1,2750=>1,2800=>0','2734 when !focus && !timing=>1,2750=>1,2800=>0')
    swap('if (!extra && key!=o.BurstMs.FirstOrDefault()) continue;',
         '''bool narrow=(focus || timing) && o.StartMs==1400;
            if (!extra && !narrow && key!=o.BurstMs.FirstOrDefault()) continue;''')
    swap('int[][] templates=dense?', 'int[][] templates=narrow?[[0,0]]:(o.StartMs==2800 && (focus || timing))?[[75,100]]:dense?')
    swap('int first=extra?0:', 'int first=extra || narrow?0:')
    swap('i>=310 && i<=375','i>=290 && i<=380')
    base=base[:base.index('                        bool observe=')]+'''
                        bool observe=!timing && (focus || follower.Advanced || follower.Turn);
'''+base[base.index('                        samples.Ceiling='):]
    (work/'Burst.cs').write_bytes(base.encode())
    policy=bench.replace((work/'Hold.cs').read_text(),'private double ux,uz;',
        'private double ux,uz; public bool Advanced {get;private set;} public bool Turn {get;private set;}')
    policy=bench.replace(policy,'SlowTurn.Warn(rule,a,b,shared,world,ref ux,ref uz)',
        '''SlowTurn.Warn("reserve",a,b,shared,world,ref ux,ref uz) ||
            (rule!="reserve" && (Advanced=SlowTurn.Warn("entry",a,b,shared,world,ref ux,ref uz))) ||
            ((rule=="cross" || rule=="wait") && (Turn=Direction.Crossing(a,b,shared,world,ref ux,ref uz)))''')
    policy=bench.replace(policy,'SecondPass.Hold(rule,elapsed-Start,offset,along);',
        '''SecondPass.Hold("reserve",elapsed-Start,offset,along) ||
                    ((Advanced || Turn) && elapsed-Start<(Turn && rule=="wait"?2250:1950)
                     && offset<2*Arena.PlayerRadius+.06);''')
    (work/'Select.cs').write_bytes(policy.encode())
    exe=compile_driver(pub,work,work,work/'Burst.cs',work/'Select.cs')
    (work/'crestmail.txt').write_text(str(exe))


def compile_driver(pub,work,folder,source,policy,observer=None):
    return bench.original.tw.build(folder,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',observer or work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        source,QA/'loomshade_salt.cs',work/'Half.cs',policy,QA/'quilltip_salt.cs',
        QA/'quilltip_salt_start.cs',QA/'nightpost_salt.cs',QA/'airwave_salt.cs',work/'Warning.cs',
        QA/'stitchrail_salt.cs',QA/'crestmail_salt.cs'])


def capture(pub,work,modes):
    pub,work=pub.resolve(),work.resolve()
    assert (work/'server.sha256').read_text()==hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    for mode in modes:
        os.environ['CRESTMAIL_MODE']=mode
        bench.original.run('dotnet',(work/'crestmail.txt').read_text(),pub,work/(mode+'.json'),'wide')


DIAGNOSTICS=('step','elapsed','earlier','longer','combined')


def diagnostic(pub,work):
    """Fixed interventions. Preserve steering ticks while splitting at a command boundary."""
    pub,work=pub.resolve(),work.resolve()
    sub=work/'clock'
    sub.mkdir(exist_ok=True)
    src=bench.replace((work/'Burst.cs').read_text(),json.dumps(RULES),json.dumps(DIAGNOSTICS))
    src=bench.replace(src,'o.BurstMs.Length!=0 || ','')
    src=bench.replace(src,'var samples=new Separation();','var samples=new Separation(); int command=0,released=0;')
    src=bench.replace(src,'bookings,tape,log,samples,follower,','bookings,tape,log,samples,command,released,follower,')
    src=src[:src.index('                        if (watch && rule!="native" && brake==0')]+"""
                        int count=a.WallContactSequence, allyCount=b.WallContactSequence;
                        int startHold=(rule=="earlier" || rule=="combined"?5150:5200)*3;
                        int stopHold=(rule=="longer" || rule=="combined"?5950:5850)*3;
                        int consumed=0;
                        while (consumed<dt)
                        {
                            int t=elapsed+consumed,part=dt-consumed;
                            bool hold=rule=="step"?i>=313 && i<352:t>=startHold && t<stopHold;
                            if (rule!="step")
                            {
                                if (t<startHold) part=Math.Min(part,startHold-t);
                                else if (t<stopHold) part=Math.Min(part,stopHold-t);
                            }
                            if (hold && command==0) command=t;
                            if (!hold && command!=0 && released==0) released=t;
                            var input=Separation.Wish(b);
                            if (hold) b.SetInput(0,0,b.Yaw);
                            samples.Ceiling=1.9;
                            samples.Observe(a,b,world,i,t,part,false);
                            a.Move(part/3000d,world);
                            b.Move(part/3000d,world);
                            samples.Confirm(a,b);
                            if (hold) b.SetInput(input.f,input.r,b.Yaw);
                            consumed+=part;
                        }
"""+src[src.index('                        if (!a.Grounded'):]
    (sub/'Clock.cs').write_bytes(src.encode())
    sample=bench.replace((work/'Separation.cs').read_text(),'    private State endA, endB;',
      '    internal static (double f,double r) Wish(Player p)=>(Forward(p),Strafe(p)); private State endA,endB;')
    (sub/'Observe.cs').write_bytes(sample.encode())
    exe=compile_driver(pub,work,sub,sub/'Clock.cs',work/'Select.cs',sub/'Observe.cs')
    os.environ['CRESTMAIL_MODE']='residual'
    bench.original.run('dotnet',exe,pub,work/'clock.json','wide')


def residual(pub,work):
    pub,work=pub.resolve(),work.resolve()
    sub=work/'remaining'
    sub.mkdir(exist_ok=True)
    src=bench.replace((work/'Burst.cs').read_text(),'o.StartMs!=1400','o.StartMs!=1300')
    (sub/'Remaining.cs').write_bytes(src.encode())
    exe=compile_driver(pub,work,sub,sub/'Remaining.cs',work/'Select.cs')
    os.environ['CRESTMAIL_MODE']='residual'
    bench.original.run('dotnet',exe,pub,work/'remaining.json','wide')

NAMES=('steady','shortFirst','longFirst','uneven','reversed')


def case(row):
    result={}
    for item in row['results']:
        m=d.near(item)
        name=item['rule']
        if name in RULES:
            f=item['follower']
            journal=f['journal']
            command=f['start']/3 if journal else None
            release=journal[-1][1] if journal else None
            steps=[f['brake'],f['resume']]
        else:
            command=item['command']/3
            release=item['released']/3
            steps=[]
        windows=item['samples']['windows']
        pivot=release if release else 5850
        before=[w for w in windows if w['elapsed']/3<pivot]
        after=[w for w in windows if w['elapsed']/3>=pivot]
        result[name]=dict(commandMs=command,releaseMs=release,steps=steps,
            a1Ms=item['thirds']/3,a6Ms=item['finish']/3,minimum=m['gap'],at=m['closest'],
            intervals=q.spans(windows),first=s.interval(before) if before else None,
            second=s.interval(after) if after else None)
    return result


def timeline(focus,clock,remaining):
    result={}
    for i,name in enumerate(NAMES):
        row,other=focus['rows'][i*2:i*2+2]
        fixed,alt=clock['rows'][i*2:i*2+2]
        assert row['results']==other['results'] and fixed['results']==alt['results']
        assert row['order']==fixed['order'] and row['order']['startMs']==1400
        runs=case(row)
        stamps=case(fixed)
        assert stamps['elapsed']['commandMs']==5200 and stamps['elapsed']['releaseMs']==5850
        assert all(z['minimum']>.9 for z in [runs['wait'],stamps['earlier'],stamps['combined']])
        assert all(z['a1Ms']==runs['limited']['a1Ms'] for z in [*runs.values(),*stamps.values()])
        for r in row['results']+fixed['results']:
            assert all(r[k]==row['results'][0][k] for k in ('plans','allyPlans','bookings','hits','allyHits'))
        result[name]=dict(burst=row['order']['burstMs'],rules=runs,forced=stamps)
        if name=='uneven':
            r=runs['limited']
            assert r['steps']==[303,342] and (r['first']['step'],r['second']['step'])==(317,358)
            assert runs['wait']['steps']==[301,346]
            result[name]['readings']=[b.decision(z) for z in row['results'][1]['log'] if 300<=z['step']<=303]
            result[name]['endOfBurstMs']=2800+sum(row['order']['burstMs'])
    assert result['steady']['rules']['wait']['steps']==[313,352]
    left,right=remaining['rows']
    assert case(left)==case(right) and left['order']['startMs']==1300
    result['remaining']=case(left)
    return result


def stable(z):
    return [z[k] for k in d.STABLE]


def compact(rows):
    # The three variants use unchanged movement until an earlier warning.
    # Log the full endpoint digest and retain changed visits with samples.
    changes=[]
    checks=[]
    for i,row in enumerate(rows):
        for j,z in enumerate(row['results']):
            flag=z['follower'].pop('advanced') or False
            turn=z['follower'].pop('turn')
            assert not (flag and turn)
            checks.append(stable(z))
            if flag or turn:
                assert j!=0 and z['follower']['brake']
                z.update(d.near(z))
                z['spans']=q.spans(z['samples']['windows'])
                del z['log'],z['samples']
                changes.append([i,j,z])
    return dict(digest=a.digest(checks),keys=a.digest([d.key(r) for r in rows]),changes=changes)


def restore(rows,packet,limited):
    assert a.digest([d.key(r) for r in rows])==packet['keys']
    for row in rows:
        ref=row['results'][0]
        row['results']=[dict(ref,rule=rule) for rule in RULES]
    for index,j,value in packet['changes']:
        assert j and value['rule']==RULES[j]
        rows[index]['results'][j]=value
    assert a.digest([stable(z) for row in rows for z in row['results']])==packet['digest']
    assert prior.key_stats([row['results'][1] for row in rows])==limited['digest']
    return rows


def summaries(rows):
    group=dict(count=len(rows))
    for j,key in enumerate(RULES):
        group[key]=d.stats([dict(row,results=[row['results'][1],row['results'][j]]) for row in rows])[key]
        if group[key]['misses']:
            group[key]['examples']=b.failed(rows,j)
        group[key]['paused']=sum(bool(z['held']) and 392<=z['follower']['brake']<=414
                                for z in (r['results'][j] for r in rows))
    return group


def analyze(replay,focus,clock,remaining,work=None):
    air=a.read(a.HERE,'replay')
    previous=a.read(b.HERE,'replay')
    limited=a.read(s.HERE,'limited')
    assert replay['mapRevision']==focus['mapRevision']==clock['mapRevision']==previous['mapRevision']
    report=dict(server=replay['server'],mapRevision=focus['mapRevision'],
                focus=timeline(focus,clock,remaining),**{k:{} for k in q.ORDERS})
    for tag in TAGS:
        if work:
            raw=bench.load(work/(tag+'.json'))
            assert raw['mapRevision']==focus['mapRevision']
            replay['sweeps'][tag]=compact(raw['rows'])
        rows=restore(s.source(air,previous,tag),replay['sweeps'][tag],limited[tag])
        for i,name in enumerate(q.ORDERS):
            visits=rows[i::2]
            assert all(r['allyFirst']==bool(i) for r in visits)
            report[name][tag]=summaries(visits)
            if tag in ('stress','grid','jitter','dense','marker'):
                assert not replay['sweeps'][tag]['changes']
            if tag=='all':
                for row in [*focus['rows'][i:10:2],remaining['rows'][i]]:
                    ref=next(r for r in visits if r['order']==row['order'])
                    for base,detail in zip(ref['results'],row['results'],strict=True):
                        for k in ('thirds','finish','plans','allyPlans','hits','allyHits','bookings','minGap'):
                            assert base[k]==detail[k]
                        assert base['follower']['brake']==detail['follower']['brake']
    for name in q.ORDERS:
        assert sum(report[name][tag]['count'] for tag in TAGS)==7191
    return report


def seal(work,out):
    out.mkdir(exist_ok=True,parents=True)
    focus,clock,remaining=(bench.load(work/(n+'.json')) for n in ('focus','clock','remaining'))
    for r in focus['rows'][10:]:
        for z in r['results']:
            del z['samples'],z['log'],z['tape']
    replay=dict(mapRevision=focus['mapRevision'],server=(work/'server.sha256').read_text(),sweeps={})
    report=analyze(replay,focus,clock,remaining,work)
    for n,z in zip(('replay','focus','clock','remaining'),(replay,focus,clock,remaining)):
        q.zipped(out/(n+'.json.gz'),z)
    a.write(out/'comparison.json',report)


def rotation(out):
    labels=dict(zip(RULES,d.RULES))
    def view(data):
        return dict(data,rows=[dict(r,results=[dict(z,rule=labels[z['rule']]) for z in r['results']])
                     for r in data['rows']])
    sets=[a.read(out,k) for k in ('timing','profile','focus')]
    result=d.rotation(*(view(data) for data in sets))
    for name in ('all','case1700'):
        result[name]={k:result[name][labels[k]] for k in RULES}
    from statistics import median
    for index,name in enumerate(NAMES):
        burst=sets[-1]['rows'][2*index]['order']['burstMs']
        obs={rule:[[],[]] for rule in RULES}
        for i,group in enumerate(sets[:2]):
            rows=[r for r in group['rows'] if r['order']['startMs']==1400 and r['order']['burstMs']==burst]
            assert len(rows)==48
            for row in rows[8:]:
                for z in row['results']:
                    obs[z['rule']][i].append(z['ticks']*1e6/group['frequency'] if i else z['span']/10)
        result[name]={k:dict(tripUs=median(t),checksUs=median(c),n=len(t)) for k,(t,c) in obs.items()}
    return result


def timing(pub,work,out):
    capture(pub,work,['timing','profile'])
    for n in ('timing','profile'):
        q.zipped(out/(n+'.json.gz'),bench.load(work/(n+'.json')))
    report=rotation(out)
    a.write(out/'cost.json',report)
    print(report['all'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('capture','seal','timing','verify'))
    p.add_argument('paths',type=Path,nargs='*')
    p.add_argument('--out',type=Path,default=HERE)
    args=p.parse_args()
    if not __debug__:
        p.error('Enable assertions')
    if args.action=='capture':
        build(*args.paths)
        capture(*args.paths,['focus',*TAGS])
        diagnostic(*args.paths)
        residual(*args.paths)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    elif args.action=='timing':
        timing(*args.paths,args.out)
    else:
        assert analyze(*(a.read(args.out,k) for k in ('replay','focus','clock','remaining')))==bench.load(args.out/'comparison.json')
        assert rotation(args.out)==bench.load(args.out/'cost.json')
        print('Verified all five clock comparisons, both orders, 7,191 controls each and pinned timing.')
