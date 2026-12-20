"""Glasswing. Compare both sides of the clinic lamp in motion."""
import argparse
import base64
from hashlib import sha256
import io
import json
from math import atan2
from pathlib import Path
from urllib.request import urlopen

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

import filigree_lamp as f
from filigree_lamp import read, store, encode, delta, distinct, actor, query, GAIT


OUT=f.ROOT/'glasswing/lamp'
SCRATCH=Path('.local-check/glasswing-lamp')
RANGES={'c7-a2':range(123,133),'c6-a1':range(327,352)}
STILLS={'c7-a2':(125,126,129,130),'c6-a1':(329,334,338,340,349)}
STAGES=('before','after')
PASSES=('equipped','unarmed')
MODES=f.MODES_ALL


def pose_set(page,controls):
    tracks=f.tracks()
    bank=f.load(f.WICK/'native/after-cerulean-contact.json')['rosterAtSpawn']
    poses={}
    for names,ticks in RANGES.items():
        ids=names.split('-')
        for marks in ('AB','BA'):
            people={}
            for who,mark in zip(ids,marks):
                bot=actor(bank[who])
                samples=[dict(tick=s[0],actor=dict(bot,x=s[1],y=s[2],z=s[3],yaw=s[19],
                              isMoving=s[6]>.01,grounded=s[9],torsoY=s[2]+1.21))
                         for s in tracks[who+'-'+mark][:ticks.stop]]
                assert len(samples)==ticks.stop
                people[who]=([r['actor'] for r in samples],page.evaluate(GAIT,samples))
            for eye,target in (ids,ids[::-1]):
                for tick in ticks:
                    cam=people[eye][0][tick]
                    body,gait=(seq[tick] for seq in people[target])
                    yaw=atan2(body['x']-cam['x'],body['z']-cam['z'])
                    for kind,rival in [('20Hz',gait),('native',{**gait,**body})]:
                        poses[f'glass/{marks}/{eye}/{target}/{kind}/{tick}']=query(dict(cam,yaw=yaw),rival,tick)
    assert len(poses)==280
    if controls:
        posts=f.upright(page)
        for key,value in posts.items():
            if '/c7/a2/' in key or '/a2/c7/' in key:
                assert poses[key.replace('post/','glass/')]==value
        poses.update({k:q for k,q in f.neighbours(page).items() if k.startswith('hit/')})
        poses.update({k:q for k,q in f.tests(page,False).items() if k.startswith('open/')})
        assert len(poses)==280+304+144
    return poses


def arm(browser,origin,body_only,override=None):
    page=browser.new_page()
    if body_only:
        page.route('**/loadout-model.js*',lambda route:f.hook(route,'body'))
    if override is not None:
        page.route('**/fanlight.js*',lambda route:route.fulfill(content_type='text/javascript',body=override))
    page.goto(origin.rstrip('/')+'/health')
    revision=page.evaluate(f.OPEN.replace('gyumri',f.WORLD))
    frame=page.evaluate("view.scene.meshes.find(m=>m.id==='fanlight-frame')")
    return page,revision,frame


def measure(stage,url,out,override=None,pilot=False):
    out.mkdir(parents=True,exist_ok=True)
    raw=override if override is not None else urlopen(url.rstrip('/')+f.SOURCE).read()
    record=dict(source=sha256(raw).hexdigest())
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        record['chrome']=browser.version
        for branch in PASSES:
            page,rev,frame=arm(browser,url,branch=='unarmed',override)
            if branch=='equipped':
                poses=pose_set(page,True)
                record.update(revision=rev,frame=frame,poses=sha256(encode(poses)).hexdigest())
                print(stage,rev[:12],len(frame['faces']),len(poses),'poses',flush=True)
            else:
                assert rev==record['revision'] and frame==record['frame']
            results=record[branch]={}
            for mode in (('360-off','canvas') if pilot else MODES):
                f.prepare(page,mode if mode!='canvas' else '800-off')
                if mode=='canvas':
                    page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",f.SOFTWARE)
                rows=results[mode]=distinct(page,poses)
                store(out/(stage+'.json.gz'),record)
                print(stage,branch,mode,len(rows),'hidden',sum(not r['body'] for r in rows.values()),flush=True)
            page.close()


