"""Private Cerulean Lift band trials, with unchanged room and playback data."""
import argparse
import gzip
import json
from pathlib import Path
from urllib.request import urlopen
from hashlib import sha256

from playwright.sync_api import sync_playwright
from fanlight_edges import (BASE, MODES, MODES_ORDER, ROOT, WIDE, WICK, SOFTWARE,
                            openpage, prepare, distinct, probe_path, aim_result)

OUT = ROOT/'gillmark/lamp'
SOURCE = '/assets/worlds/lisbon/fanlight.js'
SOUTH = (6.55, 1.979, -20.31, .408, .008, .006)
NORTH = (6.55, 2.006, -19.89, .408, .008, .006)
VARIANTS = {'current':[], 'south':[SOUTH], 'north':[NORTH], 'pair':[SOUTH,NORTH]}


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def save(name, data):
    OUT.mkdir(parents=True,exist_ok=True)
    raw=json.dumps(data,separators=(',',':'),sort_keys=True).encode()
    (OUT/(name+'.json.gz')).write_bytes(gzip.compress(raw,mtime=0))


def patch(url, name):
    source=urlopen(url+SOURCE).read().decode()
    assert source.count('return frame;')==1
    if name=='current':
        return source
    calls=''.join('box(frame,blue,'+','.join(map(str,b))+');\n  ' for b in VARIANTS[name])
    return source.replace('return frame;',calls+'return frame;')


def open_test(browser,url,name):
    context=browser.new_context()
    code=patch(url,name)
    if name!='current':
        context.route('**/fanlight.js*',lambda r:r.fulfill(body=code,content_type='text/javascript'))
    page,focus,revision,faces,inputs,labels=openpage(context,url)
    assert faces==280+len(VARIANTS[name])*6, faces
    return page,focus,dict(revision=revision,faces=faces,source=sha256(code.encode()).hexdigest()),inputs,labels


def focus_runs(url):
    baseline=read(ROOT/'fanlight/edges/masks.json.gz')
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        all_rows={}
        for name in VARIANTS:
            p,cases,stamp,inputs,_=open_test(browser,url,name)
            keys=[f'c8A-a6B/{s}/aim/20Hz/{t}' for s in ('c8','a6') for t in (29,30,31,32,33,34)]
            poses={**cases,**{k:inputs[k] for k in keys}}
            rows=all_rows[name]={'stamp':stamp}
            for mode in (*MODES_ORDER,'canvas'):
                prepare(p,mode if mode!='canvas' else '800-off')
                if mode=='canvas':
                    p.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",SOFTWARE)
                r=rows[mode]=distinct(p,poses)
                b=baseline[mode]['after']
                if name=='current':
                    assert b=={k:r[k] for k in cases},mode
                print(name,mode,'A3',r['c8A-a6B/c8/occupied/a3/28']['body'],
                      'masks changed',sum(r[k]['bodyHash']!=b[k]['bodyHash'] for k in b),
                      'lost',sum(bool(b[k]['body']) and not r[k]['body'] for k in b),flush=True)
            p.context.close()
            save('focus',all_rows)



def segment(p, q, box):
    lo,hi=0.,1.
    for x,y,c,d in zip(p,q,box,box[3:]):
        if x==y:
            if abs(x-c)>d*.5:
                return None
        else:
            a,b=(c-d*.5-x)/(y-x),(c+d*.5-x)/(y-x)
            lo,hi=max(lo,min(a,b)),min(hi,max(a,b))
            if lo>hi:
                return None
    return [x+lo*(y-x) for x,y in zip(p,q)]


