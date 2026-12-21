"""Offline Kiln Arcade game study using a private copy of the Cobaltshift package."""
from pathlib import Path
from argparse import ArgumentParser
import json
import math
import shutil
import subprocess
import hashlib
import gzip

QA=Path(__file__).resolve().parent
NATIVE=QA/'BotNavigationChecks'
OUT=QA.parent/'verification/arda-worlds/dewlace/kiln'
MAP='assets/maps/kiln-arcade.json'
SCENE='assets/worlds/kiln-arcade/scene.js'
BASE=OUT.parents[1]/'cobaltshift/checks/regression.json'


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(*args):
    subprocess.run(args,check=True)


def build(pub,work):
    work.mkdir(exist_ok=True,parents=True)
    source=['RoomDamageReplay','OccupiedOpeningDamage','KilnReturn','CoalclayReturn','CoalclayTurn',
            'MovingSight','OpeningRaces']
    copy=work/'src'
    copy.mkdir(exist_ok=True)
    for name in source:
        shutil.copyfile(NATIVE/(name+'.cs'),copy/(name+'.cs'))
    # Extra observations in scratch. Keep all route and exposure gates intact.
    moving=copy/'MovingSight.cs'
    script=moving.read_text()
    def add(old,new):
        nonlocal script
        assert script.count(old)==1
        script=script.replace(old,new)
    add('internal bool MovedFrom', '''internal double[] Mark(int i)
        {
            var p=runners[i].Body;
            return [p.X,p.Y,p.Z];
        }

        internal bool MovedFrom''')
    add('var pairs = new List<object>();','''var pairs = new List<object>();
        var added = new List<object>();
        var shifted = new List<object>();''')
    add('positionChanges++;','''positionChanges++;
                    shifted.Add(new{cyanAtA,tick,seat,old=oldLane.Mark(seat),now=newLane.Mark(seat)});''')
    add('else if ((b & bit) != 0) exposed++;','''else if ((b & bit) != 0)
                        {
                            exposed++;
                            added.Add(new{cyanAtA,tick,cyan=i+1,amber=j+1,bit,oldC=oldLane.Mark(i),
                                newC=newLane.Mark(i),oldA=oldLane.Mark(j+8),newA=newLane.Mark(j+8)});
                        }''')
    add('positionChanges, relocatedSamples, pairs','positionChanges, relocatedSamples, pairs, added, shifted')
    moving.write_bytes(script.encode())
    shutil.copyfile(QA/'dewlace_kiln.cs',copy/'Driver.cs')
    project=work/'Kiln.csproj'
    project.write_text((QA/'wheeltrack_checks.csproj').read_text().replace('wheeltrack_checks.cs','src/*.cs'))
    check('dotnet','build',project,'-c','Release','-v:q','-o',work/'run','-p:GameDir='+str(pub.resolve()))


