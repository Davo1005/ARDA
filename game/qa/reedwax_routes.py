"""Reedwax. Compare the Coalclay gate house, repaired jar and occupied approaches."""
import argparse
import gzip
from hashlib import sha256
import json
from math import atan2
from pathlib import Path
import subprocess

import clasp_nav as clasp
import sunplume_routes as sun
import twinfoil_routes as tw
from foilmark_routes import model, question
from tiller_views import OPEN, LOAD, store, read, digest
from playwright.sync_api import sync_playwright

OUT=tw.f.ROOT/'reedwax/routes'
WORK=Path('.local-check/reedwax-routes')
QA=Path(__file__).resolve().parent
STAGES=('before','after')
SUN=tw.f.ROOT/'sunplume/routes'

# Capture all sixteen native poses at the original room shot. Inject the
# recorder only in a scratch copy of the historical QA driver.
PROBE="""
var screens=new List<object>();
void Freeze(StationaryDamageRoom room,string from,string to,double yaw) {
    var players=Enumerable.Range(1,8).SelectMany(i=>new[]{$"c{i}",$"a{i}"})
        .ToDictionary(id=>id,id=>{
            var p=room[id];
            return new {id,p.Team,p.Slot,p.X,p.Y,p.Z,p.Yaw,p.TorsoY,p.Crouching,p.Grounded,p.IsMoving,
                p.Model,p.SpawnSequence,activeSlot=p.Loadout.ActiveSlot,p.ActiveSkinId};
        });
    screens.Add(new {from,to,yaw,players});
}
"""


def native(stage,game):
    base=WORK.resolve()
    output=base/stage
    binary=base/('bin-'+stage)
    output.mkdir(parents=True,exist_ok=True)
    source=(QA/'sunplume_routes.cs').read_text().replace('var graze=',PROBE+'var graze=')
    marker='var victim=room.FireAt(p,yaw,low);'
    assert source.count(marker)==2
    source=source.replace(marker,'Freeze(room,from,to,yaw);'+marker)
    source=source.replace('Save("probes",','Save("screens",screens);\nSave("probes",')
    (output/'Walk.cs').write_bytes(source.encode())
    project=(QA/'sunplume_routes.csproj').read_text().replace('<Compile Include="','<Compile Include="'+QA.as_posix()+'/')
    project=project.replace(QA.as_posix()+'/sunplume_routes.cs','Walk.cs')
    path=output/'Walk.csproj'
    path.write_bytes(project.encode())
    subprocess.run(['dotnet','build',path,'-c','Release','--artifacts-path',base/('obj-'+stage),
                    '-o',binary,f'-p:GameDir={game}','-v:q'],check=True)
    subprocess.run(['dotnet',binary/'BotNavigationChecks.dll',game,output],check=True)
    # Both builds contain the raised signs. The after option tests their full geometry
    # and lowers duplicate panels by 16 cm for a separate control.
    subprocess.run(['node',QA/'sunplume_routes.mjs',game,output,'after'],check=True)
    rec=sun.receipt(sun.phase_files(output))
    assert rec['serverSha256']==sha256((game/'PrismYard.Server.dll').read_bytes()).hexdigest()


def van(stage,game):
    output=(WORK/stage).resolve()
    build=(WORK/('van-'+stage)).resolve()
    subprocess.run(['dotnet','build',QA/'clasp_nav.csproj','-c','Release','--artifacts-path',build/'obj',
                    '-o',build/'bin',f'-p:GameDir={game}','-v:q'],check=True)
    subprocess.run(['dotnet',build/'bin/BotNavigationChecks.dll',game,output],check=True)
    subprocess.run(['node',QA/'clasp_nav.mjs',game,output],check=True)


def data(folder,key):
    if isinstance(folder,dict):
        return json.loads(folder[key])
    return json.loads((folder/(key+'.json')).read_bytes())


