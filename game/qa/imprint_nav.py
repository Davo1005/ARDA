"""Recheck Clasp controls and the Coalclay bot departure from a reused anchor."""
import argparse
import gzip
import json
import os
from pathlib import Path
import statistics
import subprocess

import clasp_nav
import sunplume_routes

HERE=Path(__file__).resolve().parent
REF=HERE.parent/'verification/arda-worlds/clasp/routes'
PHASES=('before','after')
PAIRED=('departure','cost')
COMMON=('fan','van','triangles','nose','thread','grazing')
check=sunplume_routes.check
digest=clasp_nav.digest


def play(phase,game,work):
    clasp_nav.play(phase,game,work)
    build=work/(phase+'-extra')
    subprocess.run(['dotnet','build',HERE/'imprint_nav.csproj','-c','Release',
                    '--artifacts-path',build/'obj','-o',build/'bin','-v:q','-p:GameDir='+str(game)],check=True)
    cmd=['dotnet',build/'bin/BotNavigationChecks.dll',game,work/phase]
    subprocess.run(cmd,env=dict(os.environ,IMPRINT_BENCH='0'),check=True)
    subprocess.run(cmd,env=dict(os.environ,IMPRINT_BENCH='1',DOTNET_TieredCompilation='0'),check=True)


def reference():
    # Reuse identical native records from Clasp. The two Sunplume files carry IDs.
    prior=json.loads((REF/'comparison.json').read_bytes())
    origin=prior['builds'][1]
    data={name:clasp_nav.read(REF,name) for name in ('rooms','probes','van','fan')}
    data.update({name:clasp_nav.read(REF,'after-'+name) for name in ('triangles','nose')})
    historic=sunplume_routes.ROOT/'game/verification/arda-worlds/sunplume/routes'
    raw={name:clasp_nav.read(historic,name.removesuffix('.json')) for name in sunplume_routes.FILES}
    identities={'before':origin,'after':sunplume_routes.receipt(raw)}
    raw=sunplume_routes.baseline_bytes(raw,identities)
    check(sunplume_routes.receipt(raw)==prior['legacy'][1],'Sunplume history')
    data.update({name.removesuffix('.json'):body for name,body in raw.items()})
    check(all(digest(data[k])==v for k,v in prior['shared'].items()),'Clasp controls')
    check(all(digest(data[k])==v for k,v in prior['geometry'][1].items()),'Clasp geometry')
    return data,origin


def reconstruct(records):
    old,identity=reference()
    new={k:old[k] for k in COMMON}
    new.update({k:records['after-'+k] for k in ('probes','rooms')})
    for k in ('walk','return'):
        new[k]=old[k].replace(identity['serverSha256'].encode(),
                              json.loads(records['after-departure'])['serverSha256'].encode(),1)
    return old,new


def arrived(case,first):
    return next(f['tick'] for f in case['log'] if f['tick']>=first and f['arrived'])


