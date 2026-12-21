"""Check Foldsignal against Echofoil, including both ends of the parcel crossing."""
import argparse
from pathlib import Path
from urllib.request import urlopen
from unittest.mock import patch
from hashlib import sha256

import echofoil_checks as prior
import towline_checks as yard
import raincurl_checks as coil
from echofoil_checks import (
    BOTH, HERE, benchmark, bridge, entrance_report, crossing_report, digest,
    entrances, goldrim, pier, read, release, save, sync_playwright, tools, trips,
)
from echofoil_draw import static_check

PREVIOUS=HERE.parent/'verification/arda-worlds/echofoil'
WORLD='tokyo'
POST='assets/worlds/tokyo/postmark.js'
ADDED='assets/worlds/tokyo/foldsignal.js'
CHANGED={POST,'client.js',prior.STAGE}
EDITION=('Echofoil','Foldsignal')


def inventory(root,tag,url):
    # Both builds include the sky and log modules. Capture each source directly.
    prior.extra_file(root,tag,url)
    path=root/(tag+'-extra.json')
    row=read(path)
    for key in ((POST,prior.ADDED) if tag=='before' else (POST,ADDED)):
        with urlopen(url+'/'+key,timeout=12) as response:
            row[key]=sha256(response.read()).hexdigest()
    save(path,row)


def native(root,folders,i):
    with patch.object(yard,'EDITIONS',EDITION):
        yard.captures(root,folders,i)


TRACK="""async ({arms})=>{
    const {SoloCamera}=await import('/solo-camera.js');
    window.cornerEye=(await import('/movement-stance.js')).eyeHeight;
    const map=await (await fetch('/api/arena?world=tokyo')).json();
    await view.setArena(map);
    const samples=[];
    for(const {reverse,approach} of arms){
        const player=new SoloCamera(map,approach);
        const camera={id:'observer',x:player.x,y:player.y,z:player.z,yaw:player.yaw,crouching:false};
        player.setKey('KeyW',true);
        const marks=[];
        for(let tick=1;tick<=100;tick++){
            player.step(1/60);
            if(![14,35,52,70,92].includes(tick))continue;
            const d=Math.hypot(player.x-camera.x,player.z-camera.z);
            if(Math.abs(d-tick/10)>.002)throw Error('Blocked courier approach at '+tick);
            marks.push({tick,x:player.x,y:player.y,z:player.z});
        }
        samples.push({reverse,camera,marks});
    }
    return {revision:map.mapRevision,samples};
}"""


def depth(root,tag,url):
    arms=[item for item in read(root/(tag+'-crossings.json')) if item['world']==WORLD]
    assert len(arms)==2 and {arm['reverse'] for arm in arms}=={False,True}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url+'/health')
        page.evaluate(pier.view.OPEN)
        scene=page.evaluate(coil.GEOMETRY,WORLD)
        runs=page.evaluate(TRACK,dict(arms=arms))
        assert scene['revision']==runs['revision']
        rows=[]
        for arm in runs['samples']:
            camera=arm['camera']
            targets=[dict(mark,crouching=low) for mark in arm['marks'] for low in (False,True)]
            for team in ('cyan','amber'):
                cfg=dict(targets=targets,camera=camera,targetTeam=team,model='fitter',slot=18)
                for zoom in (1,2):
                    # Match the walk cycle and heading to the travel direction on each ramp.
                    script=(pier.view.DEPTH.replace('337.5,',f'{337.5*zoom},')
                            .replace('{x,z,crouching} of targets','{x,z,tick,crouching} of targets')
                            .replace('yaw:1.31','yaw:camera.yaw').replace('walkPhase:.81','walkPhase:tick*.24'))
                    assert 'walkPhase:tick*.24' in script and 'yaw:camera.yaw' in script
                    assert 'tick,crouching} of targets' in script and f'4500,{337.5*zoom},' in script
                    masks=page.evaluate(script,cfg)['samples']
                    rows.append(dict(reverse=arm['reverse'],team=team,zoom=zoom,masks=masks))
        save(root/(tag+'-bridge.json'),dict(scene=scene,track=runs,rows=rows))
        print(tag,'Coil Market depth comparisons',sum(len(row['masks']) for row in rows),flush=True)


