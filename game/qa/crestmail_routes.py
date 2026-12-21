"""Crestmail. Test Parallax radio 3, both faces and clearance around the corners."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import sys

import airwave_routes as prior
import goldtrace_routes as gold
from foilmark_routes import model, question, ray_key
from stitchrail_routes import rewrite, summary
from tiller_views import digest, read, store

ROOT=prior.ROOT
OUT=ROOT/'crestmail/routes'
qa=prior.qa
WORK=qa.parents[1]/'.local-check/crestmail-routes'
STAGES=prior.STAGES
PARTS=prior.PARTS
NAV=gold.nav
WORLD='observatory'
RADIO=dict(x=8,z=-6.5,w=2.1,d=.95,h=1.85)


def native(stage,pub):
    d=WORK/stage
    d.mkdir(parents=True,exist_ok=True)
    # The room, bot route and close passage harness are shared with Airwave.
    # Keep the patch centre, outer edges, straps and dial as separate shot groups.
    code=(qa/'airwave_routes.cs').read_text()
    code=code[:code.index('if(args[0]')]+code[code.index('var pub ='):]
    code=rewrite(code,[
        ('"cinder-library"','"observatory"'),('world.Blocks[15]','world.Blocks[3]'),
        ('("print",4.818),("west-leaf",3.382),("seam",4.1)',
         '("patch",7.40465),("west-border",7.202),("east-border",7.607),'
         '("west-strap",7.1327),("east-strap",7.6766),("dial",8.3171)'),
        ('new(x,24.10),new(x,29.10)','new(x,-8.7),new(x,-4.3)'),
        ('new(1.60,z),new(6.60,z)','new(5.50,z),new(10.50,z)'),
        ('-180,-40,-4,4,40,180','-300,-180,-80,-40,-10,-4,4,10,40,80,180,300'),
        ('new(4,28),new(4,25),new(4,28)','new(8,-5),new(8,-8),new(8,-5)'),
        ('new(4.818,side>0?30.3:23.70)','new(7.40465,side>0?-4.3:-8.7)'),
        ('4.10-sign','8.00-sign'),('actor.X-4.10','actor.X-8.00')])
    (d/'Case.cs').write_bytes(code.encode())
    spec=(qa/'sunplume_routes.csproj').read_text().replace('<Compile Include="','<Compile Include="'+qa.as_posix()+'/')
    project=d/'Room.csproj'
    project.write_bytes(spec.replace(qa.as_posix()+'/sunplume_routes.cs','Case.cs').encode())
    subprocess.run(['dotnet','build',project,'-c','Release','--artifacts-path',d/'obj','-o',d/'bin',
                    '-p:GameDir='+str(pub),'-v:q'],check=True)
    subprocess.run(['dotnet',d/'bin/BotNavigationChecks.dll',pub,d/'room.json'],check=True)
    room=prior.load(d/'room.json')
    assert room['block']==RADIO
    assert room['server']==sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()


def paths(stage,pub):
    name='Stitchrail' if stage=='before' else 'Crestmail'
    subprocess.run([sys.executable,NAV.HERE/'run.py',stage,pub,WORK,name,'--world','parallax'],check=True)
    sealed=WORK/'sealed'
    assert read(sealed/f'{stage}-parallax-tracks.json.gz')['tracks']==read(gold.SUN/'after-parallax-tracks.json.gz')['tracks']


def cases(page,room):
    roster=room['roster']
    tests={ray_key(row):question(roster,model(row['observer']),row['target'],4500,
                                {row['target']:model(row['rival'])}) for row in room['rays']}
    assert len(tests)==432
    for passage in room['runs']:
        who=passage['id']
        frames=passage['frames']
        updates=[dict(tick=f['tick'],actor=model(f['actor'])) for f in frames]
        shown=page.evaluate(prior.tw.f.GAIT,updates)
        # Sample the emblem, dial and both corners on both sides of the body.
        ticks=[min(range(len(frames)),key=lambda i:abs(frames[i]['actor']['x']-x/100))
               for x in range(680,921,10)]
        assert len(set(ticks))==25
        side='north' if passage['side']>0 else 'south'
        for i in ticks:
            bot=model(frames[i]['actor'])
            eye=model(passage['eye'])
            eye['yaw']=math.atan2(bot['x']-eye['x'],bot['z']-eye['z'])
            key=f"pass/{side}/{who}/{'C' if passage['low'] else 'S'}/{i}"
            for kind,target in [('current',dict(shown[i],**bot)),('shown',shown[i])]:
                tests[key+'/'+kind]=question(roster,eye,who,4500+i*1000/60,{who:target})
    assert len(tests)==832
    return tests


def capture(stage,url,part):
    room=prior.load(WORK/stage/'room.json')
    f=prior.tw.f
    with prior.sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
        if part=='bare':
            page.route('**/loadout-model.js*',lambda route:f.hook(route,'body'))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(prior.OPEN)
        revision=page.evaluate(prior.LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
        page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
        assert revision==room['mapRevision'] and page.evaluate('view.layout.blocks[3]')==RADIO
        probes=cases(page,room)
        points=[[p[k] for k in ('x','z')]for q in probes.values()
                for p in (q['camera'],next(r for r in q['actors']if r['id']==q['target']))]
        floors=page.evaluate("""pts=>pts.map(([x,z])=>[x,z,view.floorAt(x,z),view.floorAt.heightAt(x,z),
            view.layout.blocks.some(b=>Math.abs(x-b.x)<.45+b.w/2-1e-6 && Math.abs(z-b.z)<.45+b.d/2-1e-6)])""",points)
        assert all(not p[-1] for p in floors)
        result=dict(revision=revision,chrome=browser.version,poses=digest(probes),floors=digest(floors),masks={})
        for engine,mode in prior.tw.MODES.items():
            f.prepare(page,mode if engine!='canvas' else '800-off')
            if engine=='canvas':
                page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",f.SOFTWARE)
            rows=result['masks'][engine]=f.distinct(page,probes)
            store(WORK/stage/(part+'.json.gz'),result)
            print(stage,part,engine,len(rows),'visible',sum(bool(r['body'])for r in rows.values()),flush=True)
        page.close()


def geometry(stage,pub):
    d=WORK/stage
    geom=(qa/'airwave_routes.mjs').read_text()
    geom=geom[:geom.index('const model=')]+'''
const model=scene.meshes.find(m=>m.id==="frontline-salvage");
const instance=scene.instances.find(i=>i.mesh===model.id && i.position[0]===8 && i.position[2]===-6.5);
const {position:[x0,y0,z0],rotationY:r,scale:[sx,sy,sz]}=instance;
const c=Math.cos(r),s=Math.sin(r);
const points=model.vertices.map(([x,y,z])=>[x0+c*x*sx+s*z*sz,y0+y*sy,z0-s*x*sx+c*z*sz]);
'''+geom[geom.index('const lo='):]
    geom=rewrite(geom,[
        ('"./ParallaxArrivals/scene_segments.mjs"',json.dumps((qa/'ParallaxArrivals/scene_segments.mjs').as_uri())),
        ('"cinder-library"','"observatory"'),('blocks[15]','blocks[3]'),
        ('source:hash(readFileSync(library("marbling.js")))',
         'source:hash(readFileSync(library("aperture.js"))),mesh:hash(JSON.stringify(model)),faces:model.faces.length,instance')])
    (d/'case.mjs').write_bytes(geom.encode())
    subprocess.run(['node',d/'case.mjs',pub,d/'room.json',d/'art.json'],check=True)


def pack():
    OUT.mkdir(parents=True,exist_ok=True)
    gold.OUT=OUT
    for stage in STAGES:
        folder=WORK/stage
        room=prior.load(folder/'room.json')
        art=prior.load(folder/'art.json')
        if stage=='after':
            old=prior.load(WORK/'before/room.json')
            assert dict(old,server=room['server'],mapRevision=room['mapRevision'])==room
            room=dict(server=room['server'],mapRevision=room['mapRevision'],full=digest(room))
        store(OUT/f'{stage}.json.gz',dict(room=room,art=art))
        store(OUT/f'{stage}-paths.json.gz',prior.load(WORK/f'sealed/{stage}-parallax.json'))
        for part in PARTS:
            gold.write_pass(stage,part,read(folder/(part+'.json.gz')))


def confirm(room,start,end):
    block=room['block']
    assert block==RADIO
    assert len(room['roster'])==16
    visits=room['visits']
    assert len(visits)==48 and all(v['contacts']==0 for v in visits)
    for who in room['roster']:
        assert [v['goal'] for v in visits if v['id']==who]==[dict(x=8,z=z) for z in (-5,-8,-5)]
    steps=sum(v['ticks'] for v in visits)
    error=max(math.hypot(v['end']['x']-v['goal']['x'],v['end']['z']-v['goal']['z']) for v in visits)
    assert steps==10902 and error<.255
    runs=room['runs']
    assert len({(r['id'],r['side'],r['low'])for r in runs})==8
    walks=[]
    for r in runs:
        assert len({f['actor']['wallContactSequence'] for f in r['frames']})==1
        for i,f in enumerate(r['frames']):
            p=f['actor']
            assert f['sight'] and f['tick']==i and p['grounded'] and p['crouching']==r['low']
            walks.append(1000*((p['z']-block['z'])*r['side']-block['d']/2-.45))
    assert min(walks)>18 and len(walks)==start['steps']==end['steps']==628
    assert start['mesh']!=end['mesh'] and start['transforms']!=end['transforms']
    assert all(start[k]==end[k]for k in ('instance','lo','hi'))
    groups={key:[] for key in ('clear','blocked','gap','case','patch')}
    assert len(room['rays'])==len({ray_key(r)for r in room['rays']})==432
    margins=[]
    changed={}
    gaps={}
    for r,a,b in zip(room['rays'],start['shot'],end['shot'],strict=True):
        key=ray_key(r)
        clear=r['mm']>0
        assert r['observer']['id']==r['shooter'] and r['rival']['id']==r['target']
        assert r['observer']['crouching']==r['low'] and r['rival']['crouching']==r['targetLow']
        assert r['reaches']==r['sight']==clear
        assert r['recipient']==(r['target'] if clear else None)
        if r['mm']:
            values=gold.pulse_margins(r,block)
            assert all(abs(v-r['mm'])<2.001 and (v>0)==clear for v in values)
            margins.extend(map(abs,values))
        groups['clear' if clear else 'blocked'].append(key)
        if clear:
            assert r['hit'] is r['entry'] is a is b is None
            continue
        assert abs(r['hit']-r['entry'])<1e-6
        assert bool(a)==bool(b)
        if a is None:
            groups['gap'].append(key)
            gaps[r['side']]=gaps.get(r['side'],0)+1
            continue
        groups['case'].append(key)
        assert a[0]==b[0]=='frontline-salvage'
        if r['side']=='patch':
            groups['patch'].append(key)
        if a[2:]!=b[2:]:
            changed[key]=dict(old=a[2],new=b[2],shiftMm=round((b[3]-a[3])*1000,4))
    assert [len(g)for g in groups.values()]==[192,240,54,186,8]
    return dict(legs=len(visits),ticks=steps,contacts=0,reachedWithinMm=round(error*1000,4),
                passes=len(runs),closeTicks=len(walks),clearanceMm=round(min(walks),4),
                shots=432,hits=192,blocked=240,nearestEdgeMm=round(min(margins),4),
                unmarked=54,gapBySide=gaps,surfaces=changed),groups


def check_masks(part,groups,builds):
    before,after=(gold.load_pass(stage,part)for stage in STAGES)
    for stage,run in zip(STAGES,(before,after)):
        builds[stage][part]=digest(run)
        assert run['revision']==builds[stage]['revision']
    for key in ('floors','poses','chrome'):
        assert before[key]==after[key]
    assert before['masks'].keys()==after['masks'].keys()==prior.tw.MODES.keys()
    counts={}
    for mode,rows in after['masks'].items():
        old=before['masks'][mode]
        assert rows.keys()==old.keys() and len(rows)==832
        sets=dict(groups)
        for time in ('current','shown'):
            sets[time]=[k for k in rows if k.startswith('pass/') and k.endswith('/'+time)]
            assert len(sets[time])==200
        sets['all']=list(rows)
        counts[mode]=data={}
        for name,keys in sets.items():
            result=data[name]=summary(rows,old,keys)
            assert not result['hidden']
            if name in ('current','shown','clear','gap'):
                assert result['visible']==len(keys)
            assert result['changedFootprints']==result['changedPixelCounts']==0
            changes=[rows[k]['onBody']-old[k]['onBody'] for k in keys]
            result['changedContrastCounts']=sum(bool(d)for d in changes)
            result['contrastBounds']=[min(changes),max(changes)]
            assert min(changes)>=-12 and max(changes)<=12
    return dict(chrome=after['chrome'],poses=after['poses'],floors=after['floors'],controls=counts)


def verify(write=False):
    gold.OUT=OUT
    before,after=(read(OUT/f'{stage}.json.gz')for stage in STAGES)
    initial=before['room']
    witness=after['room']
    updated=dict(initial,server=witness['server'],mapRevision=witness['mapRevision'])
    assert digest(updated)==witness['full']
    assert initial['mapRevision']=='86bce7095986917f07350119e5d0c6940033587aef854d7adf7f0691094f8c41'
    assert updated['mapRevision']=='3591fa4f0d3a752bfaf37699f84a279cef9e23f19839c22aa416512d51cebc5a'
    movement=gold.movement(initial,updated)
    a,b=before['art'],after['art']
    assert b['source']=='7391ada9941e45bbfd4825ca68f49d65a442313e64287f3b66bf365f3f91fbf5'
    visits,groups=confirm(initial,a,b)
    assert visits['gapBySide']==dict(south=18,north=18,west=6,east=12)
    assert visits['surfaces']=={f'patch/0/{who}/SS':dict(old='flIron',new='apNight',shiftMm=-3.25)for who in ('c1','a2')}
    builds={}
    for stage,room,art in zip(STAGES,(initial,updated),(a,b)):
        builds[stage]=dict(server=room['server'],revision=room['mapRevision'],native=digest(room),
                           aperture=art['source'],mesh=art['mesh'],points=art['points'],faces=art['faces'],
                           sceneTriangles=art['count'],art=digest(art))
    masks={part:check_masks(part,groups,builds)for part in PARTS}
    for name in ('chrome','poses','floors'):
        assert masks['equipped'][name]==masks['bare'][name]
    coverage={}
    readings=[row for values in masks.values() for row in values['controls'].values()]
    for name in (*groups,'current','shown','all'):
        coverage[name]=group={key:sum(row[name][key]for row in readings)for key in
            ('samples','visible','beforeVisible','changedFootprints','changedReadings','colourOnly','changedContrastCounts')}
        group['minimum']=min(row[name]['minimum']for row in readings)
        group['contrastBounds']=[min(row[name]['contrastBounds'][0] for row in readings),
                                 max(row[name]['contrastBounds'][1] for row in readings)]
    assert coverage['all']['samples']==6656 and coverage['all']['visible']==5992
    report=dict(builds=builds,visits=visits,movement=movement,coverage=coverage,masks=masks)
    dest=OUT/'comparison.json'
    if write:
        dest.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    else:
        assert prior.load(dest)==report
    print('Verified 432 occupied shots, 48 bot legs, 628 close steps, 21,687 route positions and 6,656 paired masks.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'compare','verify'))
    parser.add_argument('--publication',type=Path)
    parser.add_argument('--url')
    args=parser.parse_args()
    if args.action in STAGES:
        folder,port=('stitchrail-live',5081) if args.action=='before' else ('crestmail-live',7266)
        pub=(args.publication or WORK.parent/folder).resolve()
        native(args.action,pub)
        geometry(args.action,pub)
        paths(args.action,pub)
        for part in PARTS:
            capture(args.action,args.url or f'http://127.0.0.1:{port}',part)
    else:
        if args.action=='compare':
            pack()
        verify(args.action=='compare')
