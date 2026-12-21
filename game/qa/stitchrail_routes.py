"""Stitchrail. Keep the north rack and measure the new west binding."""
import argparse
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess

import boundleaf_routes as history
import airwave_routes as prior
from playwright.sync_api import sync_playwright
from foilmark_routes import model, question, ray_key
from tiller_views import digest, store, read

WORK=prior.WORK=prior.WORK.parent/'stitchrail-routes'
qa=prior.qa
ROOT=prior.ROOT
OUT=ROOT/'stitchrail/routes'
STAGES=prior.STAGES
PARTS=prior.PARTS
TW=prior.tw


def rewrite(source,patches):
    for old,new in patches:
        assert old in source,old
        source=source.replace(old,new)
    return source


def west(stage,pub):
    # Use the identical room mechanics. Move endpoints to the west rack
    # and centre its close-up control at the right-hand sheet.
    code=rewrite((qa/'airwave_routes.cs').read_text(),[
        ('world.Blocks[15]','world.Blocks[14]'),
        ('4.818','.118'),('3.382','-1.318'),('("seam",4.1)','("seam",-.6)'),
        ('new(x,24.10),new(x,29.10)','new(x,22.30),new(x,27.30)'),
        ('new(1.60,z),new(6.60,z)','new(-3.05,z),new(1.85,z)'),
        ('new(4,28),new(4,25),new(4,28)','new(-1,26),new(-1,23),new(-1,26)'),
        ('side>0?30.3:23.70','side>0?28.50:21.90'),
        ('4.10-sign','-.60-sign'),('actor.X-4.10','actor.X+.60')])
    geom=rewrite((qa/'airwave_routes.mjs').read_text(),[
        ('"./ParallaxArrivals/scene_segments.mjs"',json.dumps((qa/'ParallaxArrivals/scene_segments.mjs').as_uri())),
        ('blocks[15]','blocks[14]'),('=>z>26','=>z>23 && z<26'),
        ('north rack is the only object in this model above z 26','west rack is the only object between z 23 and 26')])
    d=WORK/stage/'west'
    d.mkdir(exist_ok=True,parents=True)
    (d/'rack.cs').write_bytes(code.encode())
    (d/'art.mjs').write_bytes(geom.encode())
    spec=(qa/'sunplume_routes.csproj').read_text().replace('<Compile Include="','<Compile Include="'+qa.as_posix()+'/')
    spec=spec.replace(qa.as_posix()+'/sunplume_routes.cs','rack.cs').replace('</ItemGroup>',
        f'<Compile Include="{qa.as_posix()}/BotNavigationChecks/CinderRoomDamage.cs"/>'
        f'<Compile Include="{qa.as_posix()}/BotNavigationChecks/OccupiedOpeningDamage.cs"/></ItemGroup>')
    project=d/'Rack.csproj'
    project.write_bytes(spec.encode())
    subprocess.run(['dotnet','build',project,'-c','Release','--artifacts-path',d/'obj','-o',d/'bin',
                    '-p:GameDir='+str(pub),'-v:q'],check=True)
    subprocess.run(['dotnet',d/'bin/BotNavigationChecks.dll',pub,d/'rack.json'],check=True)
    subprocess.run(['node',d/'art.mjs',pub,d/'rack.json',d/'art.json'],check=True)