def market(root,folders,i):
    out=root/'market'
    out.mkdir(exist_ok=True)
    package,tag=folders[i],BOTH[i]
    bot=root/(tag+'-bot/BotNavigationChecks.dll')
    assert (bot.parent/'PrismYard.Server.dll').read_bytes()==(package/'PrismYard.Server.dll').read_bytes()
    for test in ('return','sight'):
        tools.invoke('dotnet',bot,'--coil-'+test,package,out/(tag+'-'+test+'.json'))
    dest=out/(tag+'-bin')
    tools.invoke('dotnet','build',HERE/'ParallaxArrivals/Parallax.csproj','-c','Release',
                 '--artifacts-path',out/(tag+'-obj'),'-o',dest,'-p:GameDir='+str(package),'-v:q')
    binary=dest/'BotNavigationChecks.dll'
    tools.invoke('dotnet',binary,package,out/tag,EDITION[i],'coil')
    tools.invoke('dotnet',binary,'--coil-walk',package,out/(tag+'-walk.json'))
    tools.invoke('dotnet',binary,'--coil-couriers',package,out/(tag+'-coil'),EDITION[i])


def circuits(root,load,revisions,hashes):
    import gzip
    import json
    signatures={}
    def paired(name):
        samples=[]
        for i,tag in enumerate(BOTH):
            prefix='market/'+tag+'-'
            if name=='coil-tracks':
                row=json.loads(gzip.decompress((root/(prefix+name+'.json.gz')).read_bytes()))
            else:
                row=load(prefix+name)
            if 'release' in row:
                assert row.pop('release')==EDITION[i]
            assert row.pop('revision' if 'revision' in row else 'mapRevision')==revisions[i]
            if name not in ('coil-contact','coil-parked'):
                assert row.pop('serverSha256')==hashes[i]
            if 'race' in row:
                assert row['race'].pop('mapRevision')==revisions[i]
            samples.append(row)
        assert samples[0]==samples[1],name
        signatures[name]=digest(samples[0])
        return samples[1]

    paths=paired('return')
    assert paths==paired('coil-returns')
    trips=paths['trips']
    assert {(t['team'],t['crouch']) for t in trips}=={(k,b) for k in ('cyan','amber') for b in (False,True)}
    assert all(not t['replans'] and t['spawnError']<=.002 for t in trips)
    totals={key:sum(len(t[key]) for t in trips) for key in ('routes','crossings','rooms','views','sight')}
    assert [len(r['turns']) for r in paths['bots']]==[13,13]
    rays=paired('sight')
    assert len(rays['motion'])==len(rays['shelters'])==16
    assert not any(r[d]['tickZero']['ray']['pulseReaches'] for r in rays['motion']
                   for d in ('cyanToAmber','amberToCyan'))
    seats=paired('coil-seats')
    checks=[r for group in seats['protections'] for r in group['matrices']]
    assert len(checks)==4 and all(r['lines']==r['pulses']==[0]*8 for r in checks)
    doors=[d for r in seats['doorReturns'] for d in r['doors']]
    assert len(doors)==416 and max(d['returnError'] for d in doors)<=.002
    tracks=paired('coil-tracks')['tracks']
    assert len(tracks)==32 and sum(map(len,tracks.values()))==23746
    opening=paired('coil-openings')
    assert len(opening['contacts'])==128
    for key in ('coil-parked','coil-contact'):
        assert len(paired(key)['assignments'])==12
    walks=paired('walk')['paths']
    assert len(walks)==32 and all(len(r['sequence'])==10 and r['returnError']<=.0021 for r in walks)
    couriers=paired('coil-couriers')['results']
    assert len(couriers)==16 and all(len(r['legs'])==10 for r in couriers)
    visits=[r for r in load('after-motion')['visits'] if r['world']==WORLD]
    pursuits=[r for r in load('after-chase')['runs'] if r['world']==WORLD]
    assert len(visits)==160 and len(pursuits)==16 and not any(r['contacts'] for r in visits+pursuits)
    local=next(r for r in load('after-routes')['worlds'] if r['world']==WORLD)
    sight=[r for r in load('after-directions')['recordings'] if r['Key']==WORLD]
    from base64 import b64decode
    clear=sum(k.bit_count() for r in sight for k in b64decode(r['rays']))
    assert len(sight)==2 and clear==40476
    return dict(totals,sha256=signatures,patrolTurns=26,courierLegs=160,shelterWalks=16,
                directedStarts=256,exposed=0,doorReturns=len(doors),paths=32,positions=23746,
                approaches=320,races=opening['race']['summary'],sightSamples=92160,clear=clear,
                cover=local,visits=tools.summarise(visits),pursuits=tools.pursuit(pursuits))