def samples(folder):
    shots=data(folder,'grazing')+data(folder,'probes')['shots']
    screens=data(folder,'screens')
    queries={}
    assert len(shots)==len(screens)==88
    for i,(s,scene) in enumerate(zip(shots,screens)):
        assert all(scene[k]==s[k] for k in ('from','to','yaw'))
        roster=scene['players']
        src,dst=s['from'],s['to']
        for name,key in ((src,'origin'),(dst,'target')):
            p=roster[name]
            assert p['grounded'] and p['crouching']==s['low'] and p['activeSlot']==19
            assert all(p[k]==s[key][k] for k in ('x','z'))
        cam=dict(model(roster[src]),yaw=s['yaw'])
        queries[f'shot/{i}']=question(roster,cam,dst,4500,{})
    # Park the far observer at the recorded 0.2 mm line. Let the rival
    # traverse the signed walking path and measure both directions of sight.
    for s,scene in zip(shots[:48],screens[:48]):
        if s['from']!='a1' or s['near']!=1.9502 or s['model']!='fitter':
            continue
        side=s['side']
        roster=scene['players']
        still=model(roster['a1'])
        for track in data(folder,'walk')['tracks']:
            if track['team']!='cyan' or track['crouch']!=s['low']:
                continue
            for offset,x in enumerate((9,7,5,4,3,2.65,2.4,2.10,2,1.95,1.9,1.8,1.65,1.5,1.25,1)):
                f=min(track['frames'],key=lambda p:(p['x']-side*x)**2+(p['z']+20.75)**2)
                assert abs(f['z']+20.75)<.003 and abs(f['x']-side*x)<.06
                mover=dict(model(roster['c1']),**{k:f[k] for k in ('x','y','z','yaw','torsoY','isMoving')})
                for obs,seen in ((still,mover),(mover,still)):
                    facing=atan2(seen['x']-obs['x'],seen['z']-obs['z'])
                    name=f"gate/{side}/{int(s['low'])}/{track['direction']}/{obs['id']}/{offset}/{f['tick']}"
                    queries[name]=question(roster,dict(obs,yaw=facing),seen['id'],4500+f['tick']*1000/60,{seen['id']:seen})
    assert len(queries)==88+256
    return queries


def plates(folder):
    # Stage the actual Wayfinder from each of three cross-gate shots between
    # a rival on the south walk and the outside face of the sign.
    queries={}
    shots=data(folder,'probes')['shots']
    frames=data(folder,'screens')[48:]
    tracks=data(folder,'walk')['tracks']
    for s,frame in zip(shots,frames):
        if s['index']!=11 or s['z'] not in (-19.58,-18.54,-17.50):
            continue
        side=-1 if s['from']=='c1' else 1
        actors=frame['players']
        dst=s['from']
        rival=model(actors[dst])
        eye=model(actors[s['to']])
        track=next(t for t in tracks if t['team']==eye['team'] and t['crouch']==s['low'] and t['direction']=='out')
        for distance in (5,7,9,12):
            p=min(track['frames'],key=lambda p:(p['x']-side*distance)**2+(p['z']+20.75)**2)
            assert abs(p['x']-side*distance)<.06 and abs(p['z']+20.75)<.003
            yaw=atan2(rival['x']-p['x'],rival['z']-p['z'])
            cam=dict(eye,x=p['x'],z=p['z'],yaw=yaw)
            label=f"plate/{side}/{int(s['low'])}/{s['z']}/{distance}"
            queries[label]=question(actors,cam,dst,4500,{dst:rival})
    assert len(queries)==48
    return queries


def capture(stage,url,part='equipped'):
    folder=WORK/stage
    queries=plates(folder) if part=='plate' else samples(folder)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
        if part=='bare':
            page.route('**/loadout-model.js*',lambda route:tw.f.hook(route,'body'))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'gyumri')
        page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
        assert revision==data(folder,'walk')['mapRevision']
        points=[[p[k] for k in ('x','z')] for q in queries.values()
                for p in (q['camera'],next(r for r in q['actors'] if r['id']==q['target']))]
        floors=page.evaluate("""pts=>pts.map(([x,z])=>[x,z,view.floorAt(x,z),view.floorAt.heightAt(x,z),
            view.layout.blocks.some(b=>Math.abs(x-b.x)<.45+b.w/2-1e-6 && Math.abs(z-b.z)<.45+b.d/2-1e-6)])""",points)
        assert all(not p[-1] for p in floors)
        result=dict(revision=revision,chrome=browser.version,poses=digest(queries),floors=digest(floors),masks={})
        for engine,mode in tw.MODES.items():
            tw.f.prepare(page,mode if engine!='canvas' else '800-off')
            if engine=='canvas':
                page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",tw.f.SOFTWARE)
            readings=result['masks'][engine]=tw.f.distinct(page,queries)
            print(stage,part,engine,len(readings),'visible',sum(bool(r['body']) for r in readings.values()),flush=True)
        page.close()
    store(folder/(part+'.json.gz'),result)