def signal(stage,url):
    from bluewire_views import pictures, capture
    lamp=pictures()['signal']
    poses={f'signal{tick}':dict(lamp,wick=dict(stage='spark',elapsed=tick,still=tick==4000))
           for tick in (0,175,350,525,675,875,1050,1250,1500,2000,4000)}
    dest=SCRATCH/stage
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        data,mesh=capture(browser,url,dest,poses)
        data.update(poses=poses,chrome=browser.version,meshes=mesh['found'])
    for mode in ('webgl','canvas'):
        assert len({data['files'][name+'-'+mode+'.webp'] for name in poses})>=2
    store(OUT/(stage+'-signal.json.gz'),data)
    print('signal',stage,len(data['files']),'frames',flush=True)


SIZES={'webgl':(800,450),'canvas':(640,360)}
DRAW="""({q,engine,w,h})=>{
    view.canvas.style.cssText='display:block;width:'+w+'px;height:'+h+'px';
    view.smoothSmallScreens=false;
    view.environmentDetail=1;
    const gpu=view.depot,sw=engine==='canvas';
    const render=actors=>{
        view.movement.reset();gpu.lastView=null;gpu.stillReady=false;
        view.render(q.camera,actors,q.camera.yaw,q.timeMs,false);
        if(view.canvas.width!==w||view.canvas.height!==h||gpu.gl.getError()||!!view.software!==sw)
            throw Error('Unexpected resolution or renderer');
        return view.canvas.toDataURL().split(',')[1];
    };
    try {
        if(sw)view.depot=null;
        render([]);
        return [render([]),render(q.actors)];
    }finally{view.depot=gpu}
}"""


def photo_cases():
    for pair,ticks in STILLS.items():
        ids=pair.split('-')
        for tick in ticks:
            for observer,target in (ids,ids[::-1]):
                key=f'glass/AB/{observer}/{target}/native/{tick}'
                yield key,dict(pair=pair,tick=tick,observer=observer,target=target,
                               side='cyan' if observer.startswith('c') else 'amber')


def photographs(stage,url):
    from bluewire_views import LOAD,OPEN
    folder=OUT/stage
    folder.mkdir(exist_ok=True,parents=True)
    data=dict(engines={})
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),f.WORLD)
        questions=pose_set(page,False)
        data.update(chrome=browser.version,revision=revision)
        for engine,(width,height) in SIZES.items():
            records=data['engines'][engine]={}
            for key,fields in photo_cases():
                pose=questions[key]
                png=page.evaluate(DRAW,dict(q=pose,engine=engine,w=width,h=height))
                empty,image=(Image.open(io.BytesIO(base64.b64decode(p))).convert('RGB') for p in png)
                assert empty.size==image.size==(width,height)
                box=ImageChops.difference(empty,image).getbbox()
                assert box,(key,engine)
                x,y,u,v=box
                path=folder/f"{engine}-{fields['observer']}-{fields['target']}-{fields['tick']}.webp"
                earlier=OUT/'before'/path.name
                if stage=='after' and Image.open(earlier).convert('RGB').tobytes()==image.tobytes():
                    path=earlier
                else:
                    image.save(path,lossless=True,method=1)
                assert Image.open(path).convert('RGB').tobytes()==image.tobytes()
                records[key]=dict(path=path.relative_to(OUT.parent).as_posix(),box=[x,y,u-x,v-y],
                                  rgb=sha256(image.tobytes()).hexdigest(),sha256=sha256(path.read_bytes()).hexdigest(),
                                  background=sha256(empty.tobytes()).hexdigest(),pose=pose)
            print(stage,engine,len(records),'photographs',flush=True)
        page.close()
    store(OUT/(stage+'-photos.json.gz'),data)


PILOTS={
    'a':(14,None),
    'b':(14,'x+.150,1.504,z+.21,.014,.58,.006'),
    'c':(14,'x+.152,1.364,z+.21,.008,.3,.006'),
    'd':(14,'x+.150,1.504,z+.21,.01,.58,.006'),
    'e':(16,None),
    'f':(18,None)
}
REDUCED=('360-off','canvas')


def variant(raw,letter):
    width,back=PILOTS[letter]
    lines=[f'box(frame,blue,x+.163,1.891,z-.21,.{width:03},.168,.006);']
    if back:
        lines.append(f'box(frame,blue,{back});')
    assert raw.count(b'return frame;')==1
    return raw.replace(b'return frame;',('\n  '.join(lines+['return frame;'])).encode())