def prepare(pub,work,extension=.30,depth=.2,inset=0.,side='screen'):
    # Copy ordinary files. Do not hard-link any publication assets.
    private=work/'trial'
    front=read(pub/'wwwroot/assets/frontlines.json')['kiln-arcade']
    cover=front['cover'][3]
    assert cover==dict(x=9.875,z=-18.25,w=4.494,d=.75,h=1.85)
    end=cover['x']+cover['w']/2
    edge=cover['z']+cover['d']/2
    block=dict(id='kiln-screen-return',kind='furniture',x=round(end+extension/2,6),
               z=round(edge-inset-depth/2,6),w=extension,d=depth,h=cover['h'])
    if side=='lip':
        # A short flange across the north tip, with 10 cm of the inner end
        # supported by the cover's face.
        block.update(x=round(end+(extension-.1)/2,6),w=round(extension+.1,6),
                     z=round(edge+depth/2,6))
    if side=='board':
        source=next(b for b in read(pub/'wwwroot'/MAP)['blocks'] if b['id']=='glaze-greenware-board')
        block.update(x=round(source['x']-(source['w']+extension)/2,6),
                     z=round(source['z']+source['d']/2-inset-depth/2,6),h=source['h'])
    if private.exists() and (private==pub or private.is_symlink() or
                             private.resolve()!=work.resolve()/'trial' or pub in private.resolve().parents):
        raise ValueError('Trial must be a separate private copy')
    if not private.exists():
        shutil.copytree(pub,private)
    root=private/'wwwroot'
    scene=(pub/'wwwroot'/SCENE).read_text(encoding='utf8')
    anchor='const yard = mesh("kiln-yard-paving");'
    assert scene.count(anchor)==1
    visual=anchor+"""
const wing = plan.blocks.find(block => block.id === "kiln-screen-return");
box(yard,"yardEdge",wing.x,wing.h/2,wing.z,wing.w,wing.h,wing.d);"""
    (root/SCENE).write_bytes(scene.replace(anchor,visual).encode())
    raw=read(pub/'wwwroot'/MAP)
    raw['blocks'].append(block)
    (root/MAP).write_bytes((json.dumps(raw,ensure_ascii=False,indent=2)+'\n').encode())
    check('node','-e',"""const fs=require('node:fs'),z=require('node:zlib')
    for(const f of process.argv.slice(1)){
      const source=fs.readFileSync(f)
      fs.writeFileSync(f+'.gz',z.gzipSync(source))
      fs.writeFileSync(f+'.br',z.brotliCompressSync(source))
    }""",root/MAP,root/SCENE)
    return private


def run(pub,work,mode):
    check('dotnet',work/'run/BotNavigationChecks.dll',pub,work/'trial',work,mode)



TRIALS={
    'north':(.30,.20,0.),
    'slim':(.27,.08,0.),
    'offset':(.27,.08,.16),
    'middle':(.27,.08,.335),
    'south':(.28,.08,.67),
    'full':(.30,.75,0.),
    'short':(.25,.08,0.),
    'board':(.4,.20,0.,'board'),
    'board-middle':(.4,.08,.485,'board'),
    'board-south':(.4,.08,.97,'board'),
    'centre':(.30,.08,.335),
    'lip':(.30,.08,0.,'lip'),
    'long-lip':(.30,.28,0.,'lip')
}


def scan(pub,work,labels=TRIALS):
    for label in labels:
        params=TRIALS[label]
        trial=prepare(pub,work,*params)
        path=work/label
        check('dotnet',work/'run/BotNavigationChecks.dll',pub,trial,path,'probe')
        m=read(path/'moving.json')
        a=read(path/'access-after.json')
        dense=read(path/'dense-after.json')
        print(label,m['positionChanges'],m['screened'],m['exposed'],
              sum(p['contacts'] for p in a['runs']),sum(len(row['damage']) for row in dense['rows']),flush=True)


SELECTED='long-lip'
PAIR='a6>c7'


def measure_mesh(pub,work):
    trial=work/'trial'/'wwwroot'
    original=pub/'wwwroot'
    def block(file):
        return read(file/MAP)['blocks'][-1]
    old,new=read(original/MAP),read(trial/MAP)
    assert new['blocks'].pop()==block(trial) and new==old
    assert digest(original/'assets/frontlines.json')==digest(trial/'assets/frontlines.json')
    script="""import {pathToFileURL} from 'node:url'
    import fs from 'node:fs'
    import z from 'node:zlib'
    for(const f of process.argv.slice(1)){
      const bytes=fs.readFileSync(f)
      if(!bytes.equals(z.gunzipSync(fs.readFileSync(f+'.gz'))) ||
         !bytes.equals(z.brotliDecompressSync(fs.readFileSync(f+'.br')))) throw Error('Stale compressed asset')
    }
    const {worldScene}=await import(pathToFileURL(process.argv[1]).href)
    const mesh=worldScene.meshes.find(m=>m.id==='kiln-yard-paving')
    const instance=worldScene.instances.find(i=>i.mesh===mesh.id)
    console.log(JSON.stringify({instance,vertices:mesh.vertices.slice(0,8),faces:mesh.faces.slice(0,6)}))"""
    geometry=json.loads(subprocess.check_output(['node','--input-type=module','-e',script,trial/SCENE,trial/MAP]))
    return dict(block=block(trial),geometry=geometry,cover=read(original/'assets/frontlines.json')['kiln-arcade']['cover'][3],
                map=[digest(root/MAP) for root in (original,trial)],scene=[digest(root/SCENE) for root in (original,trial)])


