"""Skythread. Published station routes and isolated Coil Market canopies."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
import brassline_routes as station
from goldspoke_nav import QA, read, save, require, run

prior=station.previous
ROOT=prior.ROOT
ARCHIVE=ROOT/'game/verification/arda-worlds'
WORK=prior.WORK=station.WORK=ROOT/'.local-check/skythread-nav'
PHASES=prior.PHASES

def native(phase,pub):
    path=WORK/phase
    path.mkdir(parents=True,exist_ok=True)
    prior.native(path,pub)
    station.cabinet(phase,pub)
    print('Street and cabinet',prior.compare(read(path/'station.json'),read(path/'camera.json')))
    prior.legacy(phase,pub)
    print('Original controls',prior.retained(phase))

def archived(stem):
    return json.loads(gzip.decompress((ARCHIVE/(stem+'.json.gz')).read_bytes()))

def keyset(d,letter='X'):
    return [k+'/'+str(i) for k,s in d['sweep'].items()for i,c in enumerate(s)if c==letter]

def coil(phase,pub):
    """Ask the published server to retain additional headings through both turns."""
    from pinwing_motion import archived as anchors
    d=WORK/'coil'/phase
    d.mkdir(parents=True,exist_ok=True)
    keys=keyset(archived('reedtip/routes/after-verts'))
    indices={8}
    for k in keys:
        i=int(k.split('/')[-1])
        indices.update([i-1,i,i+1])
    fixtures={}
    for k,r in anchors().items():
        site,n,team,stance,step,i=k.split('/')
        t=fixtures.setdefault('/'.join([site,n,team]),dict(world='tokyo',team=team,observer=r['source'][::2],
             target=r['goal'][::2],indices=[],sample=True,walk=True))
        t['indices']=sorted(set(t['indices'])|{int(i)}|(indices if site=='return' else set()))
    save(d/'fixtures.json',fixtures)
    code=(QA/'brassline_edges.cs').read_text()
    start=code.index('    foreach (int step in')
    code=code[:start]+'''    foreach (int direction in new[] { -1, 1 })
    for (int step=0;step<=51;step++)
'''+code[code.index('    {\n        var room',start):]
    code=code.replace('Math.Sign(step)','direction').replace('{stance}/{step}', '{stance}/{direction}/{step}')
    code=code.replace('for (int i = 0; i < Math.Abs(step); i++) p.Move(1.0 / 60, world);','''
        for(int i=0;i<step;i++){
            if(i==16)p.SetMovementInput(0,-direction,bearing,stance[0]=='C',false);
            p.Move(1.0/60,world);
        }''')
    code=code[:code.index('            if (!((i == 8')]+code[code.index('            var (dx, dz)'):]
    code=code.replace('throw new InvalidDataException($"Target at tangent {prefix}:{i}");',
                      'if((i==17 || i==106) && !reaches) continue; else throw new InvalidDataException();')
    (d/'room.cs').write_text(code)
    spec=(QA/'brassline_edges.csproj').read_text().replace('brassline_edges.cs','room.cs').replace(
        'BotNavigationChecks/RoomDamageReplay.cs',str(QA/'BotNavigationChecks/RoomDamageReplay.cs'))
    (d/'room.csproj').write_text(spec)
    run('dotnet','build',d/'room.csproj','-p:Publication='+str(pub),'--artifacts-path',d/'obj',
        '-c','Release','-o',d/'app','-v:q')
    run('dotnet',d/'app/BotNavigationChecks.dll',pub,d/'fixtures.json',d/'room.json')
    room=read(d/'room.json')
    ref=archived('pinwing/motion/room')
    require(room['sweeps']==ref['sweeps'] and room['offsets']==ref['offsets'],'movement sweeps')
    require(all(room['rows'][k]==r for k,r in ref['rows'].items()),'retained signed controls')
    require(all(room['rows'][k]['recipient']==room['rows'][k]['target'] for k in keys),'additional overlaps')
    run('node',QA/'skythread_routes.mjs',pub,d/'room.json',d/'depth.json')
    run('node',QA/'reedtip_routes.mjs',pub,d/'reedtip.json')
    if phase=='before':trial(pub)

def trial(pub):
    d=WORK/'coil/before'
    args=['node','--import',(QA/'skythread_routes.trial.mjs').as_uri()]
    run(*args,QA/'skythread_routes.mjs',pub,d/'room.json',d/'fit.json','trial')
    run(*args,QA/'reedtip_routes.mjs',pub,d/'fit-wide.json')

def inspect(phase,url,mode='full'):
    """Replay both renderers at the original heading, including one tick either side."""
    import re
    import pinwing_motion as motion
    b=motion.b
    root=WORK/'coil'/phase
    probe=read(root/'depth.json')
    room=read(root/'room.json')
    names=set(probe['rows'])
    for k in motion.archived():
        name,idx=k.rsplit('/0/',1)
        names.add(name+'/1/0/'+idx)
    if mode=='body':
        controls=set()
        for k in archived('pinwing/motion/room')['rows']:
            site,_,_,stance,direction,tick,idx=k.split('/')
            if stance in ('SC','CC') or site=='return':
                if int(idx)==motion.HEAD[site] or (tick=='0' and direction=='1'):
                    controls.add(k)
        require(len(controls)==656,'legacy active controls')
        names.update(controls)
        save(root/'controls.json',sorted(controls))
    poses={k:motion.configure(k,room['rows'][k]) for k in sorted(names)}
    js=(QA/'skythread_routes.trial.mjs').read_text()
    old,fit=[re.search("const "+var+"='(.*)';",js).group(1) for var in ('old','fit')]
    def pilot(route):
        res=route.fetch()
        require(res.text().count(old)==1,'yard source changed')
        route.fulfill(response=res,body=res.text().replace(old,fit))
    stats={}
    with b.sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for test in ('base','fit'):
            with browser.new_page() as page:
                if test=='fit':page.route('**/tokyo/umbrella-yard.js*',pilot)
                if mode=='body':page.route('**/loadout-model.js*',lambda route:b.hook(route,'body'))
                page.goto(url.rstrip('/')+'/health')
                page.evaluate(b.OPEN)
                if mode=='photos':
                    stats[test]=photos(root,page,probe,room,test)
                    continue
                require(page.evaluate(b.SETUP.replace('montreal',b.COIL),[])['revision']==room['maps']['tokyo'],'wrong server')
                sw=b.SOFTWARE.replace('montreal',b.COIL).replace('result.push({visible,',
                     'result.push({visible,centre:pick(raw,sw.w,sw.h),')
                page.evaluate('()=>{window.pick=(a,w,h)=>[[-1,-1],[0,-1],[-1,0],[0,0]].map(([x,y])=>a[(h/2+y)*w+w/2+x]);}')
                page.evaluate(sw)
                gl=b.ACTOR.replace('[1,.5,0]','[1]').replace('let count=0;',
                     'if(!clearDepth)sample.centre=pick(alpha,480,270);let count=0;')
                page.evaluate('()=>{window.glProbe='+gl+'}')
                result=stats[test]={}
                for start in range(0,len(poses),40):
                    rows=page.evaluate("""async configs=>{
                        let out=[];
                        for (const cfg of configs) {
                            const [gl]=(await glProbe(cfg)).samples,[sw]=await frostActor(cfg);
                            out.push({gl:{alpha:gl.visible,hash:gl.visibleHash,centre:gl.centre,full:gl.silhouette},sw});
                        }
                        return out;
                    }""",list(poses.values())[start:start+40])
                    result.update(zip(list(poses)[start:start+40],rows,strict=True))
                print(test,len(result),flush=True)
    save(root/(dict(full='active').get(mode,mode)+'.json'),stats)

def photos(root,page,probe,room,test):
    import base64,io
    from PIL import Image
    from prismline_art import FRAME,LOAD
    from pinwing_motion import configure
    require(page.evaluate(LOAD,'tokyo')==room['maps']['tokyo'],'photo build')
    visits={}
    folder=root/test
    folder.mkdir(exist_ok=True)
    for stance,t,i in [('SS',23,76),('CC',30,87)]:
        for tick in range(t-1,t+2):
            k=f'return/0/cyan/{stance}/1/{tick}/{i}'
            r=room['rows'][k]
            config=configure(k,r)
            fields=dict(y=0,modelId='wayfinder',grounded=True,activeSlot=19,activeSkinId='m4a4-base',
                        walkAmount=0,walkPhase=0)
            camera={**fields,**config['camera'],'id':r['shooter'],'team':'amber'}
            target=dict(fields,**config['targets'][0],yaw=r['heading'],team=config['targetTeam'],id=r['target'])
            q=dict(camera=camera,actors=[target],active=True,timeMs=4500)
            for gpu,driver in [(True,'webgl'),(False,'canvas')]:
                snap=page.evaluate(FRAME,dict(q=q,gpu=gpu))
                image=Image.open(io.BytesIO(base64.b64decode(snap['pixels']))).convert('RGB')
                name=f'{stance.lower()}-{tick}-{driver}.webp'
                path=folder/name
                image.save(path,lossless=True,method=1)
                require(Image.open(path).convert('RGB').tobytes()==image.tobytes() and image.size==(640,360),'still')
                visits[name]=dict(key=k,recipient=r['recipient'],pixels=len(snap['support']),
                    contrast32=len(snap['salient']),sha=hashlib.sha256(path.read_bytes()).hexdigest())
    return visits

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def digest(d):
    return sha(json.dumps(d,sort_keys=True,separators=(',',':')).encode())

def route_proof(packages):
    import pinion_routes as pin
    from goldspoke_nav import fingerprint
    walk=archived('claywing/routes/station')
    camera=archived('claywing/routes/camera')
    manual=archived('nutfall/routes/manual')
    flight=archived('pinion/routes/flight')
    raw={name:gzip.decompress((ARCHIVE/'pinion/routes'/(name+'.gz')).read_bytes()) for name in pin.FILES}
    for phase in PHASES:
        meta=packages[phase]
        stamps={k:meta[k] for k in ('server','mapRevision')}
        for name,d in [('station',dict(walk,**stamps)),('camera',camera),('bands',manual['line']),
                       ('inlay',manual['inlay']),('maneuver-native',dict(manual['native'],**stamps))]:
            require(meta[name]==digest(d),phase+' '+name)
        saved=meta['retained']
        stamp=saved['source']
        require(stamp['serverSha256']==meta['server'] and stamp['mapRevision']==meta['mapRevision'],'bird stamp')
        restored=pin.baseline_bytes(raw,dict(before=stamp,after=pin.receipt(raw)))
        flight['report']['mapRevision']=stamp['mapRevision']
        require(pin.receipt(restored)==stamp and fingerprint(flight)==saved['flight'],'clockwork controls')
    return dict(walk=prior.compare(walk,camera),turn=station.native(manual['native']),
        cabinet=station.check(manual['line']),bird=pin.inspect(raw)['botGoals'])

def route_stamps():
    packages={}
    for p in PHASES:
        folder=WORK/p
        walk=read(folder/'station.json')
        m=packages[p]=dict(server=walk['server'],mapRevision=walk['mapRevision'],retained=prior.retained(p))
        for name in ('station','camera','bands','inlay','maneuver-native'):
            m[name]=digest(read(folder/(name+'.json')))
    return packages

def coverage(ledger,names):
    result={}
    for mode,count,hashfield in [('gl','alpha','hash'),('sw','visible','sha256')]:
        items=[(ledger['base'][k][mode],ledger['fit'][k][mode]) for k in names]
        require(all(d[count]>=a[count] for a,d in items),'decreased area')
        result[mode]=dict(
             total=len(items),minBefore=min(a[count] for a,d in items),minAfter=min(d[count] for a,d in items),
             visibleBefore=sum(a[count]>0 for a,d in items),visibleAfter=sum(d[count]>0 for a,d in items),
             larger=sum(a[count]<d[count] for a,d in items),changed=sum(a[hashfield]!=d[hashfield] for a,d in items),
             centreBefore=sum(any(a['centre']) for a,d in items),centreAfter=sum(any(d['centre']) for a,d in items))
    return result

def screen_stats(controls,body,active,depth):
    ref=archived('pinwing/motion/room')
    old=archived('reedtip/edges/after-masks')['body']
    names=depth['cases']
    require(len(controls)==656 and set(controls)==set(old),'original controls')
    outcomes=[]
    for k in controls:
        a=body['base'][k]
        require([a['gl']['alpha'],a['sw']['visible'],a['gl']['hash'],a['sw']['sha256']]==old[k],k)
        r=ref['rows'][k]
        if r['recipient']==r['target']:outcomes.append(k)
    require(len(outcomes)==430,'original successful directions')
    baseline=coverage(body,controls)
    accepted=coverage(body,outcomes)
    require(all(v['minBefore']>0 and v['minAfter']>0 for v in accepted.values()),'missing target')
    edges=coverage(body,names)
    require(all(v['minBefore']>0 and not v['changed'] for v in edges.values()),'exact edges')
    return dict(original=baseline,accepted=accepted,edge=edges,allNeighbours=coverage(body,depth['rows']),
             equipped=coverage(active,names),equippedAndControls=coverage(active,active['base']))

def geometry(depth,fit,wide,trial):
    recorded=archived('reedtip/routes/after-verts')
    keys=keyset(recorded)
    require(keys==depth['cases']==fit['cases'] and len(keys)==30,'prior set')
    require(wide==recorded,'Reedtip baseline')
    for k in ('market','open','blocked','controls','counterControls','edges','triangles'):
        require(wide[k]==trial[k],'kitchen guard '+k)
    require(not trial['blocked'] and sum(trial['open'].values())==546,'open controls')
    require(all(trial['sweep'][k]==s.replace('X','+') for k,s in wide['sweep'].items()),'retained stops')
    require(len(depth['rows'])==len(fit['rows'])==180,'witnesses')
    through=[];ahead=[];spare=[];level=0
    for k,d in depth['rows'].items():
        r=d['native']
        require(r==fit['rows'][k]['native'],'changed shot')
        require(r['stopped']==bool(fit['rows'][k]['shot']['before']),'trial alignment')
        if k not in keys:continue
        shot=d['shot']
        camera=d['camera']
        require(not r['stopped'] and r['recipient']==r['target'],'damage result')
        for row in (shot,camera):
            require([h[:3] for h in row['before']]==[['tokyo-umbrella-yard',face,'kasaTimber']for face in (301,302)],'jamb pair')
        require(shot['actor'][0]=='torso' and shot['actorDepth']>shot['staticDepth'],'behind wood')
        require(not fit['rows'][k]['camera']['before'],'optical depth')
        front,back=shot['before']
        through.append((back[3]-front[3])*1000)
        ahead.append((r['entry']-shot['staticDepth'])*1000)
        spare.append((45.36-front[5])*1000)
        level+=bool(camera['actor'])
    def bounds(vals):return [round(val,6) for val in (min(vals),max(vals))]
    require(min(spare)>0 and max(spare)<1.5 and level==15,'grazes')
    stats={}
    for stage,v in [('base',depth),('fit',fit)]:
        s=''.join(v['chart'].values())
        require(len(s)==90688,'server replay')
        stats[stage]={c:s.count(c)for c in '+X#-?'}
    require(stats['base']=={'+':11534,'X':30,'#':78320,'-':0,'?':804},'native outcome count')
    require(all(fit['chart'][k]==s.replace('X','+') for k,s in depth['chart'].items()),'all native outcomes')
    return dict(woodMm=bounds(through),aheadOfCylinderMm=bounds(ahead),clearanceMm=bounds(spare),
        historical=wide['totals'],allNative=stats,levelActor=level,slopingActor=len(keys))

FILES=('active','body','controls','depth','fit','reedtip','fit-wide','photos')
def audit(dest,packages,stamps):
    saved={}
    for name in FILES:
        raw=station.uncompress(dest,name)
        require(stamps[name]==sha(raw),'trace '+name)
        saved[name]=json.loads(raw)
    geometric=geometry(saved['depth'],saved['fit'],saved['reedtip'],saved['fit-wide'])
    masks=screen_stats(*(saved[n]for n in ('controls','body','active','depth')))
    for edition,images in saved['photos'].items():
        require(len(images)==12,'photo count')
        for file,record in images.items():
            r=saved['depth']['rows'][record['key']]['native']
            require(r['recipient']==record['recipient'] and record['pixels']>0,'visible actor')
            require(sha((dest/edition/file).read_bytes())==record['sha'],'photo '+file)
    return dict(packages=packages,stamps=stamps,rose=route_proof(packages),
                coil=dict(geometry=geometric,masks=masks))

def seal(dest):
    dest.mkdir(parents=True,exist_ok=True)
    root=WORK/'coil/before'
    stamps={}
    for name in FILES:
        raw=(root/(name+'.json')).read_bytes()
        stamps[name]=sha(raw)
        (dest/(name+'.json.gz')).write_bytes(gzip.compress(raw,mtime=0))
    for edition,images in read(root/'photos.json').items():
        (dest/edition).mkdir(exist_ok=True)
        for file in images:
            (dest/edition/file).write_bytes((root/edition/file).read_bytes())
    packages=route_stamps()
    room=read(root/'room.json')
    require(room['server']==packages['before']['server'] and len(room['rows'])==89884,'Coil stamp')
    packages['before']['coil']=dict(revision=room['maps']['tokyo'],roomSha256=sha((root/'room.json').read_bytes()),
                                   signedRows=len(room['rows']))
    save(dest/'comparison.json',audit(dest,packages,stamps))
    verify(dest)

def verify(dest):
    data=read(dest/'comparison.json')
    require(audit(dest,data['packages'],data['stamps'])==data,'archive mismatch')
    print('Verified Rosevault routes',data['rose'])
    print('Verified isolated fit',data['coil']['geometry'])

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op in PHASES:native(op,arg)
    elif op=='coil':coil(sys.argv[3],arg)
    elif op=='trial':trial(arg)
    elif op=='inspect':inspect(sys.argv[3],sys.argv[2],*sys.argv[4:])
    elif op=='seal':seal(arg)
    elif op=='verify':verify(arg)
    else:raise ValueError(op)