def delivery(load,folders,old):
    served,sets,catalogs={},[],[]
    for tag,folder in zip(BOTH,folders,strict=True):
        web=folder/'wwwroot'
        files={p.relative_to(web).as_posix():sha256(p.read_bytes()).hexdigest()
               for p in web.rglob('*') if p.is_file()}
        sets.append(files)
        data=load(tag+'-catalog')
        served[tag]=data.pop('served')|load(tag+'-resources')|load(tag+'-extra')|load(tag+'-plates')
        assert CHANGED<=served[tag].keys()
        assert all(files[k]==v for k,v in served[tag].items())
        catalogs.append(data)
    a,b=sets
    assert a.keys()<=b.keys() and ADDED in served['after']
    added=sorted(b.keys()-a.keys())
    changed=sorted(k for k in a if a[k]!=b[k])
    plates=set(load('before-plates'))
    assert plates==set(load('after-plates'))
    assert plates=={f'assets/sector-atlas/23-{k}-now.webp' for k in ('crew','front')}
    assert set(added)=={ADDED+s for s in ('','.gz','.br')}
    assert set(changed)==plates|{k+s for k in CHANGED for s in ('','.gz','.br')}
    left,right=catalogs
    assert left['layout']==right['layout'] and digest(right['layout'])==old['layout']
    assert left['versions']=={k:v[1] for k,v in old['revisions'].items()}
    assert left['versions'].keys()==right['versions'].keys()
    revisions={k:[v,right['versions'][k]] for k,v in left['versions'].items()}
    assert [k for k,(v,w) in revisions.items() if v!=w]==[WORLD]
    return revisions,catalogs,dict(files=len(b),added=added,changed=changed),served


def panel_clearance(package,geometry):
    from subprocess import check_output
    from json import loads
    # Generate only the additions, independent of the map renderer. Constrain
    # each pier marking to its own existing collision box.
    js="""import {mesh} from './assets/depot/geometry.js';
          import {foldsignal} from './assets/worlds/tokyo/foldsignal.js';
          const m=mesh('additions');
          for(const side of [-1,1])foldsignal(m,side);
          console.log(JSON.stringify({faces:m.faces.length,vertices:m.vertices}));"""
    web=package/'wwwroot'
    data=loads(check_output(['node','--input-type=module','-e',js],cwd=web))
    points=data['vertices']
    old,new=geometry['coil']['frontlineDispatch']
    assert data['faces']==new[0]-old[0] and len(points)==new[2]-old[2]
    blocks=read(web/'assets/maps/tokyo.json')['blocks']
    piers={b['id']:b for b in blocks if b['kind']=='pillar' and b['id'].endswith('-pier')}
    assert len(piers)==4
    pier_top=max(b['h'] for b in piers.values())
    signs,high={k:[] for k in piers},[]
    for x,y,z in points:
        if y>pier_top:
            high.append(y)
            continue
        match,=[(k,b) for k,b in piers.items() if abs(x-b['x'])<=b['w']/2 and abs(z-b['z'])<=b['d']/2]
        k,b=match
        assert 0<y<=b['h']
        signs[k].append(min(b['w']/2-abs(x-b['x']),b['d']/2-abs(z-b['z'])))
    return dict(vertices=len(points),overheadMinimumM=round(min(high),5),
                sideInsetsMm={k:round(min(v)*1000,2) for k,v in signs.items()})


def geometry(load,catalogs,revisions,baseline):
    sessions=[load(tag+'-bridge') for tag in BOTH]
    meshes=[]
    for i,(session,data) in enumerate(zip(sessions,catalogs,strict=True)):
        scene=session['scene']
        assert scene.pop('revision')==session['track'].pop('revision')==revisions[i]
        meshes.append({row[0]:row[1:] for row in scene.pop('details')})
        for row in data['meshes'].values():
            row.pop('details')
        assert scene==data['meshes'][WORLD]
    before,after=meshes
    assert len(before)==len(after)==45 and before.keys()==after.keys()
    assert [k for k in before if before[k]!=after[k]]==['frontline-dispatch']
    old,new=(data['meshes'] for data in catalogs)
    assert old==baseline['unchanged'] and [k for k in old if old[k]!=new[k]]==[WORLD]
    assert {k for k in old[WORLD] if old[WORLD][k]!=new[WORLD][k]}=={'faces','data'}
    dispatch=[x['frontline-dispatch'] for x in meshes]
    added=dispatch[1][0]-dispatch[0][0]
    assert added>0 and added==new[WORLD]['faces']-old[WORLD]['faces']
    totals={k:sum(row[k] for row in new.values()) for k in ('faces','meshes','instances')}
    return dict(totals=totals,unchanged={k:v for k,v in new.items() if k!=WORLD},coil=dict(
        before=old[WORLD],after=new[WORLD],frontlineDispatch=dispatch,additionalFaces=added))