def route_summary(a,b):
    assert a['world']==b['world']=='kiln-arcade' and a['tickRate']==b['tickRate']==60
    assert a['serverSha256']==b['serverSha256']
    assert all(a[k]==b[k] for k in ('archiveSha256','bots','trips','protections'))
    trips=b['trips']
    assert len(trips)==4 and all(len(r['routes'])==34 and not r['replans'] and len(r['rooms'])==4 and
        len(r['crossings'])==6 and len(r['signalSight'])==2 and len(r['sight'])==8 for r in trips)
    assert all(max(p['height'] for p in c['trace'])==1.15 for r in trips
               for c in r['crossings'] if c['name']=='Raised crossing')
    margin=min(v['minWallClearance'] for r in trips for v in r['signalSight'])
    assert margin>0
    bots=b['bots']
    assert {r['team'] for r in bots}=={'cyan','amber'} and all(len(r['turns'])==41 for r in bots)
    assert len(b['protections'])==2 and all(len(seat['directed'])==128 and all(
        not d['pulse'] and not d['visible'] for d in seat['directed']) for seat in b['protections'])
    old,new=[[v for r in doc['doorReturns'] for v in r['doors']] for doc in (a,b)]
    assert len(old)==len(new)==160 and all(x['id']==y['id'] for x,y in zip(old,new))
    assert max(p['returnError'] for p in old+new)<=.002
    return dict(directedCentres=256,blocked=256,botLegs=82,botWorstMetres=max(
        v['error'] for r in bots for v in r['turns']),routes=136,crossings=24,rooms=16,
        sight=32,signal=8,signalMarginM=margin,returns=160,worstDoorMetres=max(v['returnError'] for v in new),
        changedDoorErrors=sum(x['returnError']!=y['returnError'] for x,y in zip(old,new)))


def shot_summary(raw,record):
    expected=record['kiln']['circuits']['openingPairs']
    assert sorted(expected)==['a1>c8','a5>c6','a6>c7','a7>c6','a8>c8']
    assert raw['comparison']['passed'] and not raw['comparison']['newDamage']
    result={}
    for tag in ('before','after'):
        shots=raw[tag]
        assert shots['acceptedShots']==181376
        totals={f['fixture']:f['damagingShots'] for f in shots['fixtures']}
        assert not any(f['interveningHits'] for f in shots['fixtures'])
        survived={pair:goal for pair,goal in expected.items() if tag=='before' or pair!=PAIR}
        assert len(raw['aims'])==109 and len(shots['damage'])==48*len(survived)
        signatures=set()
        for row in shots['damage']:
            p=row['pose']
            pair=p['shooter']+'>'+p['target']
            assert p['target']==row['victim']
            offsets={kind:[raw['aims'][i]['metres'] for i in row['aimIndices']
                           if raw['aims'][i]['sweep']==kind] for kind in ('legacy','chord')}
            assert survived[pair]==offsets
            signatures.add((row['fixture'],*p.values()))
        assert len(signatures)==len(shots['damage'])
        result[tag]=dict(damaging=totals,uniform=totals['uniformWayfinder']+totals['uniformFitter'],
            hitsPerStanceAndRoster={p:sum(len(v) for v in survived.get(p,{}).values()) for p in expected})
    assert (result['before']['uniform'],result['after']['uniform'])==(760,464)
    return dict(acceptedPerEdition=181376,angles=109,uniformPerEdition=111616,
                interveningHits=0,newDamage=0,**result)