def geometry():
    native=read(WICK/'native/after-cerulean-tracks.json.gz')
    contacts=json.loads((WICK/'native/after-cerulean-openings.json').read_bytes())['contacts']
    paths={a['name']:[(x,y+1.21,z) for t,x,y,z,*_ in a['samples']] for a in native['paths']}
    old=read(ROOT/'fanlight/routes/after-lines.json.gz')
    footprint={(name,t):[u,v,shaft,frame] for name,t,u,v,shaft,frame in old['contacts78']}
    crossing=clear=total=0
    trial={name:[] for name in VARIANTS if name!='current'}
    for c in contacts:
        a='c'+str(c['cyan'])+'-'+c['cyanMark']
        b='a'+str(c['amber'])+'-'+c['amberMark']
        tag='C'+str(c['cyan'])+'/A'+str(c['amber'])+' '+c['cyanMark']+c['amberMark']
        line=lambda name,i:paths[name][min(i,len(paths[name])-1)]
        for i in range(c['throughTick']+1):
            p,q=line(a,i),line(b,i)
            total+=1
            free=any(lo<=i<=hi for lo,hi in c['cyanToAmber'])
            clear+=free
            inside=segment(p,q,(6.55,1.98,-20.1,.44,3.96,.44))
            if not inside:
                assert (tag,i) not in footprint
                continue
            crossing+=1
            u,v,shaft,frame=footprint[tag,i]
            assert max(abs(x-y) for x,y in zip(inside,u))<1e-6 and not free
            for name,rows in trial.items():
                hit=[xyz for shape in VARIANTS[name] if (xyz:=segment(p,q,shape))]
                if hit:
                    rows.append([tag,i,not (shaft or frame),hit])
    assert (total,clear,crossing)==(118043,94668,2376)
    print('total, clear, crossings',total,clear,crossing)
    for name,rows in trial.items():
        print(name,len(rows),sum(r[2] for r in rows),[r[1] for r in rows if r[0]=='C8/A6 AB'])
    save('crossings',dict(total=total,clear=clear,crossing=crossing,trial=trial))


def broad(url,name):
    regression=read(WICK/'motion/pairs.json.gz')
    updates=read(ROOT/'fanlight/edges/wide-changes.json.gz')
    data={}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p,_,stamp,inputs,labels=open_test(browser,url,name)
        for mode in ('360-off','360-on','800-off'):
            w,h,s=MODES[mode]
            p.set_viewport_size({'width':w,'height':h})
            source=probe_path().read_text('utf-8-sig').replace('let control=clearCache.get(cacheKey);',
                'let control={box:q.box};').replace('window.stepPhoto=q=>','window.readBody='+WIDE+';window.stepPhoto=q=>')
            p.evaluate(source,dict(width=w,height=h,smooth=s))
            old=regression[mode]
            assert labels=={k:r['label'] for k,r in old.items()}
            samples={k:{**q,'box':old[k]['before']['box']} for k,q in inputs.items()}
            rows=distinct(p,samples)
            prior={k:updates[mode].get(k,r['before']) for k,r in old.items()}
            diff={k:v for k,v in rows.items() if v['bodyHash']!=prior[k]['bodyHash']}
            assert name!='current' or not diff
            detail={}
            for group in ('all','confirmed','equipment'):
                def include(k):
                    if group=='confirmed':
                        return aim_result(k,labels[k])
                    return group=='all' or labels[k]['site'] in ('brake','aid-chest')
                keys=[k for k in rows if include(k)]
                changes=[(k,prior[k]['body'],rows[k]['body']) for k in keys]
                detail[group]=dict(total=len(keys),changed=sum(k in diff for k in keys),
                    visible=sum(b>0 for _,a,b in changes),fewer=sum(a>b for _,a,b in changes),
                    lost=sum(a>0==b for _,a,b in changes),
                    worst=min((round(b/a,5),k,a,b) for k,a,b in changes if a))
            data[mode]=dict(detail=detail,diff=diff,stamp=stamp)
            print(name,mode,detail['all'],detail['confirmed'],flush=True)
            save('broad-'+name,data)