def depth_report(load):
    a,b=[load(tag+'-bridge') for tag in BOTH]
    assert a['track']['samples']==b['track']['samples']
    assert a['rows']==b['rows']
    rows=a['rows']
    assert {(r['reverse'],r['team'],r['zoom']) for r in rows}=={
        (rev,t,z) for rev in (False,True) for t in ('cyan','amber') for z in (1,2)}
    masks=[s for r in rows for s in r['masks']]
    assert len(masks)==240 and all(s['visible']>0 for s in masks)
    assert all(len(r['masks'])==30 for r in rows)
    assert {s['tier'] for s in masks}=={1,.5,0} and {s['crouching'] for s in masks}=={False,True}
    groups=[]
    for row in rows:
        subset=row['masks']
        groups.append(dict(reverse=row['reverse'],team=row['team'],zoom=row['zoom'],
                           visibleHashes=digest([s['visibleHash'] for s in subset]),
                           fullHashes=digest([s['fullHash'] for s in subset]),
                           visiblePixels=[s['visible'] for s in subset if s['tier']==1],
                           fullPixels=[s['silhouette'] for s in subset if s['tier']==1]))
    return dict(masks=len(masks),sha256=digest(rows),positions=b['track']['samples'],groups=groups,
                minimumVisible=min(s['visible'] for s in masks),
                partial=sum(s['visible']!=s['silhouette'] for s in masks))


def display(root,urls):
    static_check(urls[1],urls[0],root/'static.json')
    static_check(urls[1],urls[0],root/'coil-repeat.json',only=[WORLD],compare_poses=root/'coil-poses.json')
    tools.run('frontline_lighting_check',urls[1],'--output',root/'lighting.json')


def timings(load):
    from statistics import median
    summary=yard.benchmark_report(load)
    for i,pair in enumerate(summary['pairs']):
        for tag in BOTH:
            times=load(f'pair-{i}-{tag}')['times']
            local,=[r for r in times if r['world']==WORLD]
            pair[tag].update(coilWallMs=local['wallMs'],coilCpuMs=local['cpuMs'])
    for tag in BOTH:
        for key in ('coilWallMs','coilCpuMs'):
            summary['medians'][tag][key]=round(median(p[tag][key] for p in summary['pairs']),4)
    return summary


def render_report(load,revisions,baseline):
    raw,lights=load('static'),load('lighting')['worlds']
    fixed=raw['sectors']
    assert len(fixed)==len(lights)==24
    assert {s['revision'] for s in fixed}=={p[1] for p in revisions.values()}
    assert {s['world']:s['revision'] for s in lights}=={k:v[1] for k,v in revisions.items()}
    assert all(s['differences']==0 and s['reference']==s['candidate'] for s in fixed)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0 for s in lights for h in s['headings'])
    assert sum(s['frames'] for s in fixed)==480 and sum(len(s['headings']) for s in lights)==48
    assert all(s['residency']['visible'] and s['residency']['focused'] for s in fixed)
    assert len(next(s for s in fixed if s['name']=='Rosevault')['residency']['tiles'])==8
    repeat=load('coil-repeat')['sectors'][0]
    pair=load('coil-poses')['sectors'][0]
    sector=next(s for s in fixed if s['revision']==revisions[WORLD][1])
    assert [pair['before'],pair['after']]==revisions[WORLD]
    assert repeat['candidate']==repeat['reference']==sector['candidate']==pair['finalAtFinal']
    assert pair['previousAtPrevious']==pair['previousAtFinal'] and pair['finalAtFinal']==pair['finalAtPrevious']
    assert pair['beforeCameras']==pair['afterCameras'] and repeat['differences']==0
    totals={k:sum(s['candidate'][k] for s in fixed) for k in ('draws','ranges','vertices')}
    for key in totals:
        assert totals[key]-baseline['submissions'][key]==pair['finalAtFinal'][key]-pair['previousAtPrevious'][key]
    return dict(browser=raw['browser'],submissions=totals,coil=sector,comparison=pair,
                lighting=next(s for s in lights if s['world']==WORLD),alternating=timings(load))