def dense(data):
    rows=data['rows']
    assert len({(r['model'],r['source'],r['crouch'],r['targetLow']) for r in rows})==len(rows)==16
    assert all(r['accepted']==901 and (r['source']=='a6' or not r['damage']) for r in rows)
    assert all(r['damage']==rows[0]['damage'] for r in rows if r['source']=='a6')
    return sum(len(r['damage']) for r in rows)


def access(before,after):
    rows=[]
    assert len(before)==len(after)==160
    for a,b in zip(before,after):
        assert all(a[k]==b[k] for k in ('team','seat','goal','origin'))
        assert a['arrived'] and b['arrived'] and a['plans'] and b['plans']
        assert not a['contacts'] and not b['contacts']
        if a!=b:
            rows.append(dict(team=a['team'],seat=a['seat'],goal=a['goal'],deltaTicks=b['ticks']-a['ticks']))
    return rows


def compare(blob):
    record=read(BASE)
    before,after=blob['before'],blob['after']
    revisions=[x['revision'] for x in (before,after)]
    mesh=blob['mesh']
    wing=mesh['block']
    cover=mesh['cover']
    assert mesh['map']==[before['mapSha256'],after['mapSha256']]
    assert wing==dict(id='kiln-screen-return',kind='furniture',x=12.222,z=-17.735,w=.4,d=.28,h=1.85)
    assert abs(wing['z']-wing['d']/2-cover['z']-cover['d']/2)<1e-8
    art=mesh['geometry']
    assert art['instance']==dict(mesh='kiln-yard-paving',position=[0,0,0],scale=[1,1,1],rotationY=0)
    assert len(art['faces'])==6 and all(v['material']=='yardEdge' for v in art['faces'])
    for x,y,z in art['vertices']:
        assert abs(abs(x-wing['x'])-.2)<1e-9 and y in (0,1.85) and abs(abs(z-wing['z'])-.14)<1e-9
    routes=route_summary(before,after)
    hits=shot_summary(blob['hits'],record)
    for tag,rev in zip(('before','after'),revisions):
        assert all(blob[k+tag]['mapRevision']==rev for k in ('access-','dense-','deck-'))
        assert blob['hits'][tag]['mapRevision']==rev
        assert blob['hits'][tag]['serverSha256']==before['serverSha256']
    assert dense(blob['dense-before'])==2456 and dense(blob['dense-after'])==0
    assert blob['dense-before']['rows'][0]['damage']==list(range(-449,-142))
    trials={}
    original=blob['access-before']['runs']
    assert set(blob['trials'])==set(TRIALS)
    for name,r in blob['trials'].items():
        moving=r['moving']
        assert r['access-after']['mapRevision']==moving['revision']==r['dense-after']['mapRevision']
        assert moving['samples']==92160 and moving['priorRevision']==revisions[0]
        delta=access(original,r['access-after']['runs'])
        trials[name]=dict(parameters=TRIALS[name],screened=moving['screened'],exposed=moving['exposed'],
            positions=moving['positionChanges'],changedArrivals=sum(v['deltaTicks']!=0 for v in delta),
            latestTicks=max(row['deltaTicks'] for row in delta),denseHits=dense(r['dense-after']))
    moved=blob['moving']
    assert moved['revision']==revisions[1] and moved['priorRevision']==revisions[0]
    assert (moved['screened'],moved['exposed'],moved['positionChanges'])==(208,0,86)
    assert not moved['added'] and len(moved['shifted'])==86 and blob['verdict']['issue']
    assert {(p['cyanAtA'],p['seat'],p['tick']) for p in moved['shifted']}=={
        (side,4,t) for side in (True,False) for t in range(317,360)}
    for field in ('access-after','dense-after'):
        assert blob[field]==blob['trials'][SELECTED][field]
    races=[blob['deck-'+tag] for tag in ('before','after')]
    deck=[[r['summary'][k] for k in ('cyanFirstEntries','amberFirstEntries','tiedEntries')] for r in races]
    assert deck==[[62,66,0],[63,65,0]]
    changes=[]
    for old,new in zip(*(r['sides'] for r in races),strict=True):
        for a,b in zip(old['seats'],new['seats'],strict=True):
            if a!=b:
                changes.append(dict(team=old['team'],seat=a['slot'],before=a,after=b))
    assert [p['seat'] for p in changes]==[5,8]
    flips=[]
    for cyanMark,amberMark in [('A','B'),('B','A')]:
        for i in range(8):
            for j in range(8):
                times=[[r['sides'][0]['seats'][i]['mark'+cyanMark+'DeckTicks'],
                        r['sides'][1]['seats'][j]['mark'+amberMark+'DeckTicks']] for r in races]
                if (times[0][0]<times[0][1])!=(times[1][0]<times[1][1]):
                    flips.append(dict(cyan=i+1,amber=j+1,cyanMark=cyanMark,amberMark=amberMark,times=times))
    assert flips==[dict(cyan=5,amber=6,cyanMark='B',amberMark='A',times=[[577,568],[521,568]])]
    return dict(server=before['serverSha256'],revisions=revisions,selected=SELECTED,block=wing,
         route=routes,shots=hits,dense=dict(accepted=14416,before=2456,after=0,hitMm=[-449,-143]),
         trials=trials,moving=dict(samples=92160,screened=208,exposed=0,changedPositions=86,
             strictGatePassed=False,reason=blob['verdict']['issue']),
         deck=dict(firstEntries=deck,changes=changes,flips=flips),extraBotTrips=160,
         changedBotTrips=access(original,blob['access-after']['runs']))


