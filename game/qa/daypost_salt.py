"""Private 1,300 ms warning and release tests for an approaching slow leader."""
import os
import json
import hashlib
from pathlib import Path
from argparse import ArgumentParser
import crestmail_salt as c
from crestmail_salt import a,b,d,q,s,QA,bench

HERE=bench.ARCHIVE/'daypost/salt'
RULES=('wait','edge','brake','hold')
TAGS=s.TAGS


def build(pub,work,initial=True):
    pub,work=pub.resolve(),work.resolve()
    if initial:
        c.build(pub,work)
    base=(work/'Burst.cs').read_text()
    def swap(old,new):
        nonlocal base
        base=bench.replace(base,old,new)
    swap('CRESTMAIL_MODE','DAYPOST_MODE')
    swap(json.dumps(c.RULES),json.dumps(RULES))
    swap('mode=="edge"?2500:1400','mode=="edge"?2500:mode=="near"?1280:1300')
    swap('mode=="edge"?301:1401','mode=="edge"?301:mode=="near"?41:1501')
    swap('Group=ms==1400?', 'Group=ms is 1300 or 1400?')
    swap('bool extra=mode=="residual"', 'bool extra=mode=="near" || mode=="residual"')
    swap('bool narrow=(focus || timing) && o.StartMs==1400;',
         '''bool narrow=(focus || timing) && (o.StartMs==1400 || (o.StartMs==1300 && o.BurstMs.Length==0));
            if ((focus || timing) && o.StartMs==2800) continue;''')
    swap('focus || follower.Advanced || follower.Turn','focus || follower.Ahead || mode=="near"')
    (work/'Day.cs').write_bytes(base.encode())
    policy=bench.replace((work/'Select.cs').read_text(),'private double ux,uz;',
        'private double ux,uz; public bool Ahead {get;private set;}')
    policy=bench.replace(policy,'((rule=="cross" || rule=="wait") && (Turn=Direction.Crossing(a,b,shared,world,ref ux,ref uz)))',
        '''(Turn=Direction.Crossing(a,b,shared,world,ref ux,ref uz)) ||
            (rule!="wait" && (Ahead=Headway.Warn(rule,a,b,shared,world,ref ux,ref uz)))''')
    policy=bench.replace(policy,'((Advanced || Turn) && elapsed-Start<(Turn && rule=="wait"?2250:1950)',
        '((Advanced || Turn || Ahead) && elapsed-Start<(Ahead?(rule=="hold"?2400:2250):Turn?2250:1950)')
    (work/'DayCheck.cs').write_bytes(policy.encode())
    exe=compile_driver(pub,work,work,work/'Day.cs',work/'DayCheck.cs')
    (work/'daypost.txt').write_text(str(exe))


def compile_driver(pub,work,folder,source,policy,observer=None):
    return bench.original.tw.build(folder,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',observer or work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        source,QA/'loomshade_salt.cs',work/'Half.cs',policy,QA/'quilltip_salt.cs',
        QA/'quilltip_salt_start.cs',QA/'nightpost_salt.cs',QA/'airwave_salt.cs',work/'Warning.cs',
        QA/'stitchrail_salt.cs',QA/'crestmail_salt.cs',QA/'daypost_salt.cs'])


def capture(pub,work,modes):
    pub,work=pub.resolve(),work.resolve()
    assert (work/'server.sha256').read_text()==hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    for mode in modes:
        os.environ['DAYPOST_MODE']=mode
        bench.original.run('dotnet',(work/'daypost.txt').read_text(),pub,work/(mode+'.json'),'wide')


SUPPLEMENT=('wait','hold','cap850')


def release(pub,work):
    """Test an extra 50 ms with identical steering and warning in the immediate neighborhood."""
    pub,work=pub.resolve(),work.resolve()
    root=work/'release'
    root.mkdir(exist_ok=True)
    source=bench.replace((work/'Day.cs').read_text(),json.dumps(RULES),json.dumps(SUPPLEMENT))
    source=bench.replace(source,'mode=="near"?1280','mode=="near"?1100')
    source=bench.replace(source,'mode=="near"?41','mode=="near"?301')
    source=bench.replace(source,'Group=ms is 1300 or 1400?', 'Group=ms%100==0?')
    source=bench.replace(source,'bool extra=mode=="near"', '''if ((o.StartMs<1280 || o.StartMs>1320) && o.StartMs%10!=0) continue;
            bool extra=mode=="near"''')
    policy=bench.replace((work/'DayCheck.cs').read_text(),'rule=="hold"?2400:2250',
                         'rule=="hold"?2400:rule=="cap850"?2550:2250')
    (root/'Spread.cs').write_bytes(source.encode())
    (root/'Cap.cs').write_bytes(policy.encode())
    exe=compile_driver(pub,work,root,root/'Spread.cs',root/'Cap.cs')
    os.environ['DAYPOST_MODE']='near'
    bench.original.run('dotnet',exe,pub,work/'release.json','wide')


