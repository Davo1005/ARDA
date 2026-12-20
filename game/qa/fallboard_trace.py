"""Record Amber 2 and Cyan 2 using a shared simulator clock for all three builds."""
from argparse import ArgumentParser
from gzip import compress, decompress
from hashlib import sha256
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

QA=Path(__file__).resolve().parent
ROOT=QA.parent/'verification/arda-worlds'
OUT=ROOT/'fallboard/traces'
STAGES=('early','before','after')
KEYS=('a2/opposing-spawn','c2/opposing-spawn')
CLOCKS={100:[43,2,63,3,71,36,100,5],94:[3,71,36,94,5,43,2,60],99:[3,71,36,99,5,43,2,54]}


def capture(publication,scratch,stage):
    import spoke_trace as visitor
    scratch.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as temporary:
        folder=Path(temporary)
        project=folder/'Visitor.csproj'
        code=visitor.driver()
        marker='if (mode=="99")'
        assert code.count(marker)==1
        code=code.replace(marker,'''bool extend = mode=="100";
if (extend || mode=="94")
{
    if (extend)
    {
        schedules[3][3] = 100;
        schedules[3][7] = 63;
        schedules[3] = schedules[3].Skip(5).Concat(schedules[3].Take(5)).ToArray();
    }
    else
    {
        schedules[3][3] = 94;
        schedules[3][7] = 60;
    }
    mode = "burst";
}
'''+marker)
        start=code.index('if (mode is "trace"')
        stop=code.index('if (route.Arrived)',start)
        code=code[:stop]+code[stop:].replace('if (route.Arrived)',
            'if (route.Arrived && (!extend || tick>=271))',1)
        project.write_bytes((QA/'wheeltrack_checks.csproj').read_bytes().replace(b'wheeltrack_checks.cs',b'Visitor.cs'))
        (folder/'Visitor.cs').write_text(code,encoding='utf8')
        visitor.run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj',
                    '-o',folder/'bin',f'-p:GameDir={publication.resolve()}','-v:q')
        for mode in CLOCKS:
            dest=scratch/f'{stage}-{mode}.json'
            visitor.run('dotnet',folder/'bin/BotNavigationChecks.dll',publication,dest,str(mode),visitor.ice.PRIOR)
            print(stage,mode,[(key[:2],arrival(t)['elapsedMs']) for key,t in read(dest)['traces'].items()])


def read(path):
    raw=path.read_bytes()
    return json.loads(decompress(raw) if path.suffix=='.gz' else raw)


def arrival(trace):
    return next(f for f in trace['frames'] if f['target'] is None)


def archive(stage,mode):
    return OUT/f'{stage}-{mode}.json.gz'


def projection(frame,exit_point):
    # A2 has unit loadout scale and uses the X direction on this leg.
    along=exit_point['x']-frame['x']
    offset=frame['z']-exit_point['z']
    coast=frame['vx']**2/(2*30)
    assert along*frame['vx']>0 and abs(offset)>.15
    return dict(tick=frame['tick'],remainingMm=abs(along)*1000,offsetMm=abs(offset)*1000,
                projectedMm=coast*1000,errorMm=1000*(coast-abs(along)))


