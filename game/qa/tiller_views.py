"""Tiller. Fixed Spindle Quay views and paired C5 movement photographs."""
import argparse
import base64
from hashlib import sha256
import io
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from caprail_views import ROOT, ENGINES, WORLD, VERIFY, OPEN, LOAD, DRAW, STAGES, GAIT, player, save, measure
from drydock_rain import SCRIPT, EAST, WINDOW, people_in_front
from fanlight_edges import probe_path, SAMPLE
from lampline_check import query
from sailframe_views import views
from bluewire_lamp import distinct, SOFTWARE, store, read, encode


OUT=ROOT/'tiller/views'
WORK=Path('.local-check/tiller-views')
SOURCE=Path('.local-check/tiller-final')
STATIONS={
    'bridge':(14.,3.2,17.),
    'threshold':(17.56,3.2,17.),
    'kitchen':(20.3,3.2,16.89),
    'aisle':(21.6,3.2,16.16),
    'turn':(21.57,3.2,14.94),
    'base':(23.1,3.2,14.99),
    'stairs':(23.1,4.425,16.8125),
    'top':(23.1,5.65,18.9),
    'finish':(20.,5.65,18.9)
}
LINES=('bridge threshold','bridge kitchen','threshold kitchen','threshold aisle',
       'kitchen turn','aisle turn','turn base','base stairs','stairs top','top finish')
FRAME_SIZE=(640,360)


def digest(obj):
    return sha256(encode(obj)).hexdigest()


def targets():
    result={}
    for line in LINES:
        c,a=line.split()
        cyan,amber=STATIONS[c],STATIONS[a]
        angle=math.atan2(amber[0]-cyan[0],amber[2]-cyan[2])
        for reverse in (False,True):
            for stance in ('SS','SC','CS','CC'):
                first=player('c1',(*cyan,angle),stance[int(reverse)]=='C')
                last=player('a1',(*amber,angle+math.pi),stance[1-int(reverse)]=='C')
                observer,rival=(last,first) if reverse else (first,last)
                result[f"{c}-{a}-{observer['id']}-{stance}"]=query(observer,rival,0)
    return result


def sector_views():
    cases=list(views().values())
    cases.extend(p for p in people_in_front() if p['key'].startswith('kitchen/'))
    for label,pos in STATIONS.items():
        for i in range(8):
            cam=player('c1',(*pos,math.pi*i/4))
            cases.append(dict(key=f'{label}/{i}',camera=cam,timeMs=16618,reduced=False,
                              door=WINDOW if pos[1]+1.33>=5.65 else EAST))
    return cases


def boot(browser,url):
    page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    rev=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
    page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
    assert page.evaluate("view.scene.atmosphere.weather")=='rain'
    return page,rev


def setup(page,engine):
    page.evaluate("()=>{view.software=null;view.movement.reset()}")
    page.evaluate(probe_path().read_text('utf-8-sig'),dict(width=640,height=360,smooth=False))
    page.evaluate("s=>{window.readBody=(0,eval)(s)}",SAMPLE)
    if engine=='canvas':
        page.evaluate("s=>{view.depot=null;window.readBody=(0,eval)(s)}",SOFTWARE)


def verify_feet(page,points):
    checks=page.evaluate(VERIFY.replace('Math.abs(x-b.x)','b.h>y&&Math.abs(x-b.x)'),points)
    assert all(checks),[p for p,ok in zip(points,checks) if not ok]


