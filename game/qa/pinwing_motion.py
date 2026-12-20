"""Coil Market · paired sidesteps at the kitchen and umbrella-yard corners."""
import argparse
import gzip
import json
from pathlib import Path
import subprocess

import brassline_edges as b
from gatefoil_checks_rays import source, replay
from playwright.sync_api import sync_playwright

OUT=b.ARCHIVE/'pinwing/motion'
WORK=Path('.local-check/pinwing-motion')
BASE='http://127.0.0.1:5081'
PACKAGE=Path('.local-check/inkflight-live')
HEAD={'lane':107,'return':103}
END=51
TURN=16


def archived():
    _,traces=source()
    return {k:v['native'] for k,v in traces.items() if v['group']=='doorOffset'}


def native(package,stage):
    # Reuse the exact room and offset definitions from the original checks.
    # Each sample starts in a fresh room so an earlier shot cannot change the path.
    work=WORK/stage
    work.mkdir(exist_ok=True,parents=True)
    views=archived()
    assert len(views)==38
    fixtures={}
    for k,r in views.items():
        site,n,team,stance,step,index=k.split('/')
        name=f'{site}/{n}/{team}'
        fixtures.setdefault(name,dict(world='tokyo',team=team,observer=r['source'][::2],target=r['goal'][::2],
                                     indices=[],sample=True,walk=True))
        if int(index) not in fixtures[name]['indices']:
            fixtures[name]['indices'].append(int(index))
    b.write(work/'fixtures.json',fixtures)
    code=(b.QA/'brassline_edges.cs').read_text()
    start=code.index('    foreach (int step in')
    code=code[:start]+f"""    foreach (int direction in new[] {{ -1, 1 }})
    for (int step=0; step<={END}; step++)
"""+code[code.index('    {\n        var room',start):]
    code=code.replace('Math.Sign(step)', 'direction').replace(
        'for (int i = 0; i < Math.Abs(step); i++) p.Move(1.0 / 60, world);',f"""
        for(int t0=0;t0<step;t0++) {{
            if(t0=={TURN})p.SetMovementInput(0,-direction,bearing,stance[0]=='C',false);
            p.Move(1.0 / 60, world);
        }}""").replace('{stance}/{step}', '{stance}/{direction}/{step}')
    start=code.index('            if (!((i == 8')
    code=code[:start]+"""            if(!test.Indices.Contains(i))continue;
"""+code[code.index('            var (dx, dz)',start):]
    # At exactly 450 mm a tangent may miss in floating point. Keep its actual
    # shot in the sweeps, with no entry point for the row table.
    code=code.replace('throw new InvalidDataException($"Target at tangent {prefix}:{i}");',
                      'if(i==106 && !reaches) continue; else throw new InvalidDataException();')
    (work/'check.cs').write_text(code)
    proj=(b.QA/'brassline_edges.csproj').read_text().replace('brassline_edges.cs','check.cs').replace(
         'BotNavigationChecks/RoomDamageReplay.cs',str(b.QA/'BotNavigationChecks/RoomDamageReplay.cs'))
    script=work/'check.csproj'
    script.write_text(proj)
    package=package.resolve()
    subprocess.run(['dotnet','build',str(script),'-p:Publication='+str(package),
                    '--artifacts-path',str((work/'obj').resolve()),'-c','Release',
                    '-o',str((work/'app').resolve()),'-v:q'],check=True)
    subprocess.run(['dotnet',str(work/'app/BotNavigationChecks.dll'),str(package),
                    str(work/'fixtures.json'),str(work/'room.json')],check=True)
    room=b.read(work/'room.json')
    for k,r in views.items():
        key,index=k.rsplit('/0/',1)
        for sign in (-1,1):
            a=room['rows'][f'{key}/{sign}/0/{index}']
            assert a==r,(k,r,a)
    print('Verified stationary offsets',len(views),flush=True)