def comparison(records):
    builds={}
    for stage in STAGES:
        data=records[stage,100]
        summary=builds[stage]=dict(server=data['server'],revision=data['mapRevision'],arrivals={})
        for mode,clock in CLOCKS.items():
            runs=records[stage,mode]
            for name in ('mapRevision','server','blocks','surfaces','radius'):
                assert runs[name]==data[name]
            for key,run in runs['traces'].items():
                control=records['before',mode]['traces'][key]
                assert key in KEYS and len(run['plans'])==1 and run['plans']==control['plans']
                if stage=='after' and (mode!=100 or key==KEYS[1]):
                    assert run==control
                f=arrival(run)
                frames=run['frames']
                previous=frames[f['tick']-1]
                target=run['plans'][0]['points'][-1]
                gap=math.hypot(previous['x']-target['x'],previous['z']-target['z'])
                assert gap<.075 and f['cursor']==len(run['plans'][0]['cells'])
                summary['arrivals'][key[:2]+'-'+str(mode)]=dict(tick=f['tick'],ms=f['elapsedMs'],gapMm=gap*1000)
                ms=0
                for i,row in enumerate(frames):
                    assert row['tick']==i and row['ms']==ms and row['grounded'] and not row['contacts']
                    assert row['dt']==clock[i%len(clock)]
                    ms+=clock[i%len(clock)]
                    assert row['elapsedMs']==ms
                    if i>=f['tick']:
                        assert row['target'] is None and row['forward']==row['strafe']==0
    assert builds['before']['revision']==builds['after']['revision']
    assert len({v['server'] for v in builds.values()})==3
    assert builds['early']['server']==read(ROOT/'typebar/release.json')['serverSha256']
    assert builds['before']['server']==read(ROOT/'windlass/release.json')['serverSha256']
    for name in ('blocks','surfaces','radius'):
        assert all(records[k,100][name]==records['before',100][name] for k in STAGES)
    for key,ms in {'a2-100':[10977,10982,10877],'c2-100':[13889,13566,13566],
                   'a2-94':[11199,10993,10993],'c2-94':[14025,13711,13711],
                   'a2-99':[11169]*3,'c2-99':[13673]*3}.items():
        assert [builds[stage]['arrivals'][key]['ms'] for stage in STAGES]==ms
    runs={s:records[s,100]['traces'][KEYS[0]] for s in STAGES}
    points=runs['before']['plans'][0]['points']
    assert [points[i] for i in (36,69,136)]==[dict(x=5.2,z=8),dict(x=-8,z=8),dict(x=-8,z=-18.8)]
    old,new=(runs[k]['frames'] for k in ('before','after'))
    assert old[:147]==new[:147] and old[147]!=new[147]
    assert all(len(r['frames'])==272 for r in runs.values())
    checks=[projection(old[i],points[69]) for i in (145,146)]
    assert abs(checks[0]['errorMm'])>37.5>abs(checks[1]['errorMm'])
    milestones={}
    tracks={}
    for stage,r in runs.items():
        frames=r['frames']
        enter,leave=[next(f for f in frames if f['cursor']==v) for v in (69,136)]
        end=arrival(r)
        milestones[stage]=dict(entry=enter['ms'],exit=leave['ms'],finish=end['elapsedMs'],
            ledgeMs=leave['ms']-enter['ms'],finalMs=end['elapsedMs']-leave['ms'],
            arrivalStep=end['tick'],exitStep=leave['tick'])
        tracks[stage]=[dict(t=f['tick'],ms=f['elapsedMs'],dt=f['dt'],speed=f['speed'],
                         x=f['x'],z=f['z'],cursor=f['cursor'],arrived=f['target'] is None)
                       for f in frames[90:]]
    assert [m['entry'] for m in milestones.values()]==[3876,3661,3661]
    assert [m['exit'] for m in milestones.values()]==[6245,6319,6180]
    assert [m['finalMs'] for m in milestones.values()]==[4732,4663,4697]
    assert new[269]['speed']==0 and all(f['speed']==0 for f in new[269:])
    diagram=dict(tracks=tracks,milestones=milestones,points=[points[i] for i in (36,69,136)],radius=.075)
    js=('window.fallboardPath='+json.dumps(diagram,separators=(',',':'))+';\n').encode()
    result=dict(builds=builds,firstStep=147,clock=CLOCKS[100],savedMs=105,radiusMm=75,
                checks=checks,milestones=milestones,viewerSha256=sha256(js).hexdigest())
    return result,js


def verify():
    records={(s,m):read(archive(s,m)) for s in STAGES for m in CLOCKS}
    result,js=comparison(records)
    assert result==read(OUT/'comparison.json')
    assert js==(OUT/'route.js').read_bytes()
    return result


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=(*STAGES,'seal','verify'))
    cli.add_argument('publication',nargs='?',type=Path)
    cli.add_argument('--scratch',type=Path,default=Path('.local-check/fallboard-final'))
    args=cli.parse_args()
    if args.action in STAGES:
        capture(args.publication,args.scratch,args.action)
    else:
        if args.action=='seal':
            raw={(s,m):(args.scratch/f'{s}-{m}.json').read_bytes() for s in STAGES for m in CLOCKS}
            result,js=comparison({k:json.loads(v) for k,v in raw.items()})
            OUT.mkdir(exist_ok=True,parents=True)
            for k,v in raw.items():
                archive(*k).write_bytes(compress(v,mtime=0))
            (OUT/'comparison.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
            (OUT/'route.js').write_bytes(js)
        print('A2 and C2 verified over three builds and three clocks.',verify()['savedMs'],'ms saved.')