CLASP=SUN.parents[1]/'clasp/routes'
IMPRINT=SUN.parents[1]/'imprint/routes'
BASE=('walk','return','thread','grazing','probes','fan','van','rooms','nose')
PARTS=('equipped','bare','plate')


def reference(build):
    # The original walk is unchanged. Imprint fixed the four delayed bot turns
    # and Clasp supplies the additional van controls.
    historic={k:clasp.read(SUN,k.removesuffix('.json')) for k in sun.FILES}
    ids=dict(before=dict(serverSha256=build['server'],mapRevision=build['revision']),
             after=sun.receipt(historic))
    result={k.removesuffix('.json'):body for k,body in sun.baseline_bytes(historic,ids).items()}
    nose=clasp.read(CLASP,'after-nose')
    oldCount=str(json.loads(nose)['count']).encode()
    count=str(build['triangles']).encode()
    result.update(probes=clasp.read(IMPRINT,'after-probes'),rooms=clasp.read(IMPRINT,'after-rooms'),
                  van=clasp.read(CLASP,'van'),fan=clasp.read(CLASP,'fan'),
                  nose=nose.replace(b'"count":'+oldCount,b'"count":'+count,1))
    return result


def build(folder):
    ident=data(folder,'identity')
    assert ident['shots']==132 and ident['segments']==21600
    return dict(server=ident['serverSha256'],revision=ident['mapRevision'],
                triangles=data(folder,'triangles')['triangles'])


def movement(raw):
    walk,signs,probes,depart,rooms=[data(raw,k) for k in ('walk','thread','probes','return','rooms')]
    assert len(walk['tracks'])==len(signs['tracks'])==8 and len(walk['seats'])==4
    windows={}
    closest=100
    n=0
    for w,s in zip(walk['tracks'],signs['tracks']):
        key='/'.join([w['team'],'low' if w['crouch'] else 'up',w['direction']])
        assert key not in windows
        assert w['bumps']==0 and len(w['frames'])==len(s['frames'])
        assert all(a['error']<=.002 for a in w['arrivals'])
        assert [a['leg'] for a in w['arrivals']]==(list(range(1,11)) if w['direction']=='out' else list(range(9,-1,-1)))
        n+=len(w['frames'])-1
        closest=min(closest,min(a['jarMargin'] for a in w['arrivals']))
        windows[key]=dict(feather=sun.windows(w['frames'],lambda v:v['clear']),
                          bowl=sun.windows(w['frames'],lambda v:v['bowlClear']),
                          signs={k:sun.windows(s['frames'],lambda v:v[k]['front'] and v[k]['clear'])
                                 for k in ('east','eastLow','eastHigh','west','westLow','westHigh')})
    assert n==13232 and round(closest*1000)==49
    assert len(depart['seats'])==32 and all(len(s['doors'])==7 and not s['seen'] and not s['reached'] for s in depart['seats'])
    assert len(depart['trips'])==4 and all(len(v['crossing']['kilnShutters'])==3 for v in depart['trips'])
    assert len(depart['bots'])==2 and all(len(r['legs'])==30 for r in depart['bots'])
    assert len(probes['limits'])==4 and all(abs(l['edge']['x']+25.55)<.0001 and abs(l['step']-.25)<.003
        and l['bumps']==1 for l in probes['limits'])
    bots={}
    for outside in (False,True):
        runs=[x for x in probes['bots'] if x['outside']==outside]
        assert len(runs)==42 and all(not x['bumps'] and x['plans']==1 and x['error']<.30 for x in runs)
        bots['control' if outside else 'signed']=dict(ticks=sum(x['ticks']for x in runs),goals=len(runs),retries=0)
    assert all(probes['bots'][i]['ticks']==n for i,n in ((7,81),(14,79),(49,81),(56,79)))
    assert len(rooms)==9 and [r['size'] for r in rooms[:5]]==[1,2,3,5,8]
    assert all(r['count']==1800 and not r['ping'] and not r['bumps'] and len(r['stats'])==2*r['size']-1 for r in rooms[:5])
    assert all(not r['bumps'] for r in rooms[5:])
    return dict(ticks=n,minimumVanMarginMm=round(1000*closest,4),waypointBots=bots,doors=224,shutters=12,
                circuitLegs=60,ordinaryRooms=5,pingRooms=4,ticksInclusive=windows)


