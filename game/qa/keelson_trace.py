"""Trace the workshop approach for both contacts and the original control clock."""
from argparse import ArgumentParser
from gzip import compress, decompress
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from tiller_trace import QA, gap, check as check_control

HERE = QA.parent/'verification/arda-worlds/keelson/traces'
STAGES = ('before','after')
CLOCKS = {100:(0,199,16),99:(2,207,70),0:(0,-1,0)}


def load(path):
    return json.loads(decompress(path.read_bytes()))


def archive(tag,clock):
    return HERE/f'{tag}-{clock}.json.gz'


def capture(pub,scratch,tag):
    scratch.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as temp:
        folder=Path(temp)
        project=folder/'Visitor.csproj'
        project.write_bytes((QA/'wheeltrack_checks.csproj').read_bytes().replace(b'wheeltrack_checks.cs',b'Visitor.cs'))
        code=(QA/'tiller_trace.cs').read_text(encoding='utf8')
        code=code.replace('[3,100,36,100,5,43,2,56];','''[3,int.Parse(args[2]),36,100,5,43,2,56];
int phase = int.Parse(args[3]);
int changedTick = int.Parse(args[4]);
int replacement = int.Parse(args[5]);''')
        code=code.replace('intervals[tick % intervals.Length]',
                          'tick == changedTick ? replacement : intervals[(tick + phase) % intervals.Length]')
        code=code.replace('intervals, plan','intervals, phase, changedTick, replacement, plan')
        (folder/'Visitor.cs').write_text(code,encoding='utf8')
        subprocess.run(['dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj',
                        '-o',folder/'bin',f'-p:GameDir={pub.resolve()}','-v:q'],check=True)
        for n,(phase,tick,duration) in CLOCKS.items():
            path=scratch/f'{tag}-{n}.json'
            subprocess.run(['dotnet',folder/'bin/BotNavigationChecks.dll',pub.resolve(),path,
                            str(n or 100),str(phase),str(tick),str(duration)],check=True)
            record=json.loads(path.read_bytes())
            print(tag,n,record['ms'],record['frames'][-1]['contacts'])


def validate(data,n):
    phase,tick,duration=CLOCKS[n]
    assert (data['phase'],data['changedTick'],data['replacement'])==(phase,tick,duration)
    assert data['intervals']==[3,n or 100,36,100,5,43,2,56]
    assert data['slot']==4 and data['team']=='cyan' and data['model']=='fitter'
    assert data['radius']==.45 and len(data['cells'])==163
    total=0
    hits=[]
    for i,f in enumerate(data['frames']):
        dt=duration if i==tick else data['intervals'][(i+phase)%8]
        total+=dt
        assert f['dt']==dt and f['ms']==f['elapsedMs']==total
        assert f['tick']==i and f['grounded'] and math.isclose(math.hypot(f['vx'],f['vz']),f['speed'])
        if f['contacts']!=len(hits):
            assert f['contacts']==len(hits)+1 and gap(data,f,40)<1e-7
            hits.append(i)
    assert total==data['ms'] and data['frames'][-1]['cursor']==len(data['cells'])
    nearest={}
    for wall in (20,22,40):
        distance,step=min((gap(data,f,wall),f['tick']) for f in data['frames'])
        nearest[str(wall)]=dict(step=step,mm=round(distance,4))
        if wall in (20,22):
            assert distance>=5
    return dict(ms=total,steps=len(data['frames']),contacts=hits,closest=nearest)