def photos(url):
    import base64,io
    from PIL import Image,ImageChops
    from fanlight_views import WORLD, OPEN, LOAD, DRAW, SHAPES, pictures
    shots={k:v for k,v in pictures().items() if k in ('northbound','signal','fan')}
    shots['half-lit']=dict(shots['signal'],wick=dict(stage='spark',elapsed=675,still=False))
    reference={}
    report={'poses':shots,'frames':{}}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for name in ('current','south'):
            p=browser.new_page(viewport=dict(width=960,height=540))
            if name!='current':
                text=patch(url,name)
                p.route('**/fanlight.js*',lambda r:r.fulfill(body=text,content_type='text/javascript'))
            p.goto(url+'/health')
            p.evaluate(OPEN)
            rev=p.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline').replace(
                '640px;height:360px','960px;height:540px'),WORLD)
            shapes=p.evaluate(SHAPES)
            frame=shapes['found'].pop('fanlight-frame')
            report[name]={'revision':rev,'frame':frame,'faces':shapes['faces'],'bounds':shapes['bounds']}
            if name=='current':
                retained=shapes['found']
            else:
                assert shapes['found']==retained and shapes['bounds']==report['current']['bounds']
            for mode in ('webgl','canvas'):
                for key,pose in shots.items():
                    raw=p.evaluate(DRAW,dict(p=pose,mode=mode))
                    im=Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB')
                    tag=f'{mode}-{key}'
                    item=report['frames'].setdefault(tag,{})
                    item[name]=sha256(im.tobytes()).hexdigest()
                    if name=='current':
                        reference[tag]=im
                    else:
                        delta=ImageChops.difference(reference[tag],im)
                        item.update(box=delta.getbbox(),pixels=sum(rgb!=(0,0,0) for rgb in (delta.get_flattened_data() if hasattr(delta,"get_flattened_data") else delta.getdata())))
                        print(tag,item['pixels'],item['box'],flush=True)
                        if key in ('signal','half-lit','fan'):
                            assert item['pixels']==0
                    if key=='northbound' or (key=='signal' and name=='south'):
                        im.save(OUT/f'{tag}-{name}.webp',lossless=True,method=1)
            p.close()
    for mode in ('webgl','canvas'):
        assert report['frames'][mode+'-signal']['south']!=report['frames'][mode+'-half-lit']['south']
    save('views',report)


def cost(url):
    from fanlight_cost import OPEN,LOAD,VANTAGES,TIME,paired
    pose=VANTAGES['northbound']
    load=LOAD.replace('view.art.skyline','view.art?.skyline').replace('640px;height:360px','800px;height:450px')
    blocks=[]
    with sync_playwright() as pw:
        for reverse in (0,1):
            with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                pages={}
                for side in (reverse,1-reverse):
                    pg=pages[side]=browser.new_page()
                    if side:
                        script=patch(url,'south')
                        pg.route('**/fanlight.js*',lambda r:r.fulfill(body=script,content_type='text/javascript'))
                    pg.goto(url+'/health')
                    pg.evaluate(OPEN)
                    revision=pg.evaluate(load,'lisbon')
                    assert pg.evaluate('view.scene.meshes.find(m=>m.id==="fanlight-frame").faces.length')==280+side*6
                for tier in (1,.5,0):
                    for zoom in (1,2):
                        args=dict(pose=pose,zoom=zoom,tier=tier,swing=False)
                        for pg in pages.values():
                            pg.evaluate(TIME,dict(args,first=-4,count=4))
                        for i in range(6):
                            start=(i+zoom+reverse)%2
                            row=dict(lead=start,tier=tier,zoom=zoom,loadedFirst=reverse,first=i*6)
                            for side in (start,1-start):
                                row[('before','after')[side]]=pages[side].evaluate(TIME,dict(args,first=i*6,count=6))
                            blocks.append(row)
                engine=browser.version
                print('load order',reverse,paired(blocks[-36:]),flush=True)
    assert len(blocks)==72
    stats=paired(blocks)
    print(stats)
    save('times',dict(mapRevision=revision,chrome=engine,size=[800,450],pose=pose,summary=stats,blocks=blocks,
         order=[paired(blocks[:36]),paired(blocks[36:])]))


def pulses():
    """Repeat Fanlight's finite distance to each actual recipient, including bystanders."""
    import math
    ledgers=json.loads((WICK/'native/after-cerulean-contact.json').read_bytes())
    misses=intercepts=intended=0
    cases={}
    for trial in ledgers['assignments']:
        for row in trial['samples']:
            for who,peer in [('cyan','amber'),('amber','cyan')]:
                src,target=row[who],row[peer]
                angle=row[who+'To'+peer.capitalize()]['aimYaw']
                dx,dz=math.sin(angle),math.cos(angle)
                p=(src['x'],src['torsoY'],src['z'])
                for rm in [row['duel'],row['occupied'],*row['omittedSeats'].values()]:
                    seat=rm[who+'Recipient']
                    if seat is None:
                        misses+=1
                        continue
                    shifted=seat!=target['id']
                    actor=rm['otherRecipientPoses'][seat] if shifted else target
                    x,z=actor['x']-src['x'],actor['z']-src['z']
                    centre=dx*x+dz*z
                    entry=centre-math.sqrt(.45**2-(dz*x-dx*z)**2)
                    contact=next(t for t in row[who+'AimBodies'] if t['body']==seat)
                    assert contact['reachableEnemy'] and abs(entry-contact['entryM'])<1e-7
                    q=(p[0]+entry*dx,p[1]+(actor['torsoY']-p[1])*entry/centre,p[2]+entry*dz)
                    assert segment(p,q,SOUTH) is None and segment(p,q,NORTH) is None
                    if shifted:
                        intercepts+=1
                    else:
                        intended+=1
            if trial['pair']=='c8-a6' and row['tick'] in (28,29,30,31,32,33,34,35,36,37,38,39):
                t=row['tick']
                seats=[row['occupied']['cyanRecipient'],row['omittedSeats']['a3']['cyanRecipient']]
                assert cases.setdefault(t,seats)==seats
    assert (misses,intended,intercepts)==(4352,3344,112)
    return dict(misses=misses,intended=intended,intercepts=intercepts,blockedByBand=0,occupiedAndWithoutA3=cases)


