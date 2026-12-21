"""Airwave. Walk past the two faces of the north print and replay the older shelf controls."""
import argparse
from hashlib import sha256
from pathlib import Path
import gzip
import json
import math
import subprocess

from playwright.sync_api import sync_playwright
import twinfoil_routes as tw
from foilmark_routes import model, question, ray_key
from tiller_views import digest, read, store, OPEN, LOAD

qa=Path(__file__).resolve().parent
ROOT=qa.parent/'verification/arda-worlds'
OUT=ROOT/'airwave/routes'
WORK=qa.parents[1]/'.local-check/airwave-routes'
STAGES=('before','after')
PARTS=('equipped','bare')
WORLD='cinder-library'


def load(path):
    return json.loads(path.read_bytes())


def feed(stage):
    return WORK if stage=='before' else WORK/'after'/'library'


def shelf_path(stage,part='readability'):
    return feed(stage)/'sealed'/('before-cinder-'+part+'.json')


def shelf(stage,pub):
    dest=feed(stage)
    (dest/'sealed').mkdir(parents=True,exist_ok=True)
    d=WORK/stage/'shelf'
    d.mkdir(parents=True,exist_ok=True)
    subprocess.run(['dotnet','build',qa/'lantern_arrivals.csproj','-c','Release',
                    '--artifacts-path',d/'obj','-o',d/'bin',f'-p:GameDir={pub}','-v:q'],check=True)
    subprocess.run(['dotnet',d/'bin/BotNavigationChecks.dll',pub,
                    dest/'before-native.json',shelf_path(stage,'static')],check=True)
    subprocess.run(['node',qa/'lantern_arrivals.mjs',pub,dest,'before'],check=True)


def room(stage,pub):
    d=WORK/stage/'rack'
    d.mkdir(parents=True,exist_ok=True)
    spec=(qa/'sunplume_routes.csproj').read_text().replace(
        '<Compile Include="sunplume_routes.cs"/>',
        '<Compile Include="airwave_routes.cs"/><Compile Include="BotNavigationChecks/CinderRoomDamage.cs"/>'
        '<Compile Include="BotNavigationChecks/OccupiedOpeningDamage.cs"/>')
    project=d/'Rack.csproj'
    project.write_bytes(spec.replace('<Compile Include="','<Compile Include="'+qa.as_posix()+'/').encode())
    subprocess.run(['dotnet','build',project,'-c','Release','--artifacts-path',d/'obj','-o',d/'bin',
                    '-p:GameDir='+str(pub),'-v:q'],check=True)
    subprocess.run(['dotnet',d/'bin/BotNavigationChecks.dll',pub,d/'rack.json'],check=True)


def cases(page,book,old):
    roster=book['roster']
    tests={ray_key(row):question(roster,model(row['observer']),row['target'],4500,
                                {row['target']:model(row['rival'])}) for row in book['rays']}
    assert len(tests)==216
    for visit in book['runs']:
        who=visit['id']
        frames=visit['frames']
        updates=[dict(tick=f['tick'],actor=model(f['actor'])) for f in frames]
        blended=page.evaluate(tw.f.GAIT,updates)
        # Thirteen lane stations span the north print. Keep the actual
        # nearest simulation frames and the matched 20 Hz displayed samples.
        ticks=[min(range(len(frames)),key=lambda i:abs(frames[i]['actor']['x']-x/100))
               for x in range(422,543,10)]
        assert len(set(ticks))==13
        side='north' if visit['side']>0 else 'south'
        for i in ticks:
            bot=model(frames[i]['actor'])
            cam=model(visit['eye'])
            cam['yaw']=math.atan2(bot['x']-cam['x'],bot['z']-cam['z'])
            key=f"pass/{side}/{who}/{'C' if visit['low'] else 'S'}/{i}"
            for kind,target in [('current',dict(blended[i],**bot)),('shown',blended[i])]:
                tests[key+'/'+kind]=question(roster,cam,who,4500+i*1000/60,{who:target})
    for label,row in old['labels'].items():
        if not row['victim'] and (row['aim']!=14 or row['tick'] not in (10,13)):
            continue
        original=old['poses'][label]
        for kind in ('current','shown'):
            q=dict(original)
            if kind=='shown':
                q['actors']=[q['presented'] if actor['id']==q['target'] else actor for actor in q['actors']]
            tests['shelf/'+label+'/'+kind]=q
    assert len(tests)==512
    return tests