def queries(page,west,book,library):
    original=prior.cases(page,book,library)
    result={key if key.startswith('shelf/') else 'north/'+key:q for key,q in original.items()}
    roster=west['roster']
    assert roster==book['roster']
    for r in west['rays']:
        result['west/'+ray_key(r)]=question(roster,model(r['observer']),r['target'],4500,
                                            {r['target']:model(r['rival'])})
    for passage in west['runs']:
        who=passage['id']
        frames=passage['frames']
        updates=[dict(tick=f['tick'],actor=model(f['actor'])) for f in frames]
        delayed=page.evaluate(TW.f.GAIT,updates)
        # Thirteen samples across each sheet and one on the centre seam.
        ticks=[min(range(len(frames)),key=lambda i:abs(frames[i]['actor']['x']-x/100))
               for x in [*range(-192,-71,10),-60,*range(-48,73,10)]]
        assert len(set(ticks))==27
        face='north' if passage['side']>0 else 'south'
        for i in ticks:
            bot=model(frames[i]['actor'])
            eye=model(passage['eye'])
            eye['yaw']=math.atan2(bot['x']-eye['x'],bot['z']-eye['z'])
            key=f"west/pass/{face}/{who}/{'C' if passage['low'] else 'S'}/{i}"
            for label,pose in [('current',dict(delayed[i],**bot)),('shown',delayed[i])]:
                result[key+'/'+label]=question(roster,eye,who,4500+i*1000/60,{who:pose})
    assert len(result)==1160
    return result


def capture(stage,url,part):
    west=prior.load(WORK/stage/'west/rack.json')
    north=prior.load(WORK/stage/'rack/rack.json')
    shelf=prior.load(prior.shelf_path(stage))
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
        if part=='bare':
            page.route('**/loadout-model.js*',lambda route:TW.f.hook(route,'body'))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(prior.OPEN)
        revision=page.evaluate(prior.LOAD.replace('view.art.skyline','view.art?.skyline'),prior.WORLD)
        page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
        assert revision==north['mapRevision']==west['mapRevision']==shelf['revision']
        probes=queries(page,west,north,shelf)
        points=[[p[k]for k in ('x','z')]for q in probes.values()
                for p in (q['camera'],next(r for r in q['actors']if r['id']==q['target']))]
        floors=page.evaluate("""pts=>pts.map(([x,z])=>[x,z,view.floorAt(x,z),view.floorAt.heightAt(x,z),
            view.layout.blocks.some(b=>Math.abs(x-b.x)<.45+b.w/2-1e-6 && Math.abs(z-b.z)<.45+b.d/2-1e-6)])""",points)
        assert all(not f[-1]for f in floors)
        r=dict(revision=revision,chrome=browser.version,poses=digest(probes),floors=digest(floors),masks={})
        for engine,mode in TW.MODES.items():
            TW.f.prepare(page,mode if engine!='canvas' else '800-off')
            if engine=='canvas':
                page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",TW.f.SOFTWARE)
            rows=r['masks'][engine]=TW.f.distinct(page,probes)
            store(WORK/stage/(part+'.json.gz'),r)
            print(stage,part,engine,len(rows),'visible',sum(bool(v['body']) for v in rows.values()),flush=True)
        page.close()


def stage_capture(stage,pub,url):
    west(stage,pub)
    prior.room(stage,pub)
    prior.shelf(stage,pub)
    prior.geometry(stage,pub)
    for part in PARTS:
        capture(stage,url,part)


def controls(part):
    # Restore the final Boundleaf pass from its archived baseline and edits.
    previous=history.load_pass(part)[1]
    return {m:{k if k.startswith('shelf/') else 'north/'+k:v for k,v in rows.items()}
            for m,rows in previous['masks'].items()}