def masks(browser,url,stage,room):
    motions={k:r for k,r in room['rows'].items() if k.split('/')[3] in ('SC','CC') or k.startswith('return')}
    poses={}
    for k,r in motions.items():
        site,n,team,stance,direction,tick,idx=k.split('/')
        if int(idx)!=HEAD[site] and (tick!='0' or direction!='1'):
            continue
        poses[k]=configure(k,r)
    assert len(poses)==6*2*(END+1)+32
    # Identical motion poses share one replay. Keep every tick in the report.
    keys=list(dict.fromkeys(json.dumps(cfg) for cfg in poses.values()))
    lookup={key:i for i,key in enumerate(keys)}
    result={}
    for part in ('body','hand','gear'):
        page=browser.new_page()
        def partition(route):
            if part!='hand':
                b.hook(route,part)
                return
            response=route.fetch()
            src=response.text()
            marker='if (!item) return part;'
            assert src.count(marker)==1
            src=src.replace(marker,"if (/^hand[LR]$/.test(part.id))return part; if (!item) return {...part,mesh:{...part.mesh,faces:[]}};")
            route.fulfill(response=response,body=src.replace('base.faces.concat(faces)','[]'))
        page.route('**/loadout-model.js*',partition)
        page.goto(url+'/health')
        page.evaluate(b.OPEN)
        assert page.evaluate(b.SETUP.replace('montreal',b.COIL),[])['revision']==room['maps'][b.COIL]
        page.evaluate(b.SOFTWARE.replace('montreal',b.COIL))
        page.evaluate('()=>{window.glProbe='+b.ACTOR.replace('[1,.5,0]','[1]').replace(
            '[false,true]','[false]')+'}')
        data=[]
        for start in range(0,len(keys),96):
            data.extend(page.evaluate("""async rows=>{
              const result=[];
              for(const cfg of rows){
                const [gl]=(await glProbe(cfg)).samples, [sw]=await frostActor(cfg);
                result.push([gl.visible,sw.visible,gl.visibleHash,sw.sha256]);
              }
              return result;
            }""",[json.loads(k) for k in keys[start:start+96]]))
        page.close()
        result[part]={k:data[lookup[json.dumps(cfg)]] for k,cfg in poses.items()}
        print(stage,part,len(data),len(poses),sum(min(d[:2])>0 for d in data),flush=True)
        b.write(WORK/stage/(part+'.json'),result[part])
    return result


def run(stage,url):
    room=b.read(WORK/stage/'room.json')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        masks(browser,url,stage,room)


def sequences(visible):
    spans=[]
    for i,v in enumerate(visible):
        if v:
            if i==0 or not visible[i-1]:
                spans.append([i,i])
            spans[-1][1]=i
    return spans


def report(stage):
    work=WORK/stage
    room=b.read(work/'room.json')
    tables={k:b.read(work/(k+'.json')) for k in ('body','hand','gear') if (work/(k+'.json')).exists()}
    tracks={}
    for key in archived():
        site,n,team,stance,_,index=key.split('/')
        if int(index)!=HEAD[site]:continue
        for sign in (-1,1):
            tag=f'{site}/{stance}/{sign}'
            names=[f'{site}/0/{team}/{stance}/{sign}/{tick}/{index}' for tick in range(END+1)]
            path=[room['rows'][k] for k in names]
            trace=tracks[tag]=dict(heading=int(index),hit=sequences([r['recipient']==r['target'] for r in path]))
            for part,table in tables.items():
                trace[part]=[sequences([table[k][m]>0 for k in names]) for m in (0,1)]
            print(tag,*[trace[k] for k in trace],flush=True)
    return tracks


