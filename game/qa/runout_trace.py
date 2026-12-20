"""Record the two Frostwheel finishes, retaining idle updates for the matched photographs."""
from argparse import ArgumentParser
from gzip import compress, decompress
from hashlib import sha256
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

QA = Path(__file__).resolve().parent
ROOT = QA.parent/'verification/arda-worlds'
OUT = ROOT/'runout/traces'
STAGES = ('before','after')
KEYS = ('a2/opposing-spawn','c2/opposing-spawn')


def capture(publication, scratch, stage):
    import spoke_trace as visitor
    scratch.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory() as temporary:
        folder = Path(temporary)
        project = folder/'Visitor.csproj'
        code = visitor.driver()
        marker = 'if (mode=="99")'
        assert code.count(marker)==1
        code = code.replace(marker,'''bool extend = mode=="94";
if (extend)
{
    schedules[3][3] = 94;
    schedules[3][7] = 60;
    mode = "burst";
}
''' + marker)
        # Keep calling the same Steer and Move methods after arrival.
        # An arrived bot sets its input to zero and brakes on the same floor.
        start = code.index('if (mode is "trace"')
        stop = code.index('if (route.Arrived)', start)
        code = code[:stop] + code[stop:].replace('if (route.Arrived)',
             'if (route.Arrived && (!extend || tick >= 285))',1)
        project.write_bytes((QA/'wheeltrack_checks.csproj').read_bytes().replace(b'wheeltrack_checks.cs',b'Visitor.cs'))
        (folder/'Visitor.cs').write_text(code,encoding='utf8')
        visitor.run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj',
                    '-o',folder/'bin',f'-p:GameDir={publication.resolve()}','-v:q')
        for mode in ('94','99'):
            dest=scratch/f'{stage}-{mode}.json'
            visitor.run('dotnet',folder/'bin/BotNavigationChecks.dll',publication,dest,mode,visitor.ice.PRIOR)
            print(stage,mode,[(k[0:2],len(v['frames'])) for k,v in json.loads(dest.read_bytes())['traces'].items()])


def read(path):
    raw = path.read_bytes()
    return json.loads(decompress(raw) if path.suffix=='.gz' else raw)


def save(path,data):
    path.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())


def compare(records):
    builds = {}
    for stage in STAGES:
        data, control = (records[stage,mode] for mode in (94,99))
        assert data['server']==control['server'] and data['mapRevision']==control['mapRevision']
        builds[stage]=dict(server=data['server'],revision=data['mapRevision'],arrivals={})
        for mode in (94,99):
            clock = [3,71,36,94,5,43,2,60] if mode==94 else [3,71,36,99,5,43,2,54]
            for key in KEYS:
                run = records[stage,mode]['traces'][key]
                assert len(run['plans'])==1 and run['plans']==records['before',mode]['traces'][key]['plans']
                if mode==99 or key==KEYS[1]:
                    assert run==records['before',mode]['traces'][key]
                goal=run['plans'][0]['points'][-1]
                radius=lambda f:math.hypot(f['x']-goal['x'],f['z']-goal['z'])
                frames=run['frames']
                arrival=next(f for f in frames if f['target'] is None)
                assert radius(frames[arrival['tick']-1]) < .075
                assert arrival['cursor']==len(run['plans'][0]['cells'])
                ms=0
                for i,f in enumerate(frames):
                    assert f['tick']==i and f['ms']==ms and f['grounded'] and not f['contacts']
                    ms+=clock[i%8]
                    assert f['elapsedMs']==ms
                    if i>=arrival['tick']:
                        assert f['target'] is None and f['forward']==f['strafe']==0
                builds[stage]['arrivals'][key[:2]+'-'+str(mode)]=dict(
                    tick=arrival['tick'],ms=arrival['elapsedMs'],
                    distanceMm=round(1000*radius(frames[arrival['tick']-1]),5))
    assert builds['before']['revision']==builds['after']['revision']
    assert builds['before']['server']!=builds['after']['server']
    prior=read(ROOT/'tiller/return/tiller.json.gz')
    assert records['before',94]==prior
    assert records['before',99]['traces']==read(ROOT/'spoke/traces/after-99.json.gz')['traces']
    a,b=[records[stage,94]['traces'][KEYS[0]] for stage in STAGES]
    old,new=a['frames'],b['frames']
    assert old[:278]==new[:278] and old[278]['forward']>0 and new[278]['forward']==0
    assert len(old)==287 and len(new)==286 and all(f['speed']==0 for f in new[281:])
    goal=a['plans'][0]['points'][-1]
    assert goal==dict(x=-8,z=-18.8)
    def distance(row):
        return math.hypot(row['x']-goal['x'],row['z']-goal['z'])
    t=old[277]
    # This loadout has a movement scale of 1. The engine slows at 30 with
    # a walking input and 60 when both input axes are released.
    speed=t['speed']
    dt=speed/(2*60)
    prediction=dict(x=t['x']+t['vx']*dt,z=t['z']+t['vz']*dt)
    assert distance(prediction)<.075 and math.dist(tuple(prediction.values()),(new[-1]['x'],new[-1]['z']))<1e-10
    assert old[278]['z']>goal['z']>old[279]['z']
    assert min(map(distance,old[278:285]))>.075>distance(old[285])
    assert distance(new[278])>.075>distance(new[279])
    assert [r['ms'] for r in builds['before']['arrivals'].values()]==[11244,13711,11169,13673]
    assert [r['ms'] for r in builds['after']['arrivals'].values()]==[10993,13711,11169,13673]
    result=dict(builds=builds,firstStep=278,savedMs=251,radiusMm=75,goal=goal,
                distanceMm=1000*distance(t),coastMm=1000*t['vz']**2/60,
                releaseMm=1000*speed*dt,stopErrorMm=1000*distance(prediction))
    data={}
    for stage,frames in zip(STAGES,(old,new)):
        data[stage]=[dict(tick=f['tick'],ms=f['elapsedMs'],dt=f['dt'],speed=f['speed'],
                          signedMm=(goal['z']-f['z'])*1000,mm=1000*distance(f),
                          arrived=f['target'] is None,braking=f['forward']==0) for f in frames[277:]]
    js=('window.runoutPath='+json.dumps(data,separators=(',',':'))+';\n').encode()
    result['viewerSha256']=sha256(js).hexdigest()
    return result,js


def archive(stage,mode):
    return OUT/f'{stage}-{mode}.json.gz'


def verify():
    files={(s,m):read(archive(s,m)) for s in STAGES for m in (94,99)}
    report,js=compare(files)
    assert read(OUT/'comparison.json')==report
    assert (OUT/'route.js').read_bytes()==js
    return report


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=(*STAGES,'seal','verify'))
    cli.add_argument('publication',nargs='?',type=Path)
    cli.add_argument('--scratch',type=Path,default=Path('.local-check/runout-final'))
    args=cli.parse_args()
    if args.action in STAGES:
        capture(args.publication,args.scratch,args.action)
    else:
        if args.action=='seal':
            raw={(s,m):(args.scratch/f'{s}-{m}.json').read_bytes() for s in STAGES for m in (94,99)}
            result,js=compare({k:json.loads(v) for k,v in raw.items()})
            OUT.mkdir(exist_ok=True,parents=True)
            for k,v in raw.items():
                archive(*k).write_bytes(compress(v,mtime=0))
            save(OUT/'comparison.json',result)
            (OUT/'route.js').write_bytes(js)
        print('A2, C2 and matched idle frames verified.',verify()['savedMs'],'ms saved.')