NAMES=('case1300','steady','shortFirst','longFirst','uneven','reversed')


def case(row):
    result={}
    for item in row['results']:
        m=d.near(item)
        name=item['rule']
        f=item['follower']
        journal=f['journal']
        assert name in RULES and journal
        command=f['start']/3
        release=journal[-1][1]
        steps=[f['brake'],f['resume']]
        windows=item['samples']['windows']
        pivot=release
        before=[w for w in windows if w['elapsed']/3<pivot]
        after=[w for w in windows if w['elapsed']/3>=pivot]
        result[name]=dict(commandMs=command,releaseMs=release,steps=steps,
            a1Ms=item['thirds']/3,a6Ms=item['finish']/3,minimum=m['gap'],at=m['closest'],
            intervals=q.spans(windows),first=s.interval(before) if before else None,
            second=s.interval(after) if after else None)
    return result


def timeline(focus):
    result={}
    historical=a.read(c.HERE,'remaining')['rows']+a.read(c.HERE,'focus')['rows'][:10]
    for i,name in enumerate(NAMES):
        left,right=focus['rows'][2*i:2*i+2]
        if i:
            for j,row in enumerate((left,right)):
                original=historical[2*i+j]['results'][-1]
                for z in row['results']:
                    # Restore identical 1,400 ms traces from Crestmail, after
                    # checking every logged position, prediction and window.
                    for field in ('samples','tape','log'):
                        assert z[field+'Digest']==a.digest(original[field])
                        z[field]=original[field]
        assert case(left)==case(right)
        assert all(v['tape']==z['tape'] for v,z in zip(left['results'],right['results'],strict=True))
        assert left['order']['startMs']==(1300 if i==0 else 1400)
        assert not left['allyFirst'] and right['allyFirst']
        runs=case(left)
        for j,row in enumerate((left,right)):
            before=historical[2*i+j]
            assert before['order']==row['order']
            assert c.case(before)['wait']==runs['wait']
            for z in row['results']:
                assert all(z[key]==before['results'][-1][key] for key in
                           ('thirds','plans','allyPlans','hits','allyHits','bookings'))
                assert z['steps']==z['samples']['endChecks']==len(z['tape'])-1
        if i:
            assert all(v==runs['wait'] and v['minimum']>.9 for v in runs.values())
        result[name]=dict(burst=left['order']['burstMs'],rules=runs)
    assert result['steady']['rules']['wait']['steps']==[313,352]
    tests=result['case1300']['rules']
    assert tests['wait']['steps']==[310,355] and tests['wait']['first']['step']==327
    assert tests['edge']['steps']==[309,354] and tests['edge']['a6Ms']==tests['wait']['a6Ms']
    assert all(tests[k][p]['minimum']>.9 for k in RULES[1:] for p in ('first','second'))
    result['readings']=[b.decision(z) for z in focus['rows'][0]['results'][0]['log'] if 307<=z['step']<=310]
    return result


def compact(rows):
    changes=[]
    checks=[]
    for i,row in enumerate(rows):
        for j,z in enumerate(row['results']):
            flag=z['follower'].pop('ahead')
            z['follower'].pop('turn')
            z['follower'].pop('advanced')
            checks.append(c.stable(z))
            if flag:
                assert j and z['follower']['brake']
                z.update(d.near(z))
                z['spans']=q.spans(z['samples']['windows'])
                del z['log'],z['samples']
                changes.append([i,j,z])
    return dict(digest=a.digest(checks),keys=a.digest([d.key(r) for r in rows]),changes=changes)


def restore(rows,packet):
    assert a.digest([d.key(r) for r in rows])==packet['keys']
    for row in rows:
        ref=row['results'][-1]
        assert ref['rule']=='wait'
        row['results']=[dict(ref,rule=k) for k in RULES]
    for i,j,z in packet['changes']:
        assert j and z['rule']==RULES[j]
        rows[i]['results'][j]=z
    assert a.digest([c.stable(z) for row in rows for z in row['results']])==packet['digest']
    return rows