def pilot_capture(url):
    base=read(OUT/'before.json.gz')
    raw=urlopen(url.rstrip('/')+f.SOURCE).read()
    assert sha256(raw).hexdigest()==base['source']
    for letter in PILOTS:
        measure('pilot-'+letter,url,SCRATCH,variant(raw,letter),True)


def groups(old,new):
    assert old.keys()==new.keys() and len(old)==728
    result={}
    for group,prefixes in [('glass',('glass/',)),('c6',('glass/AB/c6/', 'glass/BA/c6/')),
                           ('a1',('glass/AB/a1/','glass/BA/a1/')),('success',('open/','hit/')),
                           ('open',('open/',)),('hit',('hit/',))]:
        left={k:v for k,v in old.items() if k.startswith(prefixes)}
        right={k:new[k] for k in left}
        values=delta(left,right)
        values.update(minimum=min((r['body'],k) for k,r in right.items()),
                      lostRGB=[k for k in left if left[k]['onBody'] and not right[k]['onBody']],
                      hidden=[k for k,r in right.items() if not r['body']])
        if group in ('open','hit','success'):
            assert values['visible']==len(left) and all(r['onBody'] for r in right.values())
        assert not values['disappeared'] and not values['lostRGB']
        result[group]=values
    result['t130']={k:[old[k]['body'],new[k]['body']] for k in old
                    if k.startswith('glass/AB/') and k.endswith('/130')}
    return result


def pack_trials(base):
    # Only changed readings need a second copy. Include the full digest of each replay.
    saved={}
    for letter in PILOTS:
        trial=read(SCRATCH/f'pilot-{letter}.json.gz')
        assert all(trial[k]==base[k] for k in ('poses','revision','chrome'))
        info=saved[letter]=dict(source=trial['source'],frame=trial['frame'],sha256=sha256(encode(trial)).hexdigest())
        for branch in PASSES:
            info[branch]={mode:{k:r for k,r in rows.items() if r!=base[branch][mode][k]}
                          for mode,rows in trial[branch].items()}
    store(OUT/'pilot-changes.json.gz',saved)


def pilots(base,final):
    data=read(OUT/'pilot-changes.json.gz')
    assert data.keys()==PILOTS.keys()
    report={}
    for letter,info in data.items():
        width,back=PILOTS[letter]
        trial={k:base[k] for k in ('poses','revision','chrome')}
        trial.update(source=info['source'],frame=info['frame'])
        assert len(info['frame']['faces'])==(316 if back else 310)
        row=report[letter]=dict(widthMm=width,north=back,sha256=info['sha256'],source=info['source'])
        for branch in PASSES:
            trial[branch],row[branch]={},{}
            for mode in REDUCED:
                old=base[branch][mode]
                readings=trial[branch][mode]={**old,**info[branch][mode]}
                row[branch][mode]=groups(old,readings)
                if letter=='e':
                    assert readings==final[branch][mode] and trial['frame']==final['frame']
        assert sha256(encode(trial)).hexdigest()==info['sha256']
    return report


def audit_room_photos(photos):
    # Compare the replay cameras to the current room harness, including
    # observer bearing. Native travel yaw belongs to the rival only.
    route=read(OUT.parent/'routes/glass.json.gz')
    lookup={(row['label'],row['tick']):row for row in route}
    for key,info in photo_cases():
        name=info['pair'].upper().replace('-','/')+' AB'
        ref=lookup[(name,info['tick'])]
        eye,peer=('cyan','amber') if info['side']=='cyan' else ('amber','cyan')
        q=photos['webgl'][key]['pose']
        assert q==photos['canvas'][key]['pose']
        assert q['target']==info['target'] and q['timeMs']==4500+1000*info['tick']/60
        for side,player in ((eye,q['camera']),(peer,q['actors'][0])):
            assert all(player[k]==ref[side][k] for k in ('x','y','z','id','isMoving','crouching','grounded',
                                                         'activeSlot','team','model','torsoY'))
        assert abs(q['camera']['yaw']-ref[eye+'To'+peer.title()]['aimYaw'])<1e-9
        assert q['actors'][0]['yaw']==ref[peer]['yaw']