def capture(stage,url,part):
    book=load(WORK/stage/'rack/rack.json')
    old=load(shelf_path(stage))
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
        if part=='bare':
            page.route('**/loadout-model.js*',lambda route:tw.f.hook(route,'body'))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
        page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
        assert revision==book['mapRevision']==old['revision']
        queries=cases(page,book,old)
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
            rows=result['masks'][engine]=tw.f.distinct(page,queries)
            print(stage,part,engine,len(rows),'visible',sum(bool(r['body'])for r in rows.values()),flush=True)
        page.close()
    store(WORK/stage/(part+'.json.gz'),result)



def opening(before,after):
    subprocess.run(['dotnet',WORK/'before/rack/bin/BotNavigationChecks.dll','--cinder-room-damage',
                    before,after,WORK/'openings.json'],check=True)


def geometry(stage,pub):
    subprocess.run(['node',qa/'airwave_routes.mjs',pub,WORK/stage/'rack/rack.json',
                    WORK/stage/'art.json'],check=True)


def package(stage):
    rack=load(WORK/stage/'rack/rack.json')
    return dict(rack=rack,art=load(WORK/stage/'art.json'),
                still=load(shelf_path(stage,'static')),shelf=load(shelf_path(stage)),
                native=load(feed(stage)/'before-native.json'),
                labels=load(shelf_path(stage,'readability-summary')))


def compress():
    OUT.mkdir(parents=True,exist_ok=True)
    store(OUT/'openings.json.gz',load(WORK/'openings.json'))
    tw.OUT=OUT
    for stage in STAGES:
        # The roster is a dictionary because the runner matches by name.
        # Preserve its original order, which also determines the draw order.
        raw=json.dumps(package(stage),separators=(',',':')).encode()
        (OUT/(stage+'.json.gz')).write_bytes(gzip.compress(raw,mtime=0))
        for part in PARTS:
            tw.write_pass(stage,part,read(WORK/stage/(part+'.json.gz')))


def build(v):
    return dict(server=v['rack']['server'],revision=v['rack']['mapRevision'],
                marbling=v['art']['source'],triangles=v['art']['count'])


def check_library(records):
    prior=ROOT/'bookcloth/cinder/native'
    old=load(prior/'after-cinder-readability-summary.json')
    ref=json.loads(gzip.decompress((prior/'after-cinder-readability.json.gz').read_bytes()))
    for v in records.values():
        m=build(v)
        labels,station,poses,feet=v['labels'],v['still'],v['shelf'],v['native']
        for ledger in (labels,station,poses,feet):
            assert ledger.get('revision',ledger.get('mapRevision'))==m['revision']
            assert ledger['serverSha256']==m['server']
        assert dict(poses,revision=ref['revision'],serverSha256=ref['serverSha256'])==ref
        assert labels['staticScene']['triangles']==m['triangles']
        assert labels['staticScene']['clear']==36 and not labels['staticScene']['unmarked']
        assert sum(labels['staticScene']['hits'].values())==332
        expected=dict(old,mapRevision=m['revision'],serverSha256=m['server'],
                      staticScene=dict(old['staticScene'],triangles=m['triangles']))
        for k in ['nativeSha256','feedSha256']:
            expected[k]=labels[k]
        assert labels==expected
        assert len(poses['labels'])==368 and len(station['trials'])==636
        assert sum(bool(t['actualRecipient']) for t in station['trials'])==540
        for stance in ('SS','SC','CS','CC'):
            for tick in (10,11,12,13):
                key=f'a7>c5/{stance}/14/{50*(tick-11)}'
                assert labels['labels'][key]['victim']==('c5' if tick in (11,12) else None)
                if tick in (10,13):
                    assert labels['stops'][key]['blocks']==[19 if tick==10 else 4]
    a,b=records.values()
    for name in ('native','still'):
        assert {k:v for k,v in a[name].items() if k not in ('serverSha256','revision','mapRevision')}=={
            k:v for k,v in b[name].items() if k not in ('serverSha256','revision','mapRevision')}
    return dict(stationary=636,stationaryHits=540,moving=368,movingHits=36,
                aim14={str(i):old['edges']['14/'+str(50*(i-11))] for i in (11,12)})


def check_openings(versions):
    rooms=read(OUT/'openings.json.gz')
    assert rooms['comparison']==dict(passed=True,newlyDamagingSamples=0,newDamage=[])
    for stage,v in versions.items():
        shots=rooms[stage]
        assert shots['mapRevision']==v['revision'] and shots['serverSha256']==v['server']
        assert shots['acceptedShots']==129056 and not shots['cornerNearCentre']
        assert all(not s['interveningHits'] for s in shots['fixtures'])
        assert [s['damagingShots'] for s in shots['fixtures']]==[380,380,0,0]
    assert dict(rooms['before'],mapRevision=versions['after']['revision'],
                serverSha256=versions['after']['server'])==rooms['after']
    return dict(shots=129056,hits=760,intercepted=0)