def controls(stage,url):
    folder=OUT/stage
    folder.mkdir(parents=True,exist_ok=True)
    probes=targets()
    sectors=sector_views()
    result=dict(targets=digest(probes),sectors=digest(sectors),engines={})
    examples={'bridge/2':'approach','kitchen/6':'threshold','kitchen/c1/0':'indoors','amber':'outdoors'}
    script=SCRIPT.read_text('utf8').replace('records.push(row);',"""
        if(actor){row.actor.mask=await digest(actor);row.background=await digest(base);}
        if(w===800&&q.saveImage)row.image=canvas.toDataURL().split(',')[1];
        records.push(row);""")
    samples=[dict(q,saveImage=q['key'] in examples) for q in sectors]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for engine in ENGINES:
            page,rev=boot(browser,url)
            if 'mapRevision' in result:
                assert rev==result['mapRevision']
            result.update(chrome=browser.version,mapRevision=rev)
            verify_feet(page,[[q['camera'][k] for k in ('x','y','z')] for q in sectors])
            doc=result['engines'][engine]=dict(weather={})
            # The same camera and instant with and without airborne rain.
            for w,h in ((360,204),(800,450)):
                rows=page.evaluate(script,dict(width=w,height=h,software=engine=='canvas',batch=samples))
                for row in rows:
                    if 'image' not in row:
                        continue
                    path=OUT/'controls'/f"{engine}-{examples[row['key']]}.webp"
                    frame=Image.open(io.BytesIO(base64.b64decode(row.pop('image')))).convert('RGBA')
                    assert sha256(frame.tobytes()).hexdigest()==row['wet']
                    if stage=='before':
                        path.parent.mkdir(parents=True,exist_ok=True)
                        frame.save(path,lossless=True,method=1)
                    assert Image.open(path).convert('RGBA').tobytes()==frame.tobytes()
                    row['file']=path.relative_to(OUT).as_posix()
                doc['weather'][str(w)]={r['key']:r for r in rows}
                print(engine,w,len(rows),'wet',sum(bool(r['rain']['pixels']) for r in rows),flush=True)
            setup(page,engine)
            doc['actors']=distinct(page,probes)
            print(engine,len(probes),'visible',sum(bool(r['body']) for r in doc['actors'].values()),flush=True)
            store(folder/'sectors.json.gz',result)
            page.close()


# Amber A1 observes the cyan player on the lower deck and landing.
# Each camera remains fixed in world space over a pair of frames.
CAMERAS={
    'bend':(19.03,3.2,17.53,21.66,14.79),
    'foot':(18.74,3.2,16.11,23.14,15.10),
    'landing':(19.91,5.65,19.04,22.8,18.9),
    'arrival':(23.28,5.65,19.03,20.35,18.82)
}
ANGLES=[('bend',417),('foot',427),('foot',428),('foot',429),('foot',431),('foot',433),('landing',450),('arrival',490)]


def poses(page,book):
    out=[]
    elapsed=0
    assert book['team']=='cyan' and book['slot']==4 and book['model']=='fitter'
    for i,f in enumerate(book['frames']):
        elapsed+=f['dt']
        assert f['ms']==f['elapsedMs']==elapsed and f['tick']==i
        bot=player('c5',[f[k] for k in ('x','y','z','yaw')],f['crouching'])
        bot.update(team=book['team'],grounded=f['grounded'],isMoving=f['isMoving'],
                   wallContactSequence=f['contacts'])
        out.append(dict(bot=bot,time=4500+elapsed))
    samples=page.evaluate(GAIT,out)
    return [dict(**row['bot'],**limbs) for row,limbs in zip(out,samples,strict=True)]


def camera(angle):
    x,y,z,u,v=CAMERAS[angle]
    return player('a1',(x,y,z,math.atan2(u-x,v-z)),True)


def tape(stage,offline=False):
    path=OUT.parent/'traces'/(stage+'.json.gz')
    scratch=SOURCE/(stage+'.json')
    return read(path) if offline or not scratch.is_file() else json.loads(scratch.read_bytes())