def summary():
    stats={'pulses':pulses(),'boxes':VARIANTS,'contacts':{},'focus':{},'wide':{}}
    checks=read(OUT/'crossings.json.gz')
    for name,rows in checks['trial'].items():
        new=[(tag,tick) for tag,tick,added,_ in rows if added]
        assert all(('C8/A6 '+mark,tick) in new for tick in (30,31,33) for mark in ('AB','BA'))
        stats['contacts'][name]={'crossings':len(rows),'new':len(new),'remaining':1338-len(new)}
    assert stats['contacts']['south']['new']==stats['contacts']['pair']['new']==8
    focus=read(OUT/'focus.json.gz')
    south=read(OUT/'broad-south.json.gz')
    baseline=read(OUT/'broad-current.json.gz')
    for mode in MODES_ORDER:
        control=baseline[mode]
        assert not control['diff'] and len(control['detail'])==3
        measurement=south[mode]
        assert not measurement['detail']['all']['lost'] and not measurement['detail']['equipment']['changed']
        assert measurement['stamp']==focus['south']['stamp']
        assert control['stamp']==focus['current']['stamp']
        stats['wide'][mode]=measurement['detail']
    views=read(OUT/'views.json.gz')
    for name,data in focus.items():
        assert data['stamp']['revision']==views['current']['revision']==views['south']['revision']
        trial=stats['focus'][name]={}
        for mode in (*MODES_ORDER,'canvas'):
            a=focus['current'][mode]
            b=data[mode]
            assert a.keys()==b.keys() and len(b)==132
            token='c8A-a6B/c8/occupied/a3/28'
            assert all((not prev['body'] or b[key]['body']) and
                       (not prev['onBody'] or b[key]['onBody']) for key,prev in a.items())
            if name=='south':
                assert b[token]['bodyHash']==a[token]['bodyHash']
            trial[mode]=dict(a3=b[token]['body'],sameA3=b[token]['bodyHash']==a[token]['bodyHash'],
                total=len(b),changed=sum(b[k]['bodyHash']!=r['bodyHash'] for k,r in a.items()),
                historic=sum(b[k]['bodyHash']!=r['bodyHash'] for k,r in a.items() if int(k.split('/')[-1]) in (28,36,37,38,39)),
                fewer=sum(b[k]['body']<r['body'] for k,r in a.items()),
                t30_31_33=[b['c8A-a6B/c8/aim/20Hz/'+str(t)]['body'] for t in (30,31,33)])
    print(stats['contacts'],stats['pulses'],stats['focus']['south'])
    if (OUT/'times.json.gz').exists():
        timing=read(OUT/'times.json.gz')
        assert views['south']['revision']==timing['mapRevision']
        stats['timings']=timing['summary']
    (OUT/'comparison.json').write_bytes((json.dumps(stats,indent=2)+'\n').encode())


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('job',choices=['focus','geometry','photos','cost','summary',*VARIANTS])
    a.add_argument('--url',default=BASE)
    args=a.parse_args()
    if args.job=='focus':
        focus_runs(args.url)

    if args.job=='geometry':
        geometry()

    if args.job in VARIANTS:
        broad(args.url,args.job)

    if args.job=='photos':
        photos(args.url)
    if args.job=='cost':
        cost(args.url)

    if args.job=='summary':
        summary()