def album(records):
    photos={s:read(OUT/(s+'-photos.json.gz')) for s in STAGES}
    audit_room_photos(photos['before']['engines'])
    frames={engine:[] for engine in SIZES}
    for engine,(width,height) in SIZES.items():
        mode='800-off' if engine=='webgl' else 'canvas'
        for key,info in photo_cases():
            row=dict(**info,width=width,height=height)
            pose=None
            for stage,samples in records.items():
                data=photos[stage]
                assert data['chrome']==samples['chrome'] and data['revision']==samples['revision']
                r=data['engines'][engine][key]
                assert pose is None or pose==r['pose']
                pose=r['pose']
                image=OUT.parent/r['path']
                assert sha256(image.read_bytes()).hexdigest()==r['sha256']
                pic=Image.open(image).convert('RGB')
                assert pic.size==(width,height) and sha256(pic.tobytes()).hexdigest()==r['rgb']
                x,y,w,h=r['box']
                assert 0<x<x+w<width and 0<y<y+h<height
                arm=samples['equipped'][mode][key]
                bare=samples['unarmed'][mode][key]
                row[stage]=dict(path=r['path'],box=r['box'],body=arm['body'],onBody=arm['onBody'],bare=bare['body'])
                assert arm['onBody']>0 and bare['onBody']>0
            frames[engine].append(row)
    return frames


def signals(records):
    snapshots={s:read(OUT/(s+'-signal.json.gz')) for s in STAGES}
    for s,row in snapshots.items():
        assert row['mapRevision']==records[s]['revision'] and row['chrome']==records[s]['chrome']
    first,last=snapshots.values()
    assert first['poses']==last['poses'] and first['files']==last['files'] and len(first['files'])==22
    a,b=first['meshes'],last['meshes']
    assert a.keys()==b.keys() and [key for key in a if a[key]!=b[key]]==['fanlight-frame']
    assert [x['fanlight-frame'][0] for x in (a,b)]==[592,604]
    return dict(frames=22,poses=11,otherMeshes=len(a)-1,unchanged=True)


def compare(offline):
    records={s:read(OUT/(s+'.json.gz')) for s in STAGES}
    a,b=records.values()
    prev=read(f.HERE/'after.json.gz')
    assert a['poses']==b['poses'] and a['chrome']==b['chrome'] and a['revision']!=b['revision']
    assert all(a[k]==prev[k] for k in ('frame','revision','source'))
    assert len(b['frame']['faces'])==310 and a['frame']['faces']==b['frame']['faces'][:304]
    assert a['frame']['vertices']==b['frame']['vertices'][:-8]
    report=dict(before=a['revision'],after=b['revision'],chrome=a['chrome'],signal=signals(records))
    for branch in PASSES:
        summary=report[branch]={}
        for mode in MODES:
            old,new=a[branch][mode],b[branch][mode]
            earlier=prev[mode] if branch=='equipped' else prev['unarmed'][mode]
            for key,mask in old.items():
                if not key.startswith('glass/'):
                    assert earlier[key]==mask
                if key.endswith('/126') and key.startswith('glass/'):
                    assert earlier[key.replace('glass/','post/')]==mask
            summary[mode]=groups(old,new)
            print(branch,mode,[(s,summary[mode][s]['fewer'],summary[mode][s]['worst'])
                               for s in ('glass','success')],flush=True)
    photos=album(records)
    js=b'window.glasswingLamp='+encode(photos)+b';\n'
    report.update(jsSha256=sha256(js).hexdigest(),frames=photos)
    if not offline:
        pack_trials(a)
    for name,value in [('pilots',pilots(a,b)),('comparison',report)]:
        path=OUT/(name+'.json')
        if offline:
            assert f.load(path)==json.loads(encode(value))
        else:
            path.write_bytes((json.dumps(value,indent=2,sort_keys=True)+'\n').encode())
    if offline:
        assert (OUT/'frames.js').read_bytes()==js
    else:
        (OUT/'frames.js').write_bytes(js)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=(*STAGES,'pilots','compare','verify'))
    parser.add_argument('--url')
    parser.add_argument('--only',choices=('photos','signal','masks'))
    args=parser.parse_args()
    if args.stage in ('compare','verify'):
        compare(args.stage=='verify')
        return
    url=args.url or 'http://127.0.0.1:'+('7245' if args.stage=='after' else '5081')
    if args.stage=='pilots':
        pilot_capture(url)
        return
    if args.only in (None,'photos'):
        photographs(args.stage,url)
    if args.only in (None,'signal'):
        signal(args.stage,url)
    if args.only in (None,'masks'):
        measure(args.stage,url,OUT)


if __name__=='__main__':
    main()