def capture(stage,url):
    folder=OUT/stage
    folder.mkdir(parents=True,exist_ok=True)
    book=tape(stage)
    result=dict(trace=digest(book),mapRevision=book['mapRevision'],server=book['server'],rows={})
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page,rev=boot(browser,url)
        assert rev==book['mapRevision']
        result['chrome']=browser.version
        allframes=poses(page,book)
        verify_feet(page,[[cam[k] for k in ('x','y','z')] for cam in map(camera,CAMERAS)])
        queries={}
        for n,(angle,tick) in enumerate(ANGLES,1):
            f=book['frames'][tick]
            cam=camera(angle)
            actor=allframes[tick]
            assert math.hypot(actor['x']-cam['x'],actor['z']-cam['z'])>.9
            q=dict(camera=cam,actors=[actor],target='c5',timeMs=4500+f['ms'],active=False)
            queries[str(n)]=q
            row=result['rows'][str(n)]=dict(camera=cam,tick=tick,ms=f['ms'],actor=actor)
            for engine in ENGINES:
                shot=page.evaluate(DRAW,dict(q=q,gpu=engine=='webgl'))
                rec=row[engine]=dict(pixels=shot['count'],strong=shot['strong'],
                                     boundsLTRB=shot['box'],background=shot['background'])
                save(folder,f'{engine}-{n}',shot['pixels'],rec)
        for engine in ENGINES:
            setup(page,engine)
            samples=distinct(page,queries)
            for n,mask in samples.items():
                result['rows'][n][engine]['mask']=mask
                print(engine,n,mask['body'],mask['onBody'],result['rows'][n][engine]['boundsLTRB'],flush=True)
        store(folder/'photographs.json.gz',result)
        page.close()

def approve_controls(before,after):
    assert before==after
    assert before['targets']==digest(targets()) and before['sectors']==digest(sector_views())
    summary={}
    hidden={'base-stairs-a1-CC','base-stairs-a1-SC','base-stairs-a1-SS','stairs-top-a1-SC'}
    for engine,d in before['engines'].items():
        actors=d['actors']
        assert actors.keys()==targets().keys() and len(actors)==80
        assert {k for k,r in actors.items() if not r['body']}==hidden
        assert all(bool(r['onBody'])==bool(r['body']) for r in actors.values())
        if engine=='webgl':
            assert all(not actors[k]['unobstructed'] for k in hidden)
        weather={}
        for w,rows in d['weather'].items():
            assert len(rows)==85
            sheltered=wet=drops=0
            for k,r in rows.items():
                if 'file' in r:
                    img=Image.open(OUT/r['file']).convert('RGBA')
                    assert img.size==(800,450) and sha256(img.tobytes()).hexdigest()==r['wet']
                if k.startswith('kitchen/') and 'actor' in r:
                    assert r['actor']['strong']>0 and r['rain']['overlap']==0
                if r['sheltered']:
                    sheltered+=1
                    assert r['rain']['through']==r['rain']['pixels']
                    drops+=r['rain']['pixels']
                    wet+=int(r['rain']['pixels']>0)
            assert sheltered==67 and wet==23
            weather[w]=dict(frames=len(rows),sheltered=sheltered,visibleOpening=wet,through=drops,
                            interiorLeak=0,indoorPeerOverlap=0)
        summary[engine]=dict(weather=weather,targets=len(actors),visible=len(actors)-len(hidden),
                             outsideViewport=sorted(hidden))
    return summary


def read_controls(stage):
    return read(OUT/stage/'sectors.json.gz')


def frame_data(stage,book):
    data=read(OUT/stage/'photographs.json.gz')
    assert data['trace']==digest(book) and data['server']==book['server']
    assert data['mapRevision']==book['mapRevision']
    expected=(3,100,36,100,5,43,2,56)
    assert book['intervals']==list(expected) and book['slot']==4 and book['team']=='cyan'
    elapsed=0
    for i,f in enumerate(book['frames']):
        assert f['tick']==i and f['dt']==expected[i%8]
        elapsed+=f['dt']
        assert f['ms']==f['elapsedMs']==elapsed and f['grounded'] and not f['contacts']
    assert elapsed==book['ms']
    for n,(angle,tick) in enumerate(ANGLES,1):
        frame=data['rows'][str(n)]
        assert frame['camera']==camera(angle) and frame['tick']==tick
        actor=frame['actor']
        f=book['frames'][tick]
        assert frame['ms']==f['ms'] and actor['id']=='c5' and actor['activeSlot']==19
        assert all(actor[k]==f[k] for k in ('x','y','z','yaw','grounded','crouching','isMoving','model'))
        for engine in ENGINES:
            rec=frame[engine]
            image=OUT/stage/f'{engine}-{n}.webp'
            assert sha256(image.read_bytes()).hexdigest()==rec['sha256']
            assert Image.open(image).size==FRAME_SIZE
            x,y,u,v=rec['boundsLTRB']
            assert 0<x<u<640 and 0<y<v<360
            assert rec['strong']>1000 and rec['mask']['body']>1000 and rec['mask']['onBody']>1000
    return data


