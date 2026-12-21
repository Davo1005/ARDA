"""Private Salt Archive release by leader progress, with a separate entry comparison."""
import os
import hashlib
import json
from pathlib import Path
from argparse import ArgumentParser
import daypost_salt as m
from daypost_salt import a,b,c,d,q,s,QA,bench,TAGS

HERE=bench.ARCHIVE/'brineglass/salt'
RULES=('wait','cap850','progress','entry')


def build(pub,work,initial=True):
    pub,work=pub.resolve(),work.resolve()
    if initial:
        m.build(pub,work)
    src=(work/'Day.cs').read_text()
    def swap(old,new):
        nonlocal src
        src=bench.replace(src,old,new)
    swap('DAYPOST_MODE','BRINEGLASS_MODE')
    swap(json.dumps(m.RULES),json.dumps(RULES))
    swap('mode=="near"?1280:1300','1100')
    swap('mode=="near"?41:1501','mode=="near"?301:1701')
    swap('Group=ms is 1300 or 1400?', 'Group=(ms is 1300 or 1400 || ((mode=="near" || mode=="focus" || timing) && ms%100==0))?')
    swap('bool extra=mode=="near"', '''if (mode=="near" && (o.StartMs<1280 || o.StartMs>1320) && o.StartMs%10!=0) continue;
            bool extra=mode=="near"''')
    swap('o.StartMs==1300 && o.BurstMs.Length==0',
         'o.StartMs is 1100 or 1170 or 1200 or 1300 or 1320 && o.BurstMs.Length==0')
    swap('if ((focus || timing) && o.StartMs==2800)', 'if ((focus || timing) && o.StartMs>1700)')
    swap('i>=290','i>=270')
    (work/'Progress.cs').write_bytes(src.encode())
    policy=bench.replace((work/'DayCheck.cs').read_text(),
        'Headway.Warn(rule,a,b,shared,world,ref ux,ref uz)',
        '''Headway.Warn(rule,a,b,shared,world,ref ux,ref uz) ||
            (rule=="entry" && Passage.Entry(a,b,shared,world,ref ux,ref uz))''')
    policy=bench.replace(policy,
        'elapsed-Start<(Ahead?(rule=="hold"?2400:2250):Turn?2250:1950)',
        '''(Ahead && rule!="cap850" ? Passage.Hold(a,b,shared,elapsed-Start)
                       : elapsed-Start<(Ahead?2550:Turn?2250:1950))''')
    (work/'Policy.cs').write_bytes(policy.encode())
    folder=work/'final'
    folder.mkdir(exist_ok=True)
    exe=compile_driver(pub,work,folder,work/'Progress.cs',work/'Policy.cs')
    (work/'brineglass.txt').write_text(str(exe))


def compile_driver(pub,work,folder,source,policy,observer=None):
    return bench.original.tw.build(folder,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',observer or work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        source,QA/'loomshade_salt.cs',work/'Half.cs',policy,QA/'quilltip_salt.cs',
        QA/'quilltip_salt_start.cs',QA/'nightpost_salt.cs',QA/'airwave_salt.cs',work/'Warning.cs',
        QA/'stitchrail_salt.cs',QA/'crestmail_salt.cs',QA/'daypost_salt.cs',QA/'brineglass_salt.cs'])


def capture(pub,work,modes):
    pub,work=pub.resolve(),work.resolve()
    assert (work/'server.sha256').read_text()==hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    for mode in modes:
        os.environ['BRINEGLASS_MODE']=mode
        bench.original.run('dotnet',(work/'brineglass.txt').read_text(),pub,work/(mode+'.json'),'wide')


def missing(pub,work):
    pub,work=pub.resolve(),work.resolve()
    sub=work/'missing'
    sub.mkdir(exist_ok=True)
    src=bench.replace((work/'Progress.cs').read_text(),json.dumps(RULES),'["entry"]')
    src=bench.replace(src,'bool narrow=',"""if (o.StartMs is not (1130 or 1140 or 1150 or 1160) ||
                o.BurstMs.Length!=0) continue;
            bool narrow=""")
    src=bench.replace(src,'o.StartMs is 1100 or 1170 or 1200 or 1300 or 1320','o.StartMs>=1100')
    (sub/'Missing.cs').write_bytes(src.encode())
    exe=compile_driver(pub,work,sub,sub/'Missing.cs',work/'Policy.cs')
    os.environ['BRINEGLASS_MODE']='focus'
    bench.original.run('dotnet',exe,pub,work/'missing.json','wide')


NAMES=('entry1100','release1170','case1200','case1300','case1320','steady','shortFirst','longFirst','uneven','reversed')


