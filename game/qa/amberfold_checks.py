"""Verify Rosevault’s approaches, room shots and all 24 worlds against Raincurl."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from urllib.request import urlopen

from bowline_checks import BOTH, digest, fields, tools, sync_playwright
from brineglass_checks import GEOMETRY
from claywing_checks import rose, outcomes
from raincurl_checks import read, save
from seedrise_checks import native

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'verification/arda-worlds/raincurl'
WORLD = 'yerevan'
GEOMETRY = GEOMETRY.replace('harbor', WORLD)
EDITIONS = ('Raincurl', 'Amberfold')


def arena_shapes(root, package, tag, url):
    def get(route):
        with urlopen(url+'/'+route,timeout=12) as response:
            return response.read()

    catalog = json.loads(get('api/worlds'))['worlds']
    assert len(catalog)==24 and json.loads(get('health'))['status']=='ok'
    paths = ('client.js','depot-renderer.js','frontline-tour.js','assets/worlds/yerevan/fourfold.js','assets/frontline-art.js',
             'assets/frontlines.json','arena.js','world-renderer.js')
    hashes = {}
    for path in paths:
        raw = get(path)
        assert raw==(package/'wwwroot'/path).read_bytes(), path
        hashes[path] = sha256(raw).hexdigest()
    layouts, meshes = {}, {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page = browser.new_page()
        page.goto(url+'/health')
        for entry in catalog:
            world = entry['key']
            scene = page.evaluate(GEOMETRY, world)
            layout = json.loads(get('api/arena?world='+world))
            assert scene.pop('revision') == entry['mapRevision'] == layout.pop('mapRevision')
            layouts[world] = digest(layout)
            meshes[world] = scene
    versions = {c['key']:c['mapRevision'] for c in catalog}
    save(root/(tag+'-catalog.json'), dict(versions=versions,layout=layouts,served=hashes,meshes=meshes))
    print(tag, len(meshes), 'combat scenes', meshes[WORLD]['faces'], 'Rosevault faces')


# At a five-metre approach, A7 was the original recipient. Leave all fourteen
# bystanders in place while measuring the pixels contributed by the new victim.
OCCUPIED = """async ({spawns, offsets}) => {
    const {SoftwareWorld}=await import('/world-renderer.js');
    const {worldTriangles}=await import('/depot-renderer.js');
    const sw=new SoftwareWorld(worldTriangles(view.scene,'yerevan'));
    const canvas=document.createElement('canvas');
    canvas.width=480; canvas.height=270;
    const ctx=canvas.getContext('2d',{willReadFrequently:true});
    const gl=view.depot, rows=[];
    for(const modelId of ['wayfinder','fitter','signal']){
        const others=[];
        for(const [team,teamSeats] of Object.entries(spawns)){
            teamSeats.slice(1).forEach((p,i)=>others.push({...p,id:team[0]+(i+2),team,modelId,y:0,
                activeSlot:19,grounded:true,crouching:false,walkAmount:0,walkPhase:0}));
        }
        if(others.length!==14)throw Error('incomplete roster');
        for(const range of offsets)for(const low of [false,true])for(const crouching of [false,true]){
            const yaw=range===.108 ? Math.atan2(range,5):Math.asin(range/5);
            const camera={id:'c1',team:'cyan',x:-2,y:0,z:12,yaw,crouching:low};
            const rival={...others.find(p=>p.id==='a7'),id:'a1',x:-2,z:17,yaw:Math.PI,crouching};
            const row={modelId,range,low,crouching};
            for(const [name,renderer] of [['webgl',gl],['canvas',sw]]){
                const image=players=>{
                    renderer.stillReady=false; renderer.lastView=null;
                    ctx.clearRect(0,0,480,270);
                    renderer.draw(ctx,camera,players,yaw,4500,337.5,cornerEye(camera),[],view.floorAt.heightAt);
                    return new Uint32Array(ctx.getImageData(0,0,480,270).data.buffer);
                };
                const a=image(others), b=image([...others,rival]);
                let changed=0;
                for(let i=0;i<a.length;i++)if(a[i]!==b[i])changed++;
                row[name]=changed;
            }
            rows.push(row);
        }
    }
    if(gl.gl.getError())throw Error('WebGL error');
    return rows;
}"""


def occupied(root, package, tag, url):
    from goldspoke_checks_masks import OPEN, SETUP
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page = browser.new_page()
        page.goto(url+'/health')
        page.evaluate(OPEN)
        config = page.evaluate(SETUP.replace('montreal',WORLD),[[-2,12],[-2,17]])
        config['rows'] = page.evaluate(OCCUPIED, dict(spawns=read(package/'wwwroot/assets/maps/yerevan.json')['spawns'],
                                                     offsets=[.07,.08,.09,.10,.108]))
        save(root/(tag+'-occupied.json'),config)
        print(tag, {key:min(r[key] for r in config['rows']) for key in ('webgl','canvas')})


def capture(root, folders, i):
    tag, package = BOTH[i], folders[i]
    prefix = str(root/tag)
    # CityDistrictRoutes requires byte-identical map files for --balance. Measure
    # each base against its own sector, then explicitly cross-check both walks.
    native(root, [package, package], i)
    bot = root/(tag+'-bot/BotNavigationChecks.dll')
    city = root/(tag+'-city/CityDistrictRoutes.dll')
    tools.invoke('dotnet',city,'--balance',package,package,prefix+'-balance.json')
    if i:
        old,new = folders
        tools.invoke('node',tools.ROUTES/'frontline-walks.mjs',new/'wwwroot','--baseline',
                     old/'wwwroot',output=root/'after-walks.txt')
        tools.invoke('node',tools.ROUTES/'frontline-paths.mjs',old/'wwwroot',new/'wwwroot',root/'paths.json','--all')
        tools.invoke('node',HERE/'threadwell_checks_walk.mjs',old,new,root/'progress.json')
    tools.invoke('dotnet',bot,'--rosevault-return',package,prefix+'-return.json')
    for name, project, flag, args in [
        ('native', HERE/'RosevaultArrivals/Rosevault.csproj','GameDir',[root/'native/sealed'/tag,EDITIONS[i]]),
        ('room', HERE/'claywing_checks.csproj','Publication',[prefix+'-pairs.json',prefix+'-damage.json'])]:
        dest = root/(name+'-'+tag)
        (root/'native/sealed').mkdir(exist_ok=True,parents=True)
        if name=='room':
            tools.run('brassline_checks_platform','fixtures',prefix+'-pairs.json')
        tools.invoke('dotnet','build',project,'-c','Release','--artifacts-path',str(dest)+'-obj',
                     '-o',dest,f'-p:{flag}={package}','-v:q')
        tools.invoke('dotnet',dest/'BotNavigationChecks.dll',package,*args)
    tools.invoke('dotnet',bot,'--rosevault-encounters',package,prefix+'-rooms.json')


def browser(root, package, tag, url):
    prefix = str(root/tag)
    arena_shapes(root,package,tag,url)
    tools.run('frontline_audio_check',url,'--output',prefix+'-audio.json','--waiting-room')
    tools.run('station_walk_check',url,'--world',WORLD,'--channel','chrome','--evidence',prefix+'-walk')
    tools.run('ferry_banks_check',url,prefix+'-panels','--world',WORLD)
    tools.run('brassline_checks_platform',url,prefix+'-platform.json')
    tools.run('claywing_checks_local',url,prefix+'-local.json',root/'native/sealed',tag)
    occupied(root,package,tag,url)


def moving(pair, hashes, revisions):
    from base64 import b64decode
    a,b = pair('directions')
    assert [a['assembly'],b['assembly']]==hashes and not (a['turns'] or b['turns'])
    count = Counter()
    for x,y in zip(a['recordings'],b['recordings'],strict=True):
        world = x['Key']
        assert world==y['Key'] and x['cyanAtA']==y['cyanAtA']
        assert [x['MapRevision'],y['MapRevision']]==revisions[world]
        if world!=WORLD:
            assert x==y
        old,new = [b64decode(row['xyz']) for row in (x,y)]
        assert len(old)==len(new)==360*16*24
        for n in range(360*16):
            k = 24*n
            if old[k:k+24]!=new[k:k+24]:
                assert world==WORLD and n%16 in (10,14)
                count['movedPositions']+=1
        old,new = [b64decode(row['rays']) for row in (x,y)]
        assert len(old)==len(new)==360*64
        count['samples']+=2*len(old)
        count['positions']+=360*16
        if world==WORLD:
            assert set(old)==set(new)=={0,3} and not any(old[:64]+new[:64])
        for n,(p,q) in enumerate(zip(old,new)):
            count['visible']+=q.bit_count()
            if p!=q:
                assert world==WORLD and n%8 in (2,6)
                count['screened' if p else 'exposed']+=2
    assert count['samples']==2211840 and count['movedPositions']==1440
    return count


def navigation(pair, load, hashes, revisions):
    rooms = {}
    for i,data in enumerate(pair('nav')):
        rooms[BOTH[i]]=len(tools.active_rooms(data))
        assert not data['errors'] and len(data['results'])==24
        for world in data['results']:
            assert world['geometryRevision']==revisions[world['world']][i]
            assert world['reachableCover'] and world['alternateLaneCells'] and world['stalledRouteReplans']
            assert world['deckTraces']==4 and all(v['arrived'] for v in world['visits'])
    before,after=pair('nav')
    assert before['pulseGeometry']==after['pulseGeometry']
    routes,candidate=pair('routes')
    assert routes==candidate and len(routes['worlds'])==24
    assert all(t['spawnSlots']==8 for w in routes['worlds'] for t in w['teams'])
    for old,new in zip(*pair('balance'),strict=True):
        assert old['baseLines']==new['baseLines']==old['sectorLines']==new['sectorLines']
        if old!=new:
            assert old['world']==new['world']==WORLD
    races={}
    for suite in tools.SUITES:
        old,new=pair(suite)
        assert old['baseline']==new['baseline']
        assert [new[k]['serverSha256'] for k in ('baseline','candidate')]==hashes
        for a,b in zip(new['baseline']['sectors'],new['candidate']['sectors'],strict=True):
            if a['name']!='Rosevault':
                assert a==b
            races[b['name']]=b['summary']['races']
    assert len(races)==24 and sum(races.values())==3072
    out=dict(worlds=24,starts=384,deckRays=96,openings=sum(races.values()),liveRooms=rooms,
             cover=sum(w['coverCount'] for w in routes['worlds']),moving=moving(pair,hashes,revisions),
             roseCover=next(w for w in routes['worlds'] if w['world']==WORLD))
    for label,key in [('motion','visits'),('chase','runs'),('edge','runs')]:
        logs=pair(label)
        assert [v['assembly'] for v in logs]==hashes
        a,b=[v[key] for v in logs]
        if label=='edge':
            assert a==b and len(b)==160
            continue
        changed=[]
        for x,y in zip(a,b,strict=True):
            if x==y:
                continue
            assert x['world']==y['world']==WORLD and x['slot']==y['slot'] in (2,6) and x['team']==y['team']
            seat=x['team'][0].upper()+str(x['slot']+1)
            if label=='chase':
                changed.append(dict(seat=seat,arrival=[x['tick'],y['tick']],firstSight=[x['acquired'],y['acquired']]))
            else:
                assert y['ticks']-x['ticks']=={'A3':2,'A7':3}.get(seat,0)
                changed.append(dict(seat=seat,target=x['target'],ticks=[x['ticks'],y['ticks']],visible=[x['seen'],y['seen']]))
        if label=='motion':
            assert len(b)==2368 and all(v['plans']==1 and not v['contacts'] and v['missMetres']<=.8 for v in b)
            report=tools.summarise
        else:
            assert len(b)==384 and all(v['arrived'] and v['miss']<=1.35 and 0<=v['acquired']<=v['tick'] for v in b)
            report=tools.pursuit
        out[label]=dict(before=report(a),after=report(b),changes=changed)
    return out


def room_shots(pair, revs, hashes):
    a,b=pair('damage')
    assert [v['mapRevision'] for v in (a,b)]==revs and [v['serverSha256'] for v in (a,b)]==hashes
    assert a['offsets']==b['offsets'] and len(a['offsets'])==109 and a['offsets'][8]==0
    results={}
    for group,size in [('spawn',1536),('local',2784)]:
        changes=Counter()
        for k,seq in a[group].items():
            for i,(p,q) in enumerate(zip(seq,b[group][k],strict=True)):
                if p==q:
                    continue
                if group=='spawn':
                    assert q=='.'
                else:
                    assert p=='7' and ((k.split('/')[1:4]==['walk','approach','a'] and q=='*' and i in (10,68,69,70,71))
                                       or (k.split('/')[1:4]==['near','1','a'] and i==106 and q=='.'))
                changes[p+'>'+q]+=1
        report=results[group]=dict(changes=changes)
        for tag,data in zip(BOTH,(a,b)):
            rows=data[group]
            assert len(rows)==size and all(len(v)==109 for v in rows.values())
            report[tag]=dict(attempts=size*109,outcomes=Counter(''.join(rows.values())),
                             centres=Counter(v[8] for v in rows.values()),sha256=digest(rows))
    assert results['spawn']['after']['centres']=={'.':1536}
    assert results['local']['changes']=={'7>*':60,'7>.':12}
    for i,v in enumerate(pair('occupied')):
        assert v['revision']==revs[i] and len(v['rows'])==60
        minima={k:min(s[k] for s in v['rows']) for k in ('webgl','canvas')}
        assert min(minima.values())>0
        results['local'][BOTH[i]]['minimumOccupiedA1Pixels']=minima
    return results


def rose_report(root, pair, load, revs, hashes):
    old,new=pair('return')
    kept=('views','protections','contacts','trips','bots')
    assert fields(old,*kept)==fields(new,*kept)
    assert sum(len(v['turns']) for v in new['bots'])==106
    seats=[(x['team'],x['slot']) for x,y in zip(old['doorReturns'],new['doorReturns'],strict=True) if x!=y]
    assert Counter(seats)=={('amber',3):2,('amber',7):2}
    entries=new['doorReturns']
    error=max(d['returnError'] for v in entries for d in v['doors']+v['shelterReturns'])
    assert error<=.002
    result=dict(circuits=len(new['trips']),turns=106,doorReturns=sum(len(v['doors']) for v in entries),
                shelterReturns=sum(len(v['shelterReturns']) for v in entries),maxReturnError=error,
                patrolSha256=digest(new['bots']),shots=room_shots(pair,revs,hashes))
    for i,tag in enumerate(BOTH):
        name='native/sealed/'+tag+'-rosevault-'
        returns=load(name+'returns')
        assert returns==load(tag+'-return')
        chart=rose.base.read(root/(name+'tracks.json.gz'))
        race=load(name+'openings')['race']
        assert race==next(v for v in load('after-openings')[('baseline','candidate')[i]]['sectors'] if v['name']=='Rosevault')
        assert chart['serverSha256']==hashes[i] and chart['mapRevision']==returns['revision']==revs[i]
        _,poses=rose.shared.measure_walks(chart,load('native/'+tag+'-xyz'),race)
        battles=load(tag+'-rooms')
        assert battles['serverSha256']==hashes[i] and len(battles['observations'])==4
        assert all(r['MapRevision']==revs[i] and r['elapsedSeconds']>=90 and r['deviceUsers']==3
                   and r['botToBotImpacts']>0 for r in battles['observations'])
        samples=load(name+'contact')['assignments']
        shots=Counter(f['occupied'][k] or 'miss' for row in samples for f in row['samples']
                      for k in ('cyanRecipient','amberRecipient'))
        assert shots.total()==488
        result[tag]=dict(positions=sum(map(len,poses.values())),races=race['summary'],movingOccupied=shots,
                         rooms=[fields(r,'mode','sample','deviceUsers','botToBotImpacts','snapshots')
                                for r in battles['observations']])
    result['actors']={}
    for source in ('local','platform'):
        a,b=pair(source)
        assert [a['revision'],b['revision']]==revs and a['floor']==b['floor']
        for k,row in a['results'].items():
            if not k.startswith(('c1-a7/','c5-a7/')):
                assert row==b['results'][k]
        for mode in ('webgl','canvas'):
            changes=Counter()
            for k,row in a['results'].items():
                for p,q in zip(row[mode],b['results'][k][mode],strict=True):
                    changes['samples']+=1
                    if p['visible'] and not q['visible']:
                        assert k.endswith(('/amber/0','/amber/1'))
                        changes['lost']+=1
                    if not p['visible'] and q['visible']:
                        changes['gained']+=1
            result['actors'][source+'-'+mode]=changes
    return result


def controls(load,revisions):
    audio,walks,panels={},{},{}
    for i,tag in enumerate(BOTH):
        a=load(tag+'-audio')
        assert a['defaults']==dict(bed=False,steps=False) and a['persisted'] and a['mutedMixStops']
        assert a['turnWithoutFootsteps'] and a['stepsOnlyHasNoBedSources'] and not a['pageErrors']
        assert a['hiddenOnNavigation']==dict(hidden=True,nodes=0,sources=0,footsteps=0)
        assert a['waitingRoom']['roomAfterClosingExplore']=='silent'
        audio[tag]=fields(a,'defaults','persisted','mutedMixStops','turnWithoutFootsteps','stepsOnlyHasNoBedSources',
                          'hiddenOnNavigation','waitingRoom')
        for path,mode in [('walk','keyboard'),('portrait/walk','touch')]:
            s=load(tag+'-walk/'+path)
            assert s['world']==WORLD and s['input']==mode and not s['browserErrors']
            assert s['stops']==['Platform exit','Clockmaker’s bench','Potters’ lane']
            assert s['scenicDetours'][0]['turnedOnReturn']
            assert all(s[k] for k in ('hiddenAndReopened','resumedFromFirstStop','reloadedCompleted','replayed'))
            report=fields(s,'stops','hiddenAndReopened','resumedFromFirstStop','reloadedCompleted','replayed')
            assert walks.setdefault(mode,report)==report
        for key in ('radio-link','sorter-pause'):
            rows=load(tag+'-panels/'+key)
            assert sorted(r['width'] for r in rows)==[320,1120]
            for v in rows:
                assert v['revision']==revisions[i] and not v['pageErrors'] and v['scenicReturn']
                assert v['directOutpostReturn'] and v['directTourExit'] and abs(v['travel']['metres']-1)<1e-6
            report=[fields(r,'width','viewpoint','destination','postcard','travel') for r in rows]
            assert panels.setdefault(key,report)==report
    return dict(audio=audio,walks=walks,panels=panels)


def verify(root, folders):
    def load(key):
        return read(root/(key+'.json'))

    def pair(suffix):
        return [load(tag+'-'+suffix) for tag in BOTH]

    hashes=[sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest() for folder in folders]
    old,new=pair('catalog')
    assert old['versions']==read(PREVIOUS/'release.json')['worlds']
    revisions={k:[old['versions'][k],new['versions'][k]] for k in old['versions']}
    assert [k for k,(a,b) in revisions.items() if a!=b]==[WORLD]
    a,b=[read(folder/'wwwroot/assets/maps/yerevan.json') for folder in folders]
    for seat,x in ((2,-1.464),(6,-1.462)):
        assert a['spawns']['amber'][seat]['x']==-1.5
        a['spawns']['amber'][seat]['x']=x
    assert a==b and old['layout']==new['layout']
    for folder,record in zip(folders,(old,new)):
        assert all(sha256((folder/'wwwroot'/path).read_bytes()).hexdigest()==value
                   for path,value in record['served'].items())
    result=navigation(pair,load,hashes,revisions)
    result.update(assemblies=dict(zip(BOTH,hashes)),revisions=revisions,layout=digest(new['layout']),
                  served=dict(before=old['served'],after=new['served']))
    geometry={}
    for tag,catalog in zip(BOTH,(old,new)):
        m=catalog['meshes'][WORLD]
        details=m.pop('details')
        geometry[tag]=dict(data=m.pop('data'),sorter=next(d for d in details if d[0]=='rosevault-sorter'))
        m['details']=[d for d in details if d[0]!='rosevault-sorter']
        assert geometry[tag]['sorter'][1]==132
    assert old['meshes']==new['meshes']
    geometry['totals']={k:sum(s[k] for s in new['meshes'].values()) for k in ('faces','meshes','instances')}
    geometry['unchangedSha256']=digest(new['meshes'])
    fixed=load('static')['sectors']
    lights=load('lighting')['worlds']
    assert len(fixed)==len(lights)==24 and all(r['differences']==0 for r in fixed)
    assert {v['world']:v['revision'] for v in lights}==new['versions']
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0 for r in lights for h in r['headings'])
    paths=load('paths')
    assert len(paths)==286 and sum(r['matchingFrames'] for r in paths)==196788
    assert load('progress')['total']==98
    for name in ('walks','exit'):
        v,w=[(root/f'{tag}-{name}.txt').read_bytes() for tag in BOTH]
        assert v==w and (name!='walks' or b'22 walks, 76 stops, 9002 matching camera frames' in v)
    result.update(geometry=geometry,light=sum(len(v['headings']) for v in lights),
                  static=sum(v['frames'] for v in fixed),floorChecks=sum(v['floorSamples'] for v in fixed),
                  guidedWalks=22,stops=76,guidedFrames=9002,directedPaths=286,pairedFrames=196788,walkProgress=98)
    result.update(controls(load,revisions[WORLD]))
    result['rose']=rose_report(root,pair,load,revisions[WORLD],hashes)
    (root/'verified').mkdir(exist_ok=True)
    save(root/'verified/regression.json',result)
    print('Passed',result['moving'],result['rose']['shots']['local']['changes'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('before','after','scratch'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--old',default='http://127.0.0.1:5081')
    parser.add_argument('--new',default='http://127.0.0.1:7294')
    parser.add_argument('--suite',choices=('all','native','browser','verify'),default='all')
    args=parser.parse_args()
    root=args.scratch.resolve()
    root.mkdir(parents=True,exist_ok=True)
    folders=[args.before.resolve(),args.after.resolve()]
    if args.suite in ('all','native'):
        for i in range(2):
            capture(root,folders,i)
    if args.suite in ('all','browser'):
        for tag,folder,url in zip(BOTH,folders,[args.old,args.new]):
            browser(root,folder,tag,url)
        tools.run('frontline_static_check',args.new,args.old,root/'static.json')
        tools.run('frontline_lighting_check',args.new,'--output',root/'lighting.json')
    if args.suite in ('all','verify'):
        verify(root,folders)