def verify(root,folders):
    def load(name):
        value=read(root/(name+'.json'))
        if name in ('before-nav','after-nav'):
            assert {r['world'] for r in value['results']}==set(revisions)
            value['results'].sort(key=lambda row:row['world'])
        return value
    old=read(PREVIOUS/'checks/regression.json')
    revisions,catalogs,assets,served=delivery(load,folders,old)
    hashes=[sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest() for folder in folders]
    assert hashes[0]==old['assemblies']['after']
    baseline=dict(old,motion={'after':old['motion']},chase={'after':old['chase']})
    result=goldrim.gameplay(root,load,revisions,hashes,baseline)
    for key in ('sightSha256','openingsSha256','moving','worlds','starts','cover','openings'):
        assert result[key]==old[key],key
    result.update(assets=assets,served=served,assemblies=dict(zip(BOTH,hashes)),revisions=revisions,
                  layout=old['layout'],geometry=geometry(load,catalogs,revisions[WORLD],old['geometry']))
    paths=load('paths')
    assert len(paths)==286 and sum(r['matchingFrames'] for r in paths)==196788
    assert load('progress')['total']==98
    for name in ('walks','exit'):
        a,b=[(root/f'{tag}-{name}.txt').read_bytes() for tag in BOTH]
        assert a==b and (name!='walks' or b'22 walks, 76 stops, 9002 matching camera frames' in a)
    result['server']=release.method_report(root,folders,hashes)
    assert result['server']['methods']==old['server']['methods']
    result['wire']=prior.wire(load,hashes,revisions,old['wire'])
    with patch.object(yard,'EDITIONS',EDITION):
        result['breakwater']=yard.local_report(load,folders,hashes,revisions['harbor'])
    result['coil']=circuits(root,load,revisions[WORLD],hashes)
    result['coil']['depth']=depth_report(load)
    result['coil']['panels']=panel_clearance(folders[1],result['geometry'])
    result.update(pier.controls(load,revisions['harbor']))
    assert all(r['waitingRoom']['profileStatus']==200 and r['waitingRoom']['roomAfterClosingExplore']=='silent'
               for r in result['audio'].values())
    result['breakwater']['entrySound']={tag:load(tag+'-silent') for tag in BOTH}
    for rows in result['breakwater']['entrySound'].values():
        assert [(item['bed'],item['steps']) for item in rows]==[(False,False),(True,False),(False,True),(True,True)]
        for item in rows:
            assert item['context']==(item['bed'] or item['steps'])
            assert (item['ambient']>0)==item['bed'] and item['requestMs']>=0
    result['mobile']=prior.history.verify_mobile(root,load,old['mobile'])
    result['atlas']=prior.history.verify_atlas(root,load,old['atlas'])
    result['crossings']=crossing_report(load,old['crossings'])
    result['entrances']=entrance_report(load,revisions,old['entrances'])
    result['rendering']=render_report(load,revisions,old['rendering'])
    floors=sum(s['floorSamples'] for s in load('static')['sectors'])
    assert floors==old['floorChecks']
    result.update(light=48,static=480,floorChecks=floors,guidedWalks=22,stops=76,guidedFrames=9002,
                  directedPaths=286,pairedFrames=196788,walkProgress=98)
    (root/'verified').mkdir(exist_ok=True)
    save(root/'verified/regression.json',result)
    print('Passed',result['moving'],result['coil']['depth']['masks'],'bridge masks')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('before','after','scratch'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--old',default='http://127.0.0.1:5081')
    parser.add_argument('--new',default='http://127.0.0.1:7343')
    parser.add_argument('--suite',choices=('all','native','benchmark','browser','verify'),default='all')
    args=parser.parse_args()
    root=args.scratch.resolve()
    root.mkdir(parents=True,exist_ok=True)
    folders=[args.before.resolve(),args.after.resolve()]
    urls=[args.old,args.new]
    if args.suite in ('all','native'):
        for i in range(2):
            native(root,folders,i)
            market(root,folders,i)
    if args.suite in ('all','benchmark'):
        benchmark(root,folders)
    if args.suite in ('all','browser'):
        prior.atlas_files(root,folders,urls)
        for tag,folder,url in zip(BOTH,folders,urls):
            inventory(root,tag,url)
            release.browser(root,folder,tag,url)
            trips(root,tag,url)
            bridge.traverse(root,tag,url)
            for mode in ('webgl','canvas'):
                entrances(root,tag,url,mode)
            depth(root,tag,url)
        display(root,urls)
    if args.suite in ('all','verify'):
        verify(root,folders)