def focus_report(focus,near):
    from math import hypot
    report={}
    for i,name in enumerate(NAMES):
        first,second=focus['rows'][i*2:i*2+2]
        assert first['order']==second['order'] and not first['allyFirst'] and second['allyFirst']
        for row in (first,second):
            base=next(r for r in near['rows'] if row['order']==r['order'] and row['allyFirst']==r['allyFirst'])
            for actual,visit in zip(row['results'],base['results'],strict=True):
                assert all(actual[k]==visit[k] for k in d.STABLE if k!='follower')
                assert all(actual['follower'][k]==v for k,v in visit['follower'].items() if k!='journal')
                if i<2:
                    assert d.near(actual)['gap']==visit['gap']
                    assert actual['steps']==actual['samples']['endChecks']==len(actual['tape'])-1
        def details(row):
            paired=next(r for r in near['rows'] if row['order']==r['order'] and row['allyFirst']==r['allyFirst'])
            return {z['rule']:dict(brake=z['follower']['brake'],release=z['follower']['resume'],
                      a1Ms=z['thirds']/3,a6Ms=z['finish']/3,closest=z['closest'],gap=z['gap'],
                      withinMs=z['withinMs']) for z in paired['results']}
        report[name]=dict(rules=details(first),burst=first['order']['burstMs'])
        assert details(first)==details(second)
        if i>=5:
            assert all(z==report[name]['rules']['wait'] for z in report[name]['rules'].values())
    assert report['steady']['rules']['wait']['brake']==313 and report['steady']['rules']['wait']['release']==352
    case=report['release1170']['rules']
    assert case['cap850']['closest']==371 and case['progress']['release']==353
    assert case['progress']['gap']>.9>case['cap850']['gap']
    run=focus['rows'][2]['results'][2]
    read=next(b.decision(r) for r in run['log'] if r['step']==301)
    cell=read['current']
    approach=[]
    for step in (351,352,353):
        _,ms,ax,az,bx,bz=run['tape'][step-1][:6]
        dx=cell['sharedX']-bx
        dz=cell['sharedZ']-bz
        remaining=((cell['sharedX']-ax)*dx+(cell['sharedZ']-az)*dz)/hypot(dx,dz)
        approach.append(dict(step=step,elapsedMs=ms,remaining=remaining))
    assert approach[1]['remaining']>focus['arrivalRadius']>=approach[2]['remaining']
    report['release1170'].update(bearing=approach,warning=read)
    entry=report['entry1100']
    assert entry['rules']['cap850']['closest']==307 and entry['rules']['entry']['brake']==295
    entry['readings']=[b.decision(e) for e in focus['rows'][0]['results'][1]['log'] if 294<=e['step']<=297]
    return report


def compare(rows):
    result=d.stats(rows)
    clear=[r['results'] for r in rows if r['results'][0]['gap']>=.9]
    delayed=[r for r in clear if r[1]['finish']>r[0]['finish']]
    noWarning=[r['results'] for r in rows if r['results'][1]['gap']<.9
               and not r['results'][1]['follower']['brake']]
    for j,name in enumerate(RULES):
        diff=[(r[j]['finish']-r[0]['finish'])/3 for r in delayed]
        prior=[(r['results'][j]['finish']-r['results'][1]['finish'])/3 for r in rows]
        result[name].update(alreadyClear=len(clear),previouslyDelayed=len(delayed),
            delayedClear=sum(r[j]['finish']>r[0]['finish'] for r in clear),
            earlierOfDelayed=sum(t<0 for t in diff),latestOfDelayed=max(diff),
            latestVsCap=max(prior),earliestVsCap=min(prior),
            extraEntries=len(noWarning),entriesCleared=sum(v[j]['gap']>=.9 for v in noWarning))
    return result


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