def estimate(data,step):
    # Both samples approach along +Z at normal stance and unit loadout scale.
    frame=data['frames'][step-1]
    turn=data['cells'][frame['cursor']]
    assert frame['cursor']==75 and frame['vz']>0 and not frame['crouching']
    distance=math.hypot(frame['x']-turn['x'],frame['z']-turn['z'])
    pace=6*min(1,max(.15,distance/.95))
    wall=data['blocks'][40]
    room=wall['z']-wall['d']/2-data['radius']-frame['z']
    coast=frame['vz']**2/60
    projected=pace*.1+max(0,frame['vz']-pace)**2/60+.003
    assert coast>turn['z']-frame['z']>0 and coast<room<projected
    return dict(at=step,coastMm=round(coast*1000,4),roomMm=round(room*1000,4),
                projectedMm=round(projected*1000,4),requested=round(pace,4),reduced=round(pace*.25,4))


def compare(records):
    reference=load(HERE.parents[1]/'windlass/traces/after.json.gz')
    reports={}
    for tag in STAGES:
        control=records[tag,0]
        check_control(control)
        assert control['frames']==reference['frames'] and control['ms']==20839
        cases={}
        for n in CLOCKS:
            data=records[tag,n]
            assert data['server']==control['server']
            for k in ('mapRevision','cells','goal','spawn','plan','blocks'):
                assert data[k]==reference[k]
            cases[str(n)]=validate(data,n)
        reports[tag]=dict(server=control['server'],revision=control['mapRevision'],cases=cases)
    assert reports['before']['server']!=reports['after']['server']
    prior=json.loads((HERE.parents[1]/'fallboard/release.json').read_bytes())
    assert reports['before']['server']==prior['serverSha256']
    clocks={}
    readings={}
    for n,first,contact,oldMs,newMs in ((100,208,210,21144,20799),(99,214,215,21096,21096)):
        a,b=(records[tag,n] for tag in STAGES)
        assert (a['ms'],b['ms'])==(oldMs,newMs)
        assert reports['before']['cases'][str(n)]['contacts']==[contact]
        assert not reports['after']['cases'][str(n)]['contacts']
        assert a['frames'][:first]==b['frames'][:first] and a['frames'][first]!=b['frames'][first]
        readings[str(n)]=estimate(a,first)
        series={}
        for tag in STAGES:
            data=records[tag,n]
            series[tag]=[dict(t=f['tick'],ms=f['ms'],dt=f['dt'],x=f['x'],z=f['z'],
                              speed=f['speed'],cursor=f['cursor'],gap=gap(data,f,40),
                              hit=tag=='before' and f['tick']==contact)
                         for f in data['frames'][first-6:first+11]]
        clocks[str(n)]=dict(series=series,first=first,contact=contact)
    viewer=dict(clocks=clocks,wall=reference['blocks'][40],radius=reference['radius'],cells=reference['cells'][72:80])
    script=('window.keelsonPath='+json.dumps(viewer,separators=(',',':'))+';\n').encode()
    return dict(builds=reports,plan=reference['plan'],estimates=readings,viewerSha256=sha256(script).hexdigest()),script


def verify():
    summary,script=compare({(k,n):load(archive(k,n)) for k in STAGES for n in CLOCKS})
    assert summary==json.loads((HERE/'comparison.json').read_bytes())
    assert script==(HERE/'route.js').read_bytes()
    return summary


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=(*STAGES,'seal','verify'))
    cli.add_argument('publication',nargs='?',type=Path)
    cli.add_argument('--scratch',type=Path,default=Path('.local-check/keelson-final'))
    args=cli.parse_args()
    if args.action in STAGES:
        capture(args.publication,args.scratch,args.action)
    else:
        if args.action=='seal':
            raw={(k,n):(args.scratch/f'{k}-{n}.json').read_bytes() for k in STAGES for n in CLOCKS}
            summary,script=compare({k:json.loads(v) for k,v in raw.items()})
            HERE.mkdir(parents=True,exist_ok=True)
            for k,v in raw.items():
                archive(*k).write_bytes(compress(v,mtime=0))
            (HERE/'comparison.json').write_bytes((json.dumps(summary,indent=2)+'\n').encode())
            (HERE/'route.js').write_bytes(script)
        print('C5 cleared both corners. Original 20,839 ms run unchanged.',verify()['estimates'])
