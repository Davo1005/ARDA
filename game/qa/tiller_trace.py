"""Replay one C5 route on three real publications. Archive the two current runs and the first delay."""
from argparse import ArgumentParser
from gzip import compress, decompress
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

QA = Path(__file__).resolve().parent
HERE = QA.parent/'verification/arda-worlds/tiller/traces'
STAGES = ('early','before','after')
WALLS = (20,22,26,40)


def capture(package, path, legacy):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        project = folder/'Visitor.csproj'
        project.write_bytes((QA/'wheeltrack_checks.csproj').read_bytes().replace(b'wheeltrack_checks.cs',b'Visitor.cs'))
        code = (QA/'tiller_trace.cs').read_text(encoding='utf8')
        # Sailframe predates the internal velocity accessor.
        if legacy:
            code = code.replace('var (vx, vz) = actor.WalkVelocity;', '').replace('vx, vz,','')
            code = code.replace('speed = double.Hypot(vx, vz),','')
        (folder/'Visitor.cs').write_text(code,encoding='utf8')
        subprocess.run(['dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj',
                        '-o',folder/'bin',f'-p:GameDir={package.resolve()}','-v:q'],check=True)
        subprocess.run(['dotnet',folder/'bin/BotNavigationChecks.dll',package,path],check=True)


def gap(run, frame, i):
    wall = run['blocks'][i]
    def axis(k,w):
        return max(0,abs(frame[k]-wall[k])-wall[w]/2-run['radius'])
    return 1000*math.hypot(axis('x','w'),axis('z','d'))


def check(run):
    frames = run['frames']
    assert run['slot']==4 and run['team']=='cyan' and run['model']=='fitter'
    assert run['intervals']==[3,100,36,100,5,43,2,56] and run['radius']==.45
    ms = 0
    for i,f in enumerate(frames):
        assert f['tick']==i and f['dt']==run['intervals'][i%8] and f['grounded']
        ms += f['dt']
        assert f['elapsedMs']==f['ms']==ms
        if 'speed' in f:
            assert math.isclose(math.hypot(f['vx'],f['vz']),f['speed'])
    assert ms==run['ms'] and frames[-1]['cursor']==len(run['cells'])==163
    contacts = [f['tick'] for f in frames if f['contacts']>frames[max(0,f['tick']-1)]['contacts']]
    closest = {}
    for wall in WALLS:
        mm,tick = min((gap(run,f,wall),f['tick']) for f in frames)
        closest[str(wall)] = dict(tick=tick,mm=round(mm,4))
    return dict(server=run['server'],revision=run['mapRevision'],ms=ms,frames=len(frames),
                contacts=contacts,closest=closest,plan=run['plan'])


def compare(runs):
    early,old,new = (runs[k] for k in STAGES)
    builds = {k:check(runs[k]) for k in STAGES}
    assert all(early[k]==old[k]==new[k] for k in ('plan','cells','spawn','goal','blocks'))
    assert old['mapRevision']==new['mapRevision']
    assert [runs[k]['ms'] for k in STAGES]==[20644,21289,21184]
    assert builds['early']['contacts']==[409,421]
    assert all(not builds[k]['contacts'] for k in ('before','after'))
    def first(a,b):
        return next(i for i,(f,g) in enumerate(zip(a['frames'],b['frames']))
                    if f['x']!=g['x'] or f['z']!=g['z'])
    assert first(early,old)==204 and first(old,new)==428
    assert old['frames'][:428]==new['frames'][:428]
    f = old['frames'][427]
    assert f['cursor']==142 and new['frames'][428]['cursor']==152
    lateral,forward = abs(f['vx']),f['vz']
    def project(speed):
        return round(1000*lateral*math.hypot(lateral,max(0,speed-forward))/60+3,4)
    room = round(gap(old,f,22),4)
    assert project(3)>room>project(1.5)
    assert old['frames'][429]['speed']==0 and new['frames'][429]['speed']>1
    report = dict(builds=builds,firstOriginal=204,first=428,savedMs=105,remainingMs=540,
                  clearanceMm=room,halfMm=project(3),quarterMm=project(1.5),
                  lateralStopMm=round(1000*lateral*lateral/60,4))
    tracks = {}
    for key in ('before','after'):
        row = runs[key]
        tracks[key] = [dict(t=f['tick'],ms=f['ms'],x=round(f['x'],6),z=round(f['z'],6),
                            speed=f['speed'],dt=f['dt'],cursor=f['cursor'],
                            gap=[round(gap(row,f,w),3) for w in (20,22)])
                       for f in row['frames'][407:]]
    data = dict(tracks=tracks,radius=old['radius'],cells=old['cells'][135:],walls=old['blocks'][20:27])
    js = ('window.tillerPath='+json.dumps(data,separators=(',',':'))+';\n').encode()
    report['viewerSha256'] = sha256(js).hexdigest()
    return report,js


def verify():
    def load(stage):
        return json.loads(decompress((HERE/(stage+'.json.gz')).read_bytes()))
    report,js = compare({k:load(k) for k in STAGES})
    assert report==json.loads((HERE/'comparison.json').read_bytes())
    assert js==(HERE/'route.js').read_bytes()
    return report


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=(*STAGES,'seal','verify'))
    cli.add_argument('build',type=Path,nargs='?')
    cli.add_argument('--scratch',type=Path,default=Path('.local-check/tiller-final'))
    args=cli.parse_args()
    args.scratch.mkdir(parents=True,exist_ok=True)
    if args.action in STAGES:
        capture(args.build, args.scratch/(args.action+'.json'),args.action=='early')
    else:
        if args.action=='seal':
            HERE.mkdir(parents=True,exist_ok=True)
            raw={k:(args.scratch/(k+'.json')).read_bytes() for k in STAGES}
            report,js=compare({k:json.loads(v) for k,v in raw.items()})
            for k,v in raw.items():
                (HERE/(k+'.json.gz')).write_bytes(compress(v,mtime=0))
            (HERE/'route.js').write_bytes(js)
            (HERE/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
        print('Verified C5 in three builds. Saved',verify()['savedMs'],'ms.')