def pack():
    OUT.mkdir(parents=True,exist_ok=True)
    store(OUT/'openings.json.gz',prior.load(WORK/'openings.json'))
    for stage in STAGES:
        folder=WORK/stage/'west'
        north=prior.package(stage)
        assert north['rack']['mapRevision']==prior.load(folder/'rack.json')['mapRevision']
        if stage=='before':
            assert north==read(history.OUT/'after.json.gz')
        west_only=dict(rack=prior.load(folder/'rack.json'),art=prior.load(folder/'art.json'),
                       north=north if stage=='after' else digest(north))
        raw=json.dumps(west_only,separators=(',',':')).encode()
        (OUT/f'{stage}.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    for part in PARTS:
        first,last=[read(WORK/s/(part+'.json.gz'))for s in STAGES]
        for name in ('poses','floors','chrome'):
            assert first[name]==last[name]
        original=controls(part)
        baseline,changes={},{}
        for mode,rows in first['masks'].items():
            repeated={k:v for k,v in rows.items() if not k.startswith('west/')}
            assert original[mode]==repeated
            baseline[mode]={k:v for k,v in rows.items() if k.startswith('west/')}
            new=last['masks'][mode]
            assert rows.keys()==new.keys()
            changes[mode]={k:{f:x for f,x in v.items()if rows[k][f]!=x}
                           for k,v in new.items()if rows[k]!=v}
        store(OUT/f'before-{part}.json.gz',dict(first,masks=baseline))
        store(OUT/f'after-{part}.json.gz',dict(revision=last['revision'],rows=changes,
                                              base=digest(first),full=digest(last)))


def readings(part):
    first=read(OUT/f'before-{part}.json.gz')
    delta=read(OUT/f'after-{part}.json.gz')
    for mode,earlier in controls(part).items():
        first['masks'][mode].update(earlier)
    assert digest(first)==delta['base']
    result={m:{k:dict(v,**delta['rows'][m].get(k,{}))for k,v in rows.items()}
            for m,rows in first['masks'].items()}
    last=dict(first,revision=delta['revision'],masks=result)
    assert digest(last)==delta['full']
    return first,last


def check_native(records,west_rack):
    before,after=records.values()
    book=after['rack']
    assert dict(before['rack'],mapRevision=book['mapRevision'],server=book['server'])==book
    block=book['block']
    if west_rack:
        assert block==dict(x=-.6,z=24.8,w=3.6,d=.38,h=2.2)
        goals=[dict(x=-1,z=z) for z in (26,23,26)]
    else:
        assert block==dict(x=4.1,z=26.6,w=3.5,d=.36,h=2.2)
        goals=[dict(x=4,z=z) for z in (28,25,28)]
    visits=book['visits']
    assert len(book['roster'])==16 and len(visits)==48
    for who in book['roster']:
        assert [v['goal']for v in visits if v['id']==who]==goals
    ticks=sum(v['ticks']for v in visits)
    assert ticks==(22742 if west_rack else 21145)
    assert all(v['contacts']==0 for v in visits)
    far=max(math.hypot(v['end']['x']-v['goal']['x'],v['end']['z']-v['goal']['z']) for v in visits)
    assert far<.26
    gaps=[]
    runs=book['runs']
    assert len(runs)==8
    for run in runs:
        assert len({f['actor']['wallContactSequence'] for f in run['frames']})==1
        for frame in run['frames']:
            actor=frame['actor']
            assert frame['sight'] and actor['grounded'] and actor['crouching']==run['low']
            gaps.append(1000*((actor['z']-block['z'])*run['side']-block['d']/2-.45))
    assert len(gaps)==628 and min(gaps)>18
    a,b=before['art'],after['art']
    assert a['steps']==b['steps']==628
    assert a['source']!=b['source'] and a['transforms']!=b['transforms']
    rays=book['rays']
    assert len(rays)==len({ray_key(r)for r in rays})==216
    unique={digest({k:v for k,v in r.items() if k not in ('side','mm')})for r in rays}
    assert len(unique)==(216 if west_rack else 208)
    clear=0
    holes={}
    near=[]
    shifted=[]
    for r,old,new in zip(rays,a['shot'],b['shot'],strict=True):
        hit=r['mm']>0
        assert r['sight']==r['reaches']==hit
        assert r['recipient']==(r['target'] if hit else None)
        if hit:
            assert r['entry'] is r['hit'] is old is new is None
            clear+=1
            continue
        assert abs(r['entry']-r['hit'])<1e-6
        assert new and new[0]=='cinder-endpaper-marbling'
        assert new[3]>=r['entry']-1e-6
        if old and old[2:]!=new[2:]:
            # Compare first visible surfaces separately from the solid obstacle.
            # A flush inlay can change depth on an already blocked line.
            assert old[0]==new[0]
            shift=(new[3]-old[3])*1000
            if not west_rack:
                assert r['side'] in ('west','east') and r['mm']==-180
                assert old[2]==new[2]=='bindOakLate' and 2.999<shift<3.010
            else:
                assert -133.4<shift<-11.99
            shifted.append(shift)
        if old is None:
            name=r['side']
            holes[name]=holes.get(name,0)+1
            near.append(max(0,1000*(new[3]-r['entry'])))
    assert len(shifted)==(32 if west_rack else 16)
    assert clear==96 and sum(bool(h)for h in b['shot'])==120
    assert holes==(dict(north=16,south=16,west=16,east=16,seam=8) if west_rack else {})
    return dict(legs=len(visits),ticks=ticks,contacts=0,reachedWithinMm=round(far*1000,4),
                passes=len(runs),closeTicks=len(gaps),clearanceMm=round(min(gaps),4),
                shots=len(rays),distinct=len(unique),hits=clear,blocked=120,closed=len(near),
                unmarked=0,gapBySide=holes,box=[b['lo'],b['hi']],
                shifted=len(shifted),depthChangeMm=[round(f(shifted),4)for f in (min,max)],
                depthBehindBoxMm=[round(f(near),4)for f in (min,max)]if near else None)


def summary(rows,old,keys):
    changed={k for k in keys if rows[k]!=old[k]}
    covered={k for k in changed if rows[k]['bodyHash']!=old[k]['bodyHash']}
    assert all({f for f in rows[k]if rows[k][f]!=old[k][f]} <=
               {'onBody','onBodyDelta','colourDeltaHash','colourSupportHash'} for k in changed-covered)
    hidden=[k for k in keys if old[k]['onBody'] and not rows[k]['onBody']]
    values=dict(samples=len(keys),visible=sum(bool(rows[k]['onBody'])for k in keys),
                beforeVisible=sum(bool(old[k]['onBody'])for k in keys),hidden=sorted(hidden),
                minimum=min(rows[k]['onBody']for k in keys),changedReadings=len(changed),
                changedFootprints=len(covered),colourOnly=len(changed-covered),
                changedPixelCounts=sum(rows[k]['body']!=old[k]['body']for k in keys))
    for label,metric in [('coverageWorst','body'),('worst','onBody')]:
        initial=[k for k in keys if old[k][metric]]
        if initial:
            k=min(initial,key=lambda k:(rows[k][metric]/old[k][metric],k))
            values[label]=dict(key=k,before=old[k][metric],after=rows[k][metric],
                               retainedPercent=round(100*rows[k][metric]/old[k][metric],4))
    return values


def groups(baseline,keys):
    sections={name:[]for name in ('clear','blocked','seam','edges','prior')}
    for r,h in zip(baseline['rack']['rays'],baseline['art']['shot'],strict=True):
        key='west/'+ray_key(r)
        if r['recipient']:
            sections['clear'].append(key)
        else:
            sections['blocked'].append(key)
            extra='prior' if h else 'seam' if r['side']=='seam' else 'edges'
            sections[extra].append(key)
    assert [len(v)for v in sections.values()]==[96,120,8,64,48]
    for label in ('current','shown'):
        sections[label]=[k for k in keys if k.startswith('west/pass/') and k.endswith('/'+label)]
        assert len(sections[label])==216
    for name,n in [('north',424),('shelf',88)]:
        sections[name]=[k for k in keys if k.startswith(name+'/')]
        assert len(sections[name])==n
    return sections


def visibility(part,versions,baseline):
    first,second=readings(part)
    assert [first['revision'],second['revision']]==[v['revision']for v in versions.values()]
    assert first['masks'].keys()==second['masks'].keys()==TW.MODES.keys()
    result={}
    for mode,rows in second['masks'].items():
        old=first['masks'][mode]
        assert rows.keys()==old.keys() and len(rows)==1160
        data=summary(rows,old,rows)
        for group,subset in groups(baseline,rows).items():
            data[group]=summary(rows,old,subset)
        for label in ('clear','current','shown'):
            assert data[label]['visible']==data[label]['samples']
        assert data['shelf']['changedReadings']==0
        for group,expected in [('northClear',96),('northBlocked',120),('northPassing',208)]:
            def belongs(k):
                if not k.startswith('north/'):
                    return False
                if k.startswith('north/pass/'):
                    return group=='northPassing'
                return group==('northClear' if int(k.split('/')[2])>0 else 'northBlocked')
            keys=[k for k in rows if belongs(k)]
            assert len(keys)==expected
            data[group]=summary(rows,old,keys)
        assert data['northClear']['visible']==96 and not data['north']['hidden']
        assert data['northPassing']['changedFootprints']==0
        assert data['northClear']['coverageWorst']['retainedPercent']>=100
        assert data['edges']['visible']==56 and data['seam']['visible']==8
        assert len(data['blocked']['hidden'])==16
        assert data['shown']['changedFootprints']==data['current']['changedFootprints']==0
        result[mode]=data
    return dict(poses=second['poses'],floors=second['floors'],chrome=second['chrome'],controls=result)


def verify(write=False):
    copies={s:read(OUT/(s+'.json.gz'))for s in STAGES}
    north={'before':read(history.OUT/'after.json.gz'),'after':copies['after']['north']}
    assert digest(north['before'])==copies['before']['north']
    versions={k:prior.build(v)for k,v in copies.items()}
    assert versions['before']==prior.load(history.OUT/'comparison.json')['builds']['after']
    assert versions['after']['revision']=='f2d22f9c27f96fd997777cdb1eb46602a22f3be193a8cfdb8b0e5e06aee9b9c6'
    assert versions['after']['marbling']=='40de2363b7dfad55ac7a9cf2a0cd5271aee68756b36f34e29734082a0f65b173'
    for stage in STAGES:
        assert versions[stage]==prior.build(north[stage])
    masks={p:visibility(p,versions,copies['before']) for p in PARTS}
    for field in ('poses','floors','chrome'):
        assert masks['equipped'][field]==masks['bare'][field]
    tests=[v for p in masks.values() for v in p['controls'].values()]
    coverage={k:sum(t[k] for t in tests)for k in ('samples','changedFootprints','changedPixelCounts','colourOnly')}
    coverage['hidden']=sum(len(t['hidden'])for t in tests)
    for name in ('clear','blocked','current','shown','edges','seam','prior','north','northClear','northBlocked','northPassing','shelf'):
        coverage[name]={k:sum(t[name][k]for t in tests)for k in
                        ('samples','beforeVisible','visible','changedReadings','changedFootprints','colourOnly')}
        coverage[name]['minimum']=min(t[name]['minimum']for t in tests)
    prior.OUT=OUT
    result=dict(builds=versions,visits=check_native(copies,True),north=check_native(north,False),
                openings=prior.check_openings(versions),shelf=prior.check_library(north),
                coverage=coverage,masks=masks,
                sha256={p.name:sha256(p.read_bytes()).hexdigest()for p in sorted(OUT.glob('*.json.gz'))})
    path=OUT/'comparison.json'
    if write:
        path.write_bytes((json.dumps(result,indent=2)+'\n').encode())
    assert prior.load(path)==result
    print('Verified both racks, 96 bot legs, 1,256 passing steps, 432 shots, 72 repaired lines and 9,280 paired actor views.')


def stage_capture(stage,pub,url):
    west(stage,pub)
    prior.room(stage,pub)
    prior.shelf(stage,pub)
    prior.geometry(stage,pub)
    for part in PARTS:
        capture(stage,url,part)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('capture','verify'))
    parser.add_argument('--before',type=Path,default=WORK.parent/'boundleaf-live')
    parser.add_argument('--after',type=Path,default=WORK.parent/'stitchrail-live')
    parser.add_argument('--baseline-url',default='http://127.0.0.1:5081')
    parser.add_argument('--candidate-url',default='http://127.0.0.1:7264')
    args=parser.parse_args()
    if args.mode=='capture':
        pubs=[args.before.resolve(),args.after.resolve()]
        for stage,pub,url in zip(STAGES,pubs,(args.baseline_url,args.candidate_url)):
            stage_capture(stage,pub,url)
        prior.opening(*pubs)
        pack()
    verify(args.mode=='capture')
