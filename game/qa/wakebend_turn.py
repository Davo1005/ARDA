"""Reproduce the Breakwater waypoint headings and their two game renders."""
import argparse
from hashlib import sha256
import gzip
import json
import math
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

QA=Path(__file__).resolve().parent
OUT=QA.parent/'verification/arda-worlds/wakebend/turns'
STAGES=('before','after')
TICKS=(148,149,153,158,164,174,191,216,246)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def capture(server):
    with TemporaryDirectory() as name:
        folder=Path(name)
        project=folder/'Trial.csproj'
        shutil.copyfile(QA/'RosevaultStep/Step.csproj',project)
        for source in [QA/'wakebend_turn.cs',QA/'BotNavigationChecks/OpeningRaces.cs']:
            shutil.copyfile(source,folder/source.name)
        target=folder/'trace.json'
        subprocess.run(['dotnet','build',project,'-p:GameDir='+str(server.resolve()),
                        '-o',folder/'out','-c','Release','-v:q'],check=True)
        subprocess.run(['dotnet',folder/'out/BotNavigationChecks.dll',server,target],check=True)
        return json.loads(target.read_bytes())


def analyse(runs):
    old,new=[runs[tag]['records'] for tag in STAGES]
    assert old.keys()==new.keys() and len(old)==32
    summary={}
    assert [runs[tag]['samplesChecked'] for tag in STAGES]==[0,6845]
    for key,track in new.items():
        for a,b in zip(old[key],track,strict=True):
            assert a[:4]==b[:4] and a[5:]==b[5:] and a[4]==a[3]
        def turns(index,leg=False):
            values=[abs(math.degrees(math.remainder(b[index]-a[index],math.tau)))
                    for a,b in zip(track,track[1:]) if not leg or 4<=a[5]<8]
            return dict(peak=round(max(values),4),over45=sum(x>45 for x in values))
        summary[key]=dict(entry=len(track),hits=track[-1][-1],before=turns(3),after=turns(4))
        if key in ('a6a','a6b'):
            summary[key]['leg']=[turns(3,True),turns(4,True)]
            assert summary[key]['leg'][0]['over45']==5 and summary[key]['leg'][1]['peak']<=6
    return summary


def views(url,stage,track):
    from playwright.sync_api import sync_playwright
    from breakwater_views import OPEN,LOAD,GAIT,player,save,DRAW,VERIFY
    report={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p=browser.new_page(viewport=dict(width=640,height=360))
        p.goto(url.rstrip('/')+'/health')
        p.evaluate(OPEN)
        rev=p.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'harbor')
        samples=[]
        for i,(x,y,z,_,angle,metres,walls) in enumerate(track):
            actor=player('a6',(x,y,z,angle))
            actor.update(isMoving=True,isBot=True,wallContactSequence=walls)
            samples.append(dict(bot=actor,time=4500+(i+1)*1000/60))
        gait=p.evaluate(GAIT,samples)
        for tick in TICKS:
            sample=samples[tick-1]
            bot=dict(**sample['bot'],**gait[tick-1])
            x,z=-13.8,6.3
            assert p.evaluate(VERIFY,[[x,0,z]])==[True]
            observer=player('c1',(x,0,z,math.atan2(bot['x']-x,bot['z']-z)))
            scene=dict(camera=observer,actors=[bot],timeMs=sample['time'],active=False)
            for mode in ('webgl','canvas'):
                key=f'{mode}-{tick}'
                shot=p.evaluate(DRAW,dict(q=scene,gpu=mode=='webgl'))
                meta=report[key]=dict(pixels=shot['count'],bounds=shot['box'],
                                      background=shot['background'],revision=rev)
                assert shot['count']>0 and 0<shot['box'][1]<shot['box'][3]<360,shot['box']
                save(OUT,stage+'-'+key,shot['pixels'],meta)
    return report


def verify():
    info=json.loads((OUT/'turns.json').read_bytes())
    path=OUT/'records.json.gz'
    assert digest(path)==info['sha256']
    data=json.loads(gzip.decompress(path.read_bytes()))
    assert analyse(data)==info['tracks']
    for stage,rows in info['views'].items():
        for key,v in rows.items():
            assert digest(OUT/f'{stage}-{key}.webp')==v['sha256']
            assert v['background']==info['views']['before'][key]['background']
    for mode in ('webgl','canvas'):
        for t in TICKS:
            k=f'{mode}-{t}'
            assert (info['views']['before'][k]['sha256']==info['views']['after'][k]['sha256'])==(t in [148,164])
    print('Verified 32 approaches, 6,845 angle checks and 18 photo pairs.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('task',choices=['capture','verify'])
    ap.add_argument('--before',type=Path,default=Path('.local-check/claylight-live'))
    ap.add_argument('--after',type=Path,default=Path('.local-check/wakebend-live'))
    ap.add_argument('--old',default='http://127.0.0.1:5081')
    ap.add_argument('--new',default='http://127.0.0.1:7299')
    args=ap.parse_args()
    if args.task=='capture':
        OUT.mkdir(exist_ok=True,parents=True)
        data={stage:capture(getattr(args,stage)) for stage in STAGES}
        path=OUT/'records.json.gz'
        path.write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
        tracks=analyse(data)
        print(tracks['a6a'])
        photos={s:views(u,s,data[s]['records']['a6a']) for s,u in zip(STAGES,(args.old,args.new))}
        report=dict(sha256=digest(path),tracks=tracks,views=photos,
                    assemblies={s:data[s]['server'] for s in STAGES})
        (OUT/'turns.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    verify()