def analyze(replay,focus,near,work=None):
    historical=a.read(m.HERE,'release')
    assert replay['mapRevision']==focus['mapRevision']==near['mapRevision']==historical['mapRevision']
    for row,original in zip(near['rows'],historical['rows'],strict=True):
        assert d.key(row)==d.key(original)
        assert row['results'][:2]==[original['results'][0],original['results'][2]]
        assert all(z['steps']==z['checks'] for z in row['results'])
    report=dict(server=replay['server'],mapRevision=focus['mapRevision'],
                focus=focus_report(focus,near),**{k:{} for k in q.ORDERS})
    for i,key in enumerate(q.ORDERS):
        wide=near['rows'][i::2]
        matched=[r for r in wide if 1280<=r['order']['startMs']<=1320]
        assert len(wide)==335 and len(matched)==205
        for group,rows in (('wide',wide),('matched',matched)):
            measures=compare(rows)
            report[key][group]=measures
            for policy in RULES[2:]:
                stats=measures[policy]
                assert not any(stats[k] for k in ('overlapsAdded','misses','reservations','walls','leaderChanges','delayedClear'))
                if group=='matched':
                    assert stats['noBrakeClose']==stats['plans']==0
        assert report[key]['wide']['progress']['noBrakeClose']==33
        assert report[key]['wide']['progress']['plans']==0
        assert report[key]['wide']['entry']['entriesCleared']==29
        assert report[key]['wide']['progress']['earlierOfDelayed']==38
        changes=[]
        misses=[]
        for row in wide:
            base,old,progress,entry=row['results']
            assert base['plans']==entry['plans']
            order=row['order']
            if entry['allyPlans']!=base['allyPlans']:
                assert entry['allyPlans'][:-1]==base['allyPlans']
                changes.append(dict(start=order['startMs'],burst=order['burstMs'],
                                    original=base['allyPlans'],trial=entry['allyPlans']))
            if entry['gap']<.9:
                misses.append(dict(start=order['startMs'],burst=order['burstMs'],step=entry['closest'],
                                   gap=entry['gap'],durationMs=entry['withinMs']))
        assert [z['start'] for z in misses]==[1130,1140,1150,1160]
        assert len(changes)==10
        report[key].update(remaining=misses,replans=changes)
    air=a.read(a.HERE,'replay')
    previous=a.read(b.HERE,'replay')
    limited=a.read(s.HERE,'limited')
    crest=a.read(c.HERE,'replay')
    for tag in TAGS:
        if work:
            raw=bench.load(work/(tag+'.json'))
            assert raw['mapRevision']==focus['mapRevision']
            replay['sweeps'][tag]=m.compact(raw['rows'])
        history=c.restore(s.source(air,previous,tag),crest['sweeps'][tag],limited[tag])
        rows=restore(history,replay['sweeps'][tag])
        for i,name in enumerate(q.ORDERS):
            visits=rows[i::2]
            assert all(r['allyFirst']==bool(i) for r in visits)
            report[name][tag]=d.stats(visits)
            edits=replay['sweeps'][tag]['changes']
            if tag!='all':
                assert not edits
            else:
                for arm in (1,2,3):
                    starts=sorted(rows[n]['order']['startMs'] for n,j,z in edits if j==arm and n%2==i)
                    assert starts==([1100]*5 if arm==3 else [])+[1200]*5+[1300]*5
                    values=report[name][tag][RULES[arm]]
                    assert not any(values[k] for k in ('overlapsAdded','reservations','walls','leaderChanges'))
                    assert values['plans']==(3 if arm==3 else 0)
                for visit in near['rows'][i::2]:
                    if visit['order']['startMs']%100:
                        continue
                    ref=next(r for r in visits if r['order']==visit['order'])
                    for base,detail in zip(ref['results'],visit['results'],strict=True):
                        for k in ('thirds','finish','plans','allyPlans','hits','allyHits','bookings','minGap'):
                            assert base[k]==detail[k]
    for name in q.ORDERS:
        assert sum(report[name][tag]['count'] for tag in TAGS)==7191
    return report


def entry_detail(details,near):
    report=[]
    for i,row in enumerate(details['rows']):
        start=row['order']['startMs']
        assert start==[1130,1140,1150,1160][i//2] and row['allyFirst']==bool(i%2)
        old=next(r for r in near['rows'] if r['order']==row['order'] and r['allyFirst']==row['allyFirst'])
        visit=old['results'][3]
        z=row['results'][0]
        assert visit['gap']<.9 and all(z[k]==visit[k] for k in d.STABLE)
        assert z['sample']==visit['sample']
        if i%2==0:
            report.append(dict(ms=start,closest=z['sample'],readings=[b.decision(j) for j in z['log']]))
        else:
            assert details['rows'][i-1]['results'][0]['log']==z['log']
    assert len(report)==4
    return report


def extra(work,out):
    data=bench.load(work/'missing.json')
    for row in data['rows']:
        z=row['results'][0]
        z['sample']=[min(z['samples']['windows'],key=lambda x:x['min'])[k]
                     for k in ('step','elapsed','atMs','min')]
        del z['tape'],z['samples']
        z['log']=[j for j in z['log'] if 297<=j['step']<=302]
    q.zipped(out/'missing.json.gz',data)
    a.write(out/'entry.json',entry_detail(data,a.read(out,'near')))


def seal(work,out):
    out.mkdir(exist_ok=True,parents=True)
    focus=bench.load(work/'focus.json')
    near=d.pack(bench.load(work/'near.json'),'early')
    for r in focus['rows'][4:]:
        for z in r['results']:
            del z['samples'],z['log'],z['tape']
    replay=dict(mapRevision=focus['mapRevision'],server=(work/'server.sha256').read_text(),sweeps={})
    report=analyze(replay,focus,near,work)
    for n,z in zip(('replay','focus','near'),(replay,focus,near)):
        q.zipped(out/(n+'.json.gz'),z)
    a.write(out/'comparison.json',report)
    extra(work,out)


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
            rows=[r for r in group['rows'] if r['order']['startMs']==sets[-1]['rows'][2*index]['order']['startMs'] and r['order']['burstMs']==burst]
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
        missing(*args.paths)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    elif args.action=='timing':
        timing(*args.paths,args.out)
    else:
        assert analyze(*(a.read(args.out,k) for k in ('replay','focus','near')))==bench.load(args.out/'comparison.json')
        assert entry_detail(a.read(args.out,'missing'),a.read(args.out,'near'))==bench.load(args.out/'entry.json')
        assert rotation(args.out)==bench.load(args.out/'cost.json')
        print('Verified ten clocks and 335 departures including 205 matched cases, both orders, 7,191 controls each and pinned timing.')