def geometry(raw,triangles,nose):
    poses=data(raw,'grazing')+data(raw,'probes')['shots']
    assert len(poses)==88
    res=clasp.geometry(dict(triangles=triangles,nose=nose),poses,data(raw,'van'),data(raw,'fan'))
    assert len(data(raw,'van'))==132
    assert not res['sunplume']['missingIndices'] and res['sunplume']['successful']==44
    assert not res['additional']['missingIndices'] and res['additional']['successful']==36
    assert all(not v['missing'] for v in res['fan'].values())
    tri=json.loads(triangles)
    assert tri['bounds']==[1.29,2.33] and len(tri['fan'])==4
    assert all(r['probes']==r['clear']==234 for r in tri['fan'])
    assert all(tri['shots'][i]['current'][0]=='frontline-salvage' for i in (50,51))
    return dict(**res,gateLines=936,lowIntersections=sum(t['loweredIntersections'] for t in tri['fan']),
                affectedSuccesses=sum(bool(s['clear'] and s['lowered'])for s in tri['shots']))


def pack(name,body):
    (OUT/(name+'.json.gz')).write_bytes(gzip.compress(body,mtime=0))


def pair(stage,part):
    if stage=='before':
        return read(OUT/f'before-{part}.json.gz')
    patch=read(OUT/f'after-{part}.json.gz')
    base=pair('before',part)
    assert digest(base)==patch['base']
    base['revision']=patch['revision']
    for m,deltas in patch['rows'].items():
        for name,v in deltas.items():
            assert base['masks'][m][name]!=v
            base['masks'][m][name]=v
    assert digest(base)==patch['full']
    return base


def save():
    OUT.mkdir(exist_ok=True,parents=True)
    versions={}
    for stage in STAGES:
        folder=WORK/stage
        rec=versions[stage]=build(folder)
        for name,previous in reference(rec).items():
            assert (folder/(name+'.json')).read_bytes()==previous,name
        rec['signed']={k:clasp.digest((folder/(k+'.json')).read_bytes()) for k in (*BASE,'screens','triangles')}
        pack(stage+'-triangles',(folder/'triangles.json').read_bytes())
    a,b=[(WORK/stage/'screens.json').read_bytes() for stage in STAGES]
    assert a==b
    pack('screens',a)
    for part in PARTS:
        a,b=[read(WORK/stage/(part+'.json.gz')) for stage in STAGES]
        assert all(a[k]==b[k] for k in ('chrome','poses','floors'))
        store(OUT/f'before-{part}.json.gz',a)
        diff={k:{i:v for i,v in rows.items() if v!=a['masks'][k][i]} for k,rows in b['masks'].items()}
        store(OUT/f'after-{part}.json.gz',dict(base=digest(a),revision=b['revision'],rows=diff,full=digest(b)))
    return versions


