"""Check first-person traces beside cover against an extracted ARDA build."""
import argparse
from base64 import b64decode
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.request import urlopen

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
import verify_web_package as pack


def write(path,obj):
    path.write_bytes((json.dumps(obj,indent=2)+'\n').encode())


def trials(url,quick):
    def fetch(route):
        with urlopen(url+route,timeout=10) as r:
            return json.load(r)
    worlds=fetch('/api/worlds')['worlds']
    assert len(worlds)==24
    queries={}
    for world in worlds:
        name=world['key']
        if quick and name!='yerevan':
            continue
        layout=fetch('/api/arena?world='+name)
        assert layout['world']==name and layout['mapRevision']==world['mapRevision']
        blocks=layout['blocks']
        def clear(x,z):
            if max(abs(x),abs(z))>=layout['halfSize']-.46:
                return False
            if any(abs(b['x']-x)<b['w']/2+.455 and abs(b['z']-z)<b['d']/2+.455 for b in blocks):
                return False
            return not any(abs(s['x']-x)<s['width']/2+.5 and abs(s['z']-z)<s['depth']/2+.5
                           for s in layout.get('walkSurfaces') or [])
        # Stand 1 cm outside the player collision radius at the middle of a tall face.
        choices=[(b['x'],b['z']-sign*(b['d']/2+.46),0 if sign==1 else math.pi)
                 for b in blocks if b['h']>=2 and b['w']>=1 for sign in [1,-1]]
        x,z,yaw=next(v for v in choices if clear(v[0],v[1]))
        for seat in ['a1','c1']:
            pairs=[(slot,.46) for slot in (range(18,35) if name=='yerevan' else [19,27])]
            if name=='yerevan':
                pairs.extend([(27,.8),(27,1.1)])
            for slot,distance in pairs:
                p=dict(id=seat,x=x,z=z-(distance-.46)*math.cos(yaw),y=0,yaw=yaw)
                assert clear(x,p['z'])
                key=f'{name}:{seat}:{slot}:{round(distance*100)}'
                queries[key]=dict(world=name,model='fitter',tick=0,seat=seat,slot=slot,seats=[p],
                                  distance=distance,revision=world['mapRevision'],zoom=1)
    return queries


def native(game,work,queries):
    write(work/'trials.json',queries)
    app=work/'native'
    subprocess.run(['dotnet','build',str(QA/'wickflash_edges.csproj'),'-c','Release',
                    '-p:Publication='+str(game),'--artifacts-path',str(work/'obj'),
                    '-o',str(app),'-v:q'],check=True)
    subprocess.run(['dotnet',str(app/'BotNavigationChecks.dll'),str(game),
                    str(work/'trials.json'),str(work/'room.json')],check=True)
    doc=json.loads((work/'room.json').read_bytes())
    assert set(doc['output'])==set(queries)
    for tag,row in doc['output'].items():
        q=queries[tag]
        assert row['mapRevision']==q['revision']
        p=next(p for p in row['now'] if p['id']==q['seat'])
        use=p['lastLongUse']
        assert use['outcome']=='miss' and use['targetId'] is None
        length=math.hypot(use['x']-p['x'],use['z']-p['z'])
        assert abs(length-q['distance'])<.001,(tag,length)
        row['impacts']=[]
    return doc

def capture(url,queries,native_data,folder,quick):
    from playwright.sync_api import sync_playwright
    import wickflash_edges as w
    import roundtrip_effects as fx
    setup=w.b.OPEN.replace('window.view=new ArenaView(canvas);',
            'canvas.getContext("2d",{alpha:false,willReadFrequently:true});window.view=new ArenaView(canvas);')
    errors=[]
    data=dict(server=native_data['server'],shots=len(queries),worlds={},views={},pictures={})
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        data['chrome']=browser.version
        for world in sorted({q['world'] for q in queries.values()},key=lambda n:(n!='yerevan',n)):
            page=browser.new_page(viewport=dict(width=640,height=360))
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url+'/health')
            page.evaluate(setup)
            rev=page.evaluate(w.LOAD,world)
            data['worlds'][world]=rev
            for engine in ['webgl','canvas']:
                if engine=='canvas':
                    page.evaluate('view.depot=null')
                for tag,q in queries.items():
                    if q['world']!=world:
                        continue
                    assert q['revision']==rev
                    if quick and (q['slot'] not in (19,27,33) or q['seat']!='a1'):
                        continue
                    row=native_data['output'][tag]
                    for zoom in ([1,3] if q['slot']==27 else [1]):
                        label=f'{tag}:{zoom}:{engine}'
                        save=(world=='yerevan' and q['seat']=='a1' and
                              (q['slot']==19 or zoom==3 and q['distance']==.8))
                        result=page.evaluate(fx.DRAW,dict(q=dict(q,zoom=zoom),state=row,observer='local',
                                                         save=save,engine=engine,walk={}))
                        photo=result.pop('photo')
                        if save:
                            file=f'{engine}-{zoom}x.jpg'
                            content=b64decode(photo)
                            (folder/file).write_bytes(content)
                            data['pictures'][file]=sha256(content).hexdigest()
                        seat=q['seats'][0]
                        depth=(result['source'][2]-seat['z'])*math.cos(seat['yaw'])
                        data['views'][label]=[round(depth,5),*result['ring'],result['all'][0],
                                               result['marker'][0],result['carrier']]
            page.close()
            print(world,len(data['views']),flush=True)
            write(folder/'checks.json',data)
        assert not errors,errors

def run(game,folder,quick):
    folder.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        with pack.local_game(work,game,pack.environment(work)) as server:
            url='http://127.0.0.1:'+str(server.port)
            queries=trials(url,quick)
            native_data=native(game,work,queries)
            print('Native',len(queries),native_data['server'],flush=True)
            capture(url,queries,native_data,folder,quick)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--quick',action='store_true')
    args=parser.parse_args()
    pack.require(__debug__,'Enable assertions')
    run(args.game.resolve(),args.out.resolve(),args.quick)