def supplement(near,spread):
    assert near['mapRevision']==spread['mapRevision']
    expected=sorted(set(range(1100,1401,10))|set(range(1280,1321)))
    times=[n for n in expected for _ in range(5)]
    result={}
    for i,name in enumerate(q.ORDERS):
        trips=spread['rows'][i::2]
        assert [r['order']['startMs'] for r in trips]==times
        assert all(r['allyFirst']==bool(i) for r in trips)
        inside=[r for r in trips if 1280<=r['order']['startMs']<=1320]
        for current,old in zip(inside,near['rows'][i::2],strict=True):
            assert d.key(current)==d.key(old)
            assert current['results'][:2]==[old['results'][0],old['results'][-1]]
        for row in trips:
            base,test,more=row['results']
            assert [r['rule'] for r in row['results']]==list(SUPPLEMENT)
            assert test['follower']['brake']==more['follower']['brake']
            assert all(z['steps']==z['checks'] for z in row['results'])
        def effects(rows):
            counts=d.stats(rows)
            for j,policy in enumerate(SUPPLEMENT):
                delays=[(r['results'][j]['finish']-r['results'][0]['finish'])/3
                        for r in rows if r['results'][0]['gap']>=.9]
                counts[policy].update(clearAtStart=len(delays),delayedClear=sum(x>0 for x in delays),
                                      latestClearMs=max(delays))
            return counts
        result[name]=dict(wide=effects(trips),matched=effects(inside))
        wide=result[name]['wide']['cap850']
        tight=result[name]['matched']['cap850']
        assert wide['misses']==1 and wide['worst']['start']==1170 and wide['noBrakeClose']==33
        assert tight['misses']==tight['noBrakeClose']==0 and tight['overlapsCleared']==160
    return result


def analyze(replay,focus,near,spread,work=None):
    air=a.read(a.HERE,'replay')
    previous=a.read(b.HERE,'replay')
    limited=a.read(s.HERE,'limited')
    crest=a.read(c.HERE,'replay')
    assert replay['mapRevision']==focus['mapRevision']==near['mapRevision']==crest['mapRevision']
    report=dict(server=replay['server'],mapRevision=focus['mapRevision'],
                focus=timeline(focus),release=supplement(near,spread),**{k:{} for k in q.ORDERS})
    assert len(near['rows'])==410
    for tag in (*TAGS,'near'):
        if tag=='near':
            rows=near['rows']
        else:
            if work:
                raw=bench.load(work/(tag+'.json'))
                assert raw['mapRevision']==focus['mapRevision']
                replay['sweeps'][tag]=compact(raw['rows'])
            history=c.restore(s.source(air,previous,tag),crest['sweeps'][tag],limited[tag])
            rows=restore(history,replay['sweeps'][tag])
        for i,name in enumerate(q.ORDERS):
            visits=rows[i::2]
            assert all(r['allyFirst']==bool(i) for r in visits)
            report[name][tag]=d.stats(visits)
            if tag=='near':
                assert [r['order']['startMs'] for r in visits]==[v for v in range(1280,1321) for _ in range(5)]
            if tag not in ('all','near'):
                assert not replay['sweeps'][tag]['changes']
            if tag in ('all','near'):
                for k in RULES:
                    scores=report[name][tag][k]
                    assert not any(scores[key] for key in ('plans','reservations','walls','leaderChanges','overlapsAdded'))
            if tag=='all':
                assert len(replay['sweeps'][tag]['changes'])==60
                assert all(rows[n]['order']['startMs'] in (1200,1300)
                           for n,j,value in replay['sweeps'][tag]['changes'])
                for row in focus['rows'][i:12:2]:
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
    focus=bench.load(work/'focus.json')
    near=d.pack(bench.load(work/'near.json'),'early')
    for r in focus['rows'][2:12]:
        for z in r['results']:
            for field in ('samples','tape','log'):
                z[field+'Digest']=a.digest(z.pop(field))
    for r in focus['rows'][12:]:
        for z in r['results']:
            del z['samples'],z['log'],z['tape']
    spread=d.pack(bench.load(work/'release.json'),'early')
    replay=dict(mapRevision=focus['mapRevision'],server=(work/'server.sha256').read_text(),sweeps={})
    report=analyze(replay,focus,near,spread,work)
    for r in focus['rows'][2:12]:
        for z in r['results']:
            del z['samples'],z['log'],z['tape']
    for n,z in zip(('replay','focus','near','release'),(replay,focus,near,spread)):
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
            rows=[r for r in group['rows'] if r['order']['startMs']==(1300 if index==0 else 1400) and r['order']['burstMs']==burst]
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
        capture(*args.paths,['focus','near',*TAGS])
        release(*args.paths)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    elif args.action=='timing':
        timing(*args.paths,args.out)
    else:
        assert analyze(*(a.read(args.out,k) for k in ('replay','focus','near','release')))==bench.load(args.out/'comparison.json')
        assert rotation(args.out)==bench.load(args.out/'cost.json')
        print('Verified six clocks and 335 departures including 205 matched cases, both orders, 7,191 controls each and pinned timing.')