def checks(records):
    early,last=records.values()
    rack=last['rack']
    assert dict(early['rack'],server=rack['server'],mapRevision=rack['mapRevision'])==rack
    block=rack['block']
    assert block==dict(x=4.1,z=26.6,w=3.5,d=.36,h=2.2)
    visits=rack['visits']
    assert len(rack['roster'])==16
    assert len(visits)==48 and sum(v['ticks'] for v in visits)==21145
    assert not any(v['contacts'] for v in visits)
    for player in rack['roster']:
        assert [v['goal'] for v in visits if v['id']==player]==[dict(x=4,z=z) for z in [28,25,28]]
    distances=[math.hypot(v['end']['x']-4,v['end']['z']-v['goal']['z']) for v in visits]
    assert max(distances)<.15
    passes=rack['runs']
    assert {(r['id'],r['low'],r['side']) for r in passes}=={
        (p,c,s)for p in ('c1','a2')for c in (True,False)for s in (-1,1)}
    gaps=[]
    for run in passes:
        actor=[v['actor'] for v in run['frames']]
        assert min(a['x']for a in actor)<2 and max(a['x']for a in actor)>6
        assert len(set(a['wallContactSequence'] for a in actor))==1
        for row in run['frames']:
            p=row['actor']
            assert row['sight'] and p['grounded'] and p['crouching']==run['low']
            gaps.append(1000*((p['z']-block['z'])*run['side']-block['d']/2-.45))
    assert len(gaps)==628 and min(gaps)>18
    before,after=early['art'],last['art']
    assert before['lo']==after['lo'] and before['hi']==after['hi']
    assert before['transforms']!=after['transforms'] and before['source']!=after['source']
    assert [a['points'] for a in [before,after]]==[5940,7536]
    assert [a['count'] for a in [before,after]]==[57458,58262]
    assert before['steps']==after['steps']==628
    rays=rack['rays']
    assert len(rays)==len({ray_key(r)for r in rays})==216
    intersections=[]
    misses={}
    clear=0
    for r,e,l in zip(rays,before['shot'],after['shot'],strict=True):
        accepted=r['mm']>0
        assert r['sight']==r['reaches']==accepted
        assert r['recipient']==(r['target'] if accepted else None)
        assert bool(e)==bool(l)
        if accepted:
            assert r['hit'] is r['entry'] is e is None
            clear+=1
        else:
            assert abs(r['hit']-r['entry'])<1.e-6
            if not l:
                misses[r['side']]=misses.get(r['side'],0)+1
        if e!=l:
            assert r['side']=='print' and r['shooter']=='a2'
            intersections.append(dict(key=ray_key(r),before=e[2],after=l[2],closerMm=round(1000*(e[3]-l[3]),4)))
    assert clear==96 and len(intersections)==3 and sum(bool(s)for s in after['shot'])==48
    assert misses==dict(north=16,south=16,east=16,west=16,seam=8)
    return dict(legs=len(visits),ticks=sum(v['ticks'] for v in visits),contacts=0,
                reachedWithinMm=round(max(distances)*1000,4),passes=len(passes),
                closeTicks=len(gaps),clearanceMm=round(min(gaps),4),
                shots=len(rays),hits=clear,blocked=len(rays)-clear,unmarked=sum(misses.values()),gapBySide=misses,
                triangles=intersections,box=[after['lo'],after['hi']])