def visibility(raw,versions,part):
    a,b=[pair(s,part)for s in STAGES]
    queries=plates(raw) if part=='plate' else samples(raw)
    assert a['poses']==b['poses']==digest(queries)
    assert [r['revision'] for r in (a,b)]==[versions[s]['revision'] for s in STAGES]
    assert a['chrome']==b['chrome'] and a['floors']==b['floors']
    assert set(a['masks'])==set(b['masks'])==set(tw.MODES)
    shots=data(raw,'grazing')+data(raw,'probes')['shots']
    hits=[f'shot/{i}' for i,q in enumerate(shots) if q['clear']]
    stop=[f'shot/{i}' for i,q in enumerate(shots) if not q['clear']]
    routes=[k for k in queries if k.startswith('gate/')]
    assert len(hits)==len(stop)==44 and len(routes)==(0 if part=='plate' else 256)
    modes={}
    for m,rows in b['masks'].items():
        prior=a['masks'][m]
        assert set(prior)==set(rows)==set(queries)
        for key,reading in rows.items():
            before=prior[key]
            assert reading.keys()==before.keys()
            changes={k for k in reading if reading[k]!=before[k]}
            assert changes<={'onBody','colourSupportHash','colourDeltaHash','onBodyDelta'},(m,key,changes)
            assert bool(reading['onBody'])==bool(before['onBody'])
            if part!='plate' or m=='canvas':
                assert reading==before,(m,key)
        if part!='plate':
            assert all(rows[k]['onBody'] and prior[k]['onBody'] for k in hits)
        def stat(keys):
            return dict(count=len(keys),visible=sum(bool(rows[k]['onBody']) for k in keys),
                        minimum=min(rows[k]['onBody'] for k in keys),
                        formerMin=min(prior[k]['onBody'] for k in keys),
                        changed=sum(rows[k]!=prior[k] for k in keys),
                        rises=sum(rows[k]['onBody']>prior[k]['onBody'] for k in keys),
                        falls=sum(rows[k]['onBody']<prior[k]['onBody'] for k in keys))
        if part=='plate':
            modes[m]={side:stat([k for k in rows if k.startswith(f'plate/{n}/')]) for side,n in [('east',1),('west',-1)]}
            delta={k:[prior[k]['onBody'],v['onBody']] for k,v in rows.items() if prior[k]['onBody']!=v['onBody']}
            assert len(delta)==(6 if m=='smooth' else 0)
            modes[m]['colourCountChanges']=delta
            modes[m]['colourMaskChanges']=sum(prior[k].get('colourSupportHash')!=v.get('colourSupportHash')
                                               for k,v in rows.items())
        else:
            modes[m]=dict(hits=stat(hits),blocked=stat(stop),approaches=stat(routes),
                          copper=[rows[f'shot/{i}']['onBody']for i in (50,51)])
    return dict(modes=modes,chrome=a['chrome'],poses=a['poses'],pairs=4*len(queries))


def report(versions):
    summaries=[]
    for stage in STAGES:
        version=versions[stage]
        raw=reference(version)
        raw.update(screens=clasp.read(OUT,'screens'),triangles=clasp.read(OUT,stage+'-triangles'))
        assert {k:clasp.digest(body) for k,body in raw.items()}==version['signed']
        assert data(raw,'triangles')['triangles']==version['triangles']
        summaries.append(geometry(raw,raw['triangles'],raw['nose']))
    assert summaries[0]==summaries[1]
    masks={part:visibility(raw,versions,part) for part in PARTS}
    assert masks['equipped']['poses']==masks['bare']['poses']
    assert len({v['chrome'] for v in masks.values()})==1
    assert sum(v['pairs'] for v in masks.values())==2944
    return dict(builds=versions,geometry=summaries[0],movement=movement(raw),masks=masks)


def check(write=False):
    path=OUT/'comparison.json'
    if write:
        path.write_bytes((json.dumps(report(save()),indent=2)+'\n').encode())
    expected=json.loads(path.read_bytes())
    assert report(expected['builds'])==expected
    print('Verified 220 occupied shots, 936 gate lines, 21,600 jar probes, 9 rooms and 2,944 actor pairs.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=(*STAGES,'seal','verify'))
    p.add_argument('--publication',type=Path)
    p.add_argument('--url')
    p.add_argument('--only',choices=('native','van',*PARTS))
    args=p.parse_args()
    if args.task in STAGES:
        stage=args.task
        name,port=('loomshade',5081) if stage=='before' else ('reedwax',7256)
        game=(args.publication or WORK.parent/f'{name}-live').resolve()
        url=args.url or f'http://127.0.0.1:{port}'
        if args.only in (None,'native'):
            native(stage,game)
        if args.only in (None,'van'):
            van(stage,game)
        for part in PARTS:
            if args.only in (None,part):
                capture(stage,url,part)
    else:
        check(args.task=='seal')