def seal(pub,work):
    OUT.mkdir(exist_ok=True,parents=True)
    files='before after access-before access-after moving verdict hits dense-before dense-after deck-before deck-after'
    blob={key:read(work/(key+'.json')) for key in files.split()}
    blob['mesh']=measure_mesh(pub,work)
    trials={}
    for label in TRIALS:
        group={key:read(work/label/(key+'.json')) for key in ('moving','dense-after','access-after')}
        for k in ('added','shifted'):
            group['moving'].pop(k,None)
        trials[label]=group
    blob['trials']=trials
    results=compare(blob)
    path=OUT/'trials.json.gz'
    path.write_bytes(gzip.compress(json.dumps(blob,separators=(',',':')).encode(),mtime=0))
    (OUT/'comparison.json').write_bytes((json.dumps(dict(results,sha256=digest(path)),indent=2)+'\n').encode())


def verify():
    path=OUT/'trials.json.gz'
    summary=compare(json.loads(gzip.decompress(path.read_bytes())))
    measured=json.loads(json.dumps(dict(summary,sha256=digest(path))))
    assert measured==read(OUT/'comparison.json')
    print('Verified 13 private shapes, 256 blocked centres, 181376 shots + 14416 dense shots per build.')
    print('Routes passed. Strict moving gate rejected 86 position changes. Keep this private.')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('capture','seal','verify'))
    p.add_argument('publication',nargs='?',type=Path)
    p.add_argument('work',type=Path,nargs='?')
    args=p.parse_args()
    if not __debug__:
        p.error('Enable assertions')
    if args.action!='verify':
        pub,work=args.publication.resolve(),args.work.resolve()
        if work==pub or pub in work.parents or work in pub.parents:
            p.error('Use a separate scratch directory')
        if args.action=='capture':
            build(pub,work)
            scan(pub,work)
            prepare(pub,work,*TRIALS[SELECTED])
            for action in ('routes','damage','race'):
                run(pub,work,action)
        seal(pub,work)
    verify()