def differences(one,two):
    a,b=(Image.open(path).convert('RGB') for path in (one,two))
    red,green,blue=ImageChops.difference(a,b).split()
    return measure(ImageChops.lighter(red,ImageChops.lighter(green,blue)))


def compare(offline):
    left,right=[tape(s,offline) for s in STAGES]
    a,b=[frame_data(s,t) for s,t in zip(STAGES,(left,right))]
    before,after=[read_controls(s) for s in STAGES]
    assert before['chrome']==a['chrome']==b['chrome']==after['chrome']
    assert before['mapRevision']==a['mapRevision']==b['mapRevision']==after['mapRevision']
    assert a['server']!=b['server'] and left['plan']==right['plan']
    assert left['frames'][:428]==right['frames'][:428] and left['frames'][428]!=right['frames'][428]
    assert left['ms']==21289 and right['ms']==21184
    approved=approve_controls(before,after)
    frames={engine:[] for engine in ENGINES}
    changes={}
    for n,(angle,tick) in enumerate(ANGLES,1):
        prior,current=[s['rows'][str(n)] for s in (a,b)]
        assert prior['ms']==current['ms'] and prior['camera']==current['camera']
        changes[n]={}
        for engine in ENGINES:
            assert prior[engine]['background']==current[engine]['background']
            row=dict(n=n,ms=prior['ms'],tick=tick,angle=angle)
            for stage,record,book in zip(STAGES,(prior,current),(left,right)):
                f=book['frames'][tick]
                r=record[engine]['mask']
                row[stage]=dict(path=f'views/{stage}/{engine}-{n}.webp',body=r['body'],onBody=r['onBody'],
                                **{k:f[k] for k in ('tick','x','y','z','yaw','speed','cursor')})
            frames[engine].append(row)
            diff=differences(*(OUT/s/f'{engine}-{n}.webp' for s in STAGES))
            assert bool(diff['pixels'])==(tick>=428),(engine,tick,diff)
            changes[n][engine]=diff
        print(n,tick,prior['ms'],[r['strong'] for r in changes[n].values()])
    js=b'window.tillerViews='+encode(frames)+b';\n'
    report=dict(mapRevision=a['mapRevision'],chrome=a['chrome'],size=FRAME_SIZE,
                approvals=dict(controls=approved,equalBackgrounds=16,matchedTimes=8,firstDifference=428),
                editions={s:dict(server=record['server'],trace=record['trace'],ms=book['ms'])
                          for s,record,book in zip(STAGES,(a,b),(left,right))},
                frames=frames,differences=changes,jsSha256=sha256(js).hexdigest())
    if offline:
        assert json.loads(encode(report))==json.loads((OUT/'comparison.json').read_bytes())
        assert js==(OUT/'frames.js').read_bytes()
    else:
        (OUT/'frames.js').write_bytes(js)
        (OUT/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Approved 340 rain pairs, 160 fixed masks, 16 movement pairs')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('stage',choices=['before','after','compare','verify'])
    cli.add_argument('--url')
    cli.add_argument('--only',choices=['controls','photos'])
    args=cli.parse_args()
    if args.stage in STAGES:
        url=args.url or 'http://127.0.0.1:'+('5081' if args.stage=='before' else '7240')
        if args.only!='photos':
            controls(args.stage,url)
        if args.only!='controls':
            capture(args.stage,url)
    else:
        compare(args.stage=='verify')