def compare(records):
    a,b=reconstruct(records)
    before,after=[json.loads(records[p+'-departure']) for p in PHASES]
    for data,poses in ((a,before),(b,after)):
        identity=json.loads(data['walk'])
        check(all(identity[k]==poses[k] for k in ('serverSha256','mapRevision')),'Version mismatch')
    check(before['serverSha256']!=after['serverSha256'],'Same server')
    rooms=[json.loads(x['rooms']) for x in (a,b)]
    check(len(rooms[0])==len(rooms[1])==9,'Room count')
    check([i for i,(p,q) in enumerate(zip(*rooms)) if p!=q]==[7],'Unexpected room divergence')
    check(not rooms[1][7]['bumps'] and rooms[0][7]['bumps'][0]['tick']==311,'South replay')
    p,q=[json.loads(x['probes']) for x in (a,b)]
    check(p['limits']==q['limits'] and p['shots']==q['shots'],'Changed rack or shot')
    check(len(p['bots'])==len(q['bots'])==84,'Bot count')
    changed=[]
    for j,(x,y) in enumerate(zip(p['bots'],q['bots'])):
        check(y['error']<.30 and not y['bumps'] and y['plans']==1,'Failed 60 Hz goal')
        check(all(y[k]==x[k] for k in ('team','leg','goal','outside')),'Changed goal')
        if x['outside']:
            check(x==y,'Changed outside control')
        if x['bumps']:
            check(x['ticks']>y['ticks'],'New delay')
            changed.append(dict(index=j,team=y['team'],leg=y['leg'],old=x['ticks'],new=y['ticks']))
        else:
            check(x['ticks']==y['ticks'],'New delay on a clean leg')
    check(len(changed)==4,'60 Hz reproduction')
    cases=[]
    check(len(before['cases'])==len(after['cases'])==14,'Ping cases')
    for i,(x,y) in enumerate(zip(before['cases'],after['cases'])):
        check(all(x[k]==y[k] for k in ('west','z','entry','pings')),'Changed ping')
        check(not y['contacts'] and len(y['log'])==179 and all(f['points'] for f in y['log']),'Wall or timeout')
        if not x['contacts']:
            check(x==y,'Clean ping changed')
            continue
        start=x['contacts'][0]
        back=start>480
        key='firstReturn' if back else 'first'
        ta,tb=arrived(x,x[key]),arrived(y,y[key])
        check(tb<ta and x[key]>y[key],'Missing improvement')
        for sample in (x,y):
            check([f['tick'] for f in sample['log']]==[*range(299,401),*range(479,556)],'Missing tick')
        cases.append(dict(index=i,entry=x['entry'],west=x['west'],onReturn=back,
                          oldTouches=x['contacts'],oldThreshold=x[key],newThreshold=y[key],oldArrival=ta,newArrival=tb))
    check([c['index'] for c in cases]==[1,2,7],'Unexpected room result')
    check(len(before['offsets'])==len(after['offsets'])==192,'Departures')
    cost={}
    for phase,poses in zip(PHASES,(before,after)):
        r=json.loads(records[phase+'-cost'])
        check(poses['serverSha256']==r['serverSha256'],'Timing version')
        cost[phase]={}
        for test in r['timing']:
            samples=test['samples']
            check(len(samples)==9 and test['count']==100,'Timing sample')
            cost[phase][test['name']]={k:round(statistics.median(s[k] for s in samples),3) for k in ('bytes','us')}
    stalled=0
    for x,y in zip(before['offsets'],after['offsets']):
        check(all(x[k]==y[k] for k in ('team','west','hz','facing','millimetres','here','canMerge')),'Departure setup')
        check(not y['bumps'] and y['plans']==1 and y['least']>0,'Unresolved offset')
        if x['canMerge']:
            check(x==y,'Clean offset changed')
        else:
            stalled+=1
            check(x['bumps']>0 and x['plans']>1 and x['ticks']>y['ticks'] and y['firstCursor']==1,'Bad recovery')
    check(stalled==96,'Signed offsets')
    return dict(builds=[{k:d[k] for k in ('serverSha256','mapRevision')} for d in (before,after)],
                fixedLegs=changed,unchangedOutside=42,unalteredOrdinaryRooms=5,unalteredPingCases=14-len(cases),
                fixedPings=cases,cleanDepartures=192-stalled,fixedDepartures=stalled,
                oldTouches=sum(x['bumps'] for x in before['offsets']),
                oldReplans=sum(x['plans']-1 for x in before['offsets']),timingMedians=cost,
                previous={k:digest(x) for k,x in a.items()},current={k:digest(x) for k,x in b.items()},
                records={k:digest(x) for k,x in records.items()})


def seal(work,dest):
    raw={p+'-'+s:(work/p/(s+'.json')).read_bytes() for p in PHASES for s in PAIRED}
    raw.update({'after-'+s:(work/'after'/(s+'.json')).read_bytes() for s in ('probes','rooms')})
    result=compare(raw)
    for p,expected in zip(PHASES,reconstruct(raw)):
        for k,v in expected.items():
            check(v==(work/p/(k+'.json')).read_bytes(),p+' '+k+' mismatch')
    dest.mkdir(parents=True,exist_ok=True)
    for name,data in raw.items():
        (dest/(name+'.json.gz')).write_bytes(gzip.compress(data,mtime=0))
    (dest/'comparison.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    verify(dest)


def verify(dest):
    report=json.loads((dest/'comparison.json').read_bytes())
    data={k:clasp_nav.read(dest,k) for k in report['records']}
    check(compare(data)==report,'Invalid archive')
    print('Paired 14 ping cases, 192 starting offsets, 84 rack goals, 5 ordinary rooms and prior cover controls.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    commands=p.add_subparsers(dest='cmd',required=True)
    for phase in PHASES:
        cmd=commands.add_parser(phase)
        cmd.add_argument('publication',type=Path)
        cmd.add_argument('work',type=Path)
    cmd=commands.add_parser('seal')
    cmd.add_argument('work',type=Path)
    cmd.add_argument('dest',type=Path)
    commands.add_parser('verify').add_argument('dest',type=Path)
    args=p.parse_args()
    if args.cmd=='seal':
        seal(args.work,args.dest)
    elif args.cmd=='verify':
        verify(args.dest)
    else:
        play(args.cmd,args.publication.resolve(),args.work.resolve())