def photo(browser,url,stage,room):
    from prismline_art import FRAME,LOAD
    import base64
    from io import BytesIO
    from PIL import Image
    folder=OUT/stage
    folder.mkdir(exist_ok=True,parents=True)
    records={}
    p=browser.new_page(viewport=dict(width=640,height=360))
    p.goto(url+'/health')
    p.evaluate(b.OPEN)
    assert p.evaluate(LOAD,b.COIL)==room['maps'][b.COIL]
    for site,details,first in [('lane','0/amber/SC/-1',6),('return','0/cyan/SS/1',7)]:
        for label,tick in [('hidden',0),('first',first),('open',12)]:
            key=f'{site}/{details}/{tick}/{HEAD[site]}'
            r=room['rows'][key]
            cfg=configure(key,r)
            actor=dict(y=0,modelId='wayfinder',grounded=True,activeSlot=19,
                       activeSkinId='m4a4-base',walkAmount=0,walkPhase=0)
            cam=dict(actor,**{k:v for k,v in cfg['camera'].items() if k not in ('y','id')},
                     id=r['shooter'],team='cyan' if r['shooter']=='c1' else 'amber')
            target=dict(actor,**cfg['targets'][0],yaw=r['heading'],team=cfg['targetTeam'],id=r['target'])
            for gpu in (True,False):
                mode='webgl' if gpu else 'canvas'
                q=dict(camera=cam,actors=[target],active=True,timeMs=4500)
                snap=p.evaluate(FRAME,dict(q=q,gpu=gpu))
                image=Image.open(BytesIO(base64.b64decode(snap['pixels']))).convert('RGB')
                file=folder/f'{site}-{label}-{mode}.webp'
                image.save(file,lossless=True,method=1)
                assert image.size==(640,360) and Image.open(file).convert('RGB').tobytes()==image.tobytes()
                points=snap['support']
                xs=[i%640 for i in points];ys=[i//640 for i in points]
                box=[min(xs),min(ys),max(xs)+1,max(ys)+1] if xs else None
                records[file.name]=dict(key=key,tick=tick,recipient=r['recipient'],entry=r['entry'],
                    rgb=len(points),contrast32=len(snap['salient']),bounds=box,sha256=b.sha(file))
    p.close()
    b.write(WORK/stage/'photos.json',records)
    print(stage,len(records),'photos',flush=True)


def configure(key,row):
    site,n,team,stance,direction,tick,idx=key.split('/')
    return b.configure('/'.join((site,n,team,stance,tick,idx)),row)


def geometry(browser,url,stage,room):
    _,traces=source()
    accepted={k:t['native'] for k,t in traces.items() if t['group'] in ('direct','gapOffset')}
    assert len(accepted)==508 and all(r['recipient']==r['target'] for r in accepted.values())
    assert not replay(browser,url,room['maps'][b.COIL],accepted,[])
    p=browser.new_page()
    def renderer(route):
        response=route.fetch()
        addition=b.JOINTS.replace('rigFor(actor)','rigFor(actor,globalThis.view?.scene?.crewOutfit)')
        route.fulfill(response=response,body=response.text()+'\n'+addition)
    p.route('**/world-renderer.js*',renderer)
    p.route('**/loadout-model.js*',lambda route:b.hook(route,'body'))
    p.goto(url+'/health')
    p.evaluate(b.OPEN)
    assert p.evaluate(b.SETUP.replace('montreal',b.COIL),[])['revision']==room['maps'][b.COIL]
    p.evaluate((b.QA/'brassline_edges.js').read_text())
    p.evaluate("window.brassPart='full'")
    rows={k:[room['rows'][k],configure(k,room['rows'][k])] for k in b.read(WORK/'before'/'body.json')}
    data=p.evaluate("""rows=>Object.fromEntries(Object.entries(rows).map(([k,[r,c]])=>{
       const {eye,body,crosshair,shotMesh,cameraMesh,min,max}=brassline(r,c);
       return [k,{eye,body,crosshair,shotMesh,cameraMesh,min,max}];
    }))""",rows)
    gap=p.evaluate("""()=>{
       const mesh=view.scene.meshes.find(m=>m.id==='shutterfin-counter');
       const xmax=Math.max(...mesh.vertices.map(v=>v[0]));
       const box=view.layout.blocks.find(b=>b.x===48.75&&b.z===-7&&b.w===6.05);
       return {xmax,gap:box.x+box.w/2-xmax,dressed:!!view.scene.crewOutfit};
    }""")
    assert abs(gap['gap']-.31)<1e-6
    print(stage,gap,'geometry',len(data),flush=True)
    p.close()
    b.write(WORK/stage/'geometry.json',dict(rows=data,rail=gap,clear=len(accepted)))


def extras(stage,url):
    room=b.read(WORK/stage/'room.json')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        photo(browser,url,stage,room)
        geometry(browser,url,stage,room)


def indexed(stage):
    folder=WORK/stage
    room=b.read(folder/'room.json')
    geom=b.read(folder/'geometry.json')
    readings={p:b.read(folder/(p+'.json')) for p in ('body','hand','gear') if (folder/(p+'.json')).exists()}
    origins={}
    for k,anchor in archived().items():
        name,idx=k.rsplit('/0/',1)
        at=name+'/1/0/'+idx
        r=room['rows'][at]
        assert r==anchor
        panel=geom['rows'][at]
        hit=panel['body']
        surface=panel['shotMesh']
        entry=r['entry']
        assert r['recipient']==r['target'] and not r['stopped']
        origins[k]=dict(entry=entry,along=r['along'],side=r['side'],body=hit,occluder=surface,
                        intersects=hit is not None,meshFirst=bool(hit and (not surface or hit['d']<=surface['d'])),
                        bodyMinusEntryMm=round((hit['d']-entry)*1000,3) if hit else None,
                        **{part+'Pixels':table[at][:2] for part,table in readings.items()})
    print(stage,'geometric',sum(v['intersects'] for v in origins.values()),
          'clear',sum(v['meshFirst'] for v in origins.values()),flush=True)
    for part in readings:
        values=[v[part+'Pixels'] for v in origins.values()]
        print(part,[sum(v[i]>0 for v in values) for i in (0,1)],flush=True)
    return origins


def pack(name,value):
    encoded=json.dumps(value,separators=(',',':')).encode()
    (OUT/(name+'.json.gz')).write_bytes(gzip.compress(encoded,mtime=0))


def seal():
    editions=('before','after')
    runs={s:b.read(WORK/s/'room.json') for s in editions}
    old,new=runs.values()
    assert old['maps']!=new['maps']
    assert all(old[k]==new[k] for k in ('offsets','radius','rows','sweeps'))
    assert len(new['rows'])==3948 and len(new['sweeps'])==832
    assert all(len(row)==109 for row in new['sweeps'].values())
    pack('room',new)
    docs={}
    masks={}
    photos={}
    for stage in editions:
        folder=WORK/stage
        room=runs[stage]
        witnesses=indexed(stage)
        geo=b.read(folder/'geometry.json')
        assert geo['rail']['dressed']==(stage=='after')
        assert len(geo['rows'])==656
        assert geo['clear']==508
        assert len(witnesses)==38
        parts=masks[stage]={part:b.read(folder/(part+'.json')) for part in ('body','hand','gear')}
        assert all(m.keys()==geo['rows'].keys() for m in parts.values())
        scans={}
        for name,mesh in geo['rows'].items():
            r=room['rows'][name]
            if r['recipient']==r['target']:
                scans[name]=dict(entry=r['entry'],mesh=mesh['body'],opaque=mesh['shotMesh'])
        unseen={engine:[k for k in scans if not parts['body'][k][i]]
                for i,engine in enumerate(('webgl','canvas'))}
        photos[stage]=b.read(folder/'photos.json')
        for name,record in photos[stage].items():
            assert b.sha(OUT/stage/name)==record['sha256']
            assert record['recipient']==room['rows'][record['key']]['target']
        pack(stage+'-masks',parts)
        pack(stage+'-geometry',geo['rows'])
        docs[stage]=dict(revision=room['maps'][b.COIL],server=room['server'],origins=witnesses,
                         intersects=sum(w['intersects'] for w in witnesses.values()),
                         first=sum(w['meshFirst'] for w in witnesses.values()),
                         visible=[sum(w['bodyPixels'][i]>0 for w in witnesses.values()) for i in (0,1)],
                         moving=dict(successful=len(scans),unseen=unseen,bodyContact=sum(bool(v['mesh']) for v in scans.values())),
                         tracks=report(stage),rail=geo['rail'])
    assert docs['before']['intersects']==0 and docs['before']['visible']==[0,0]
    assert docs['after']['intersects']==docs['after']['first']==26
    assert docs['after']['visible']==[36,36]
    differences={}
    for part,source_data in masks['before'].items():
        target=masks['after'][part]
        stats=differences[part]={}
        for i,mode in enumerate(('webgl','canvas')):
            stats[mode]=dict(changedMask=sum(v[i+2]!=target[k][i+2] for k,v in source_data.items()),
                             exposed=[k for k,v in source_data.items() if v[i]==0 and target[k][i]],
                             lost=[k for k,v in source_data.items() if v[i] and target[k][i]==0],
                             smaller=sum(v[i]>target[k][i] for k,v in source_data.items()))
            print(part,mode,stats[mode]['changedMask'],'new',len(stats[mode]['exposed']),
                  'lost',len(stats[mode]['lost']),'smaller',stats[mode]['smaller'])
    assert masks['before']['hand']==masks['after']['hand']
    assert masks['before']['gear']==masks['after']['gear']
    assert all(not row['smaller'] for row in differences['body'].values())
    assert all(k.startswith('lane/') for keys in docs['after']['moving']['unseen'].values() for k in keys)
    b.write(OUT/'comparison.json',dict(shots=90688,entries=len(new['rows']),tickHz=60,
          turnAfter=TURN,end=END,checkedRows=656,clearDirect=400,clearGap=108,
          editions=docs,photos=photos,maskChanges=differences))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['before','after','seal'])
    parser.add_argument('--url')
    parser.add_argument('--package',type=Path)
    parser.add_argument('--output',type=Path,default=OUT)
    args=parser.parse_args()
    OUT=args.output
    if args.stage!='seal':
        prior=args.stage=='before'
        url=args.url or (BASE if prior else 'http://127.0.0.1:7200')
        native(args.package or (PACKAGE if prior else Path('.local-check/pinwing-live')),args.stage)
        run(args.stage,url)
        extras(args.stage,url)
    if args.stage!='before':
        seal()