def visibility(part,versions,rack):
    tw.OUT=OUT
    a,b=[tw.load_pass(s,part) for s in STAGES]
    assert [a['revision'],b['revision']]==[v['revision'] for v in versions.values()]
    assert a['masks'].keys()==b['masks'].keys()==tw.MODES.keys()
    groups={'clear':[ray_key(r)for r in rack['rays']if r['recipient']],
            'blocked':[ray_key(r)for r in rack['rays']if not r['recipient']]}
    report={}
    for mode,rows in b['masks'].items():
        old=a['masks'][mode]
        assert rows.keys()==old.keys() and len(rows)==512
        edge={k for k in rows if old[k]['bodyHash']!=rows[k]['bodyHash']}
        assert all(k.startswith(('north/','south/')) and abs(int(k.split('/')[1]))<=40 for k in edge)
        for k in rows:
            if k.startswith('shelf/'):
                assert old[k]==rows[k]
            else:
                assert old[k]['onBody'] and rows[k]['onBody']
        colours={k for k in rows if rows[k]!=old[k]}-edge
        assert all({f for f in old[k] if rows[k][f]!=old[k][f]} <=
                   {'onBody','onBodyDelta','colourDeltaHash','colourSupportHash'} for k in colours)
        data=report[mode]=dict(samples=512,changedReadings=len(edge)+len(colours),changedFootprints=len(edge),
            colourOnly=len(colours),changedPixelCounts=sum(old[k]['body']!=rows[k]['body'] for k in edge),shelf={})
        for family in ('current','shown'):
            prefix=[k for k in rows if k.startswith('pass/') and k.endswith('/'+family)]
            assert len(prefix)==104
            groups[family]=prefix
            hits=[k for k in rows if k.startswith('shelf/') and '/14/' in k
                  and k.endswith('/'+family) and k.split('/')[-2] in ('0','50')]
            assert len(hits)==8
            data['shelf'][family]={k:rows[k]['onBody'] for k in hits}
            if part=='bare' and family=='shown':
                assert not any(data['shelf'][family].values())
        for group,keys in groups.items():
            low=min(keys,key=lambda k:(rows[k]['onBody']/old[k]['onBody'],k))
            retained=rows[low]['onBody']/old[low]['onBody']
            least=min(keys,key=lambda k:(rows[k]['body']/old[k]['body'],k))
            data[group]=dict(samples=len(keys),minimum=min(rows[k]['onBody']for k in keys),
                colourOnly=len(colours.intersection(keys)),
                changedPixelCounts=sum(old[k]['body']!=rows[k]['body']for k in keys),
                coverageWorst=dict(key=least,before=old[least]['body'],after=rows[least]['body'],
                                   retainedPercent=round(100*rows[least]['body']/old[least]['body'],4)),
                changedFootprints=len(edge.intersection(keys)),changedReadings=sum(rows[k]!=old[k] for k in keys),
                worst=dict(key=low,before=old[low]['onBody'],after=rows[low]['onBody'],
                           retainedPercent=round(100*retained,4)))
        assert data['clear']['changedFootprints'] + data['blocked']['changedFootprints']==len(edge)
    return dict(poses=b['poses'],floors=b['floors'],chrome=b['chrome'],controls=report)


def verify(write=False):
    records={stage:read(OUT/(stage+'.json.gz'))for stage in STAGES}
    versions={stage:build(v)for stage,v in records.items()}
    assert versions['before']['revision']=='9c8398be7235f2824af78ccf479bbe24edbdfbfe4808b38540ed8781bedc5ab5'
    assert versions['after']['revision']=='c839ad1f1f5ab2bd7621977f12dad91557fbfacd2c17397c0607c3a01cc976f8'
    assert versions['after']['marbling']=='3b3758ea5ac454570de8c404553331d48dd64487ef661631376034267adc44b8'
    masks={k:visibility(k,versions,records['after']['rack']) for k in PARTS}
    for key in ('poses','floors','chrome'):
        assert masks['equipped'][key]==masks['bare'][key]
    result=dict(builds=versions,visits=checks(records),shelf=check_library(records),
                openings=check_openings(versions),masks=masks,
                sha256={p.name:sha256(p.read_bytes()).hexdigest()for p in sorted(OUT.glob('*.json.gz'))})
    target=OUT/'comparison.json'
    if write:
        target.write_bytes((json.dumps(result,indent=2)+'\n').encode())
    assert load(target)==result
    print('Verified 48 bot legs and 628 close steps, 216 rack shots, 1,004 shelf controls,')
    print('129,056 opening shots per build and 4,096 paired actor projections.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('capture','verify'))
    parser.add_argument('--before',type=Path,default=WORK.parent/'nightpost-live')
    parser.add_argument('--after',type=Path,default=WORK.parent/'airwave-live')
    parser.add_argument('--baseline-url',default='http://127.0.0.1:5081')
    parser.add_argument('--candidate-url',default='http://127.0.0.1:7262')
    args=parser.parse_args()
    if args.mode=='capture':
        pubs=[args.before.resolve(),args.after.resolve()]
        for stage,pub,url in zip(STAGES,pubs,[args.baseline_url,args.candidate_url]):
            room(stage,pub)
            shelf(stage,pub)
            geometry(stage,pub)
            for part in PARTS:
                capture(stage,url,part)
        opening(*pubs)
        compress()
    verify(args.mode=='capture')
