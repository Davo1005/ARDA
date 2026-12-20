"""Starboard. Compare the market guard from both sides and follow the observer up the ramp."""
import argparse
import base64
from hashlib import sha256
import io
import json
import math
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from fanlight_edges import SAMPLE, probe_path
from sailcloth_sight import VERIFY
from tideguard_sight import (HERE as TIDE, SAIL, WORLD, SCREEN, MODES, FRAME, OPEN, SOFT,
                            RAILS, DOORS, stats, poses, cases, query, prepare,
                            distinct, load, read, store, encode, write)

HERE=TIDE.parent.parent/'starboard/sight'
SCRATCH=Path('.local-check/starboard-sight')
POSITIONS=range(1,18)
CAMERAS={'360-off':'webgl','canvas':'canvas'}
PHOTO=FRAME.replace('view.exploreMagnified=false','view.exploreMagnified=zoom===2').replace(
    '{camera,actors,timeMs,soft}','{camera,actors,timeMs,soft,zoom}')
SHA=lambda value:sha256(encode(value)).hexdigest()


def traverse(test,keys):
    sequence={}
    for n in POSITIONS:
        name=f'north-{n}-1-SC'
        point=test[name]
        observer=point['camera']
        rival=point['actors'][0]
        assert observer['id']=='a1' and not observer['crouching']
        assert rival['id']=='c1' and rival['crouching']
        xyz=lambda actor:[actor[k] for k in ('x','y','z')]
        assert math.dist(xyz(observer),[-14.2-n/10,n/30,-8.9])<1e-9
        assert math.dist(xyz(rival),[-13.2,0,-7.1])<1e-9
        assert keys[name]['open']==(n<=11)
        sequence[name]=query(dict(observer,isMoving=True),rival,2*(n-1))
    return sequence


def instrument(page,mode,zoom):
    page.evaluate('z=>{view.exploreMagnified=z===2;view.movement.reset()}',zoom)
    if mode=='canvas':
        page.evaluate('src=>{view.depot=null;window.readBody=(0,eval)(src)}',SOFT)
    elif zoom==2:
        # ArenaView doubles its focal length under Explore magnification. The
        # direct depth probe must follow it even if the head is off screen.
        src=probe_path().read_text('utf-8-sig')
        src=src.replace('const baseFocal=Math.min','const baseFocal=2*Math.min')
        src=src.replace("if(!count)throw Error('No unoccluded body inside the frame');",
                        "if(!count){l=t=0;rr=width-1;b=height-1}")
        page.evaluate(src,dict(width=360,height=204,smooth=mode=='360-on'))
        page.evaluate('src=>{window.readBody=(0,eval)(src)}',SAMPLE)


def capture(phase,url):
    folder=HERE/phase
    folder.mkdir(parents=True,exist_ok=True)
    SCRATCH.mkdir(parents=True,exist_ok=True)
    test,keys=cases()
    series=traverse(test,keys)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=360,height=204))
        page.goto(url+'/health')
        rev=page.evaluate(OPEN.replace('gyumri',WORLD))
        print(phase,rev,flush=True)
        points=[[who[k] for k in ('x','y','z')] for pose in series.values()
                for who in (pose['camera'],pose['actors'][0])]
        assert all(page.evaluate(VERIFY,points))
        walks={k:v for k,v in poses(page).items() if k.startswith(('uphill-','gallery-'))}
        doc=dict(revision=rev,chrome=browser.version,static=SHA(test),moving=SHA(walks),
                 sequence=SHA(series),modes={})
        for mode in MODES:
            canvas=mode=='canvas'
            prepare(page,'360-off' if canvas else mode)
            info=doc['modes'][mode]=dict(photos={},travel={})
            if mode in CAMERAS:
                for zoom in (1,2):
                    shots=info['photos'][str(zoom)]={}
                    for name,pose in series.items():
                        raw=page.evaluate(PHOTO,dict(**pose,soft=canvas,zoom=zoom))
                        frame=Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB')
                        assert frame.size==SCREEN
                        file=f'{CAMERAS[mode]}-{zoom}-{name}.webp'
                        frame.save(folder/file,lossless=True,method=1)
                        shots[name]=dict(file=file,rgb=sha256(frame.tobytes()).hexdigest())
            for zoom in (1,2):
                instrument(page,mode,zoom)
                travel=info['travel'][str(zoom)]=distinct(page,series)
                store(folder/'data.json.gz',doc)
                print(mode,zoom,[r['body'] for r in travel.values()],flush=True)
            if not canvas:
                prepare(page,mode)
            instrument(page,mode,1)
            for label,tests in [('walk',walks),('still',test)]:
                info[label]=rows=distinct(page,tests)
                store(folder/'data.json.gz',doc)
                print(mode,label,len(rows),sum(r['body']>0 for r in rows.values()),flush=True)
        page.close()

def boundary(test):
    # The millimetre route replay puts the first blocked observation at 1196.
    # Keep the last coarse probe at 1200 to tie the fine run back to Tideguard.
    out={}
    for n in range(1190,1201):
        for reverse in (0,1):
            for stance in ('SS','SC','CS','CC'):
                source=test[f'north-12-{reverse}-{stance}']
                a,b=source['camera'],source['actors'][0]
                def point(p):
                    return p if p['id']=='c1' else dict(p,x=-14.2-n/1000,y=n/3000)
                a,b=point(a),point(b)
                yaw=math.atan2(b['x']-a['x'],b['z']-a['z'])
                out[f'edge-{n}-{reverse}-{stance}']=query(dict(a,yaw=yaw),dict(b,yaw=yaw+math.pi),0)
    return out


SELECTED={'still':'north-11-1-SC','clear':'edge-1195-1-SC','blocked':'edge-1196-1-SC','fragment':'north-34-0-CS'}


def focus(phase,url):
    folder=HERE/phase
    record=read(folder/'data.json.gz')
    test,keys=cases()
    close={k:q for k,q in test.items() if keys[k]['open'] or keys[k]['room'] or k in SELECTED.values()}
    close.update(boundary(test))
    assert len(close)==249
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=360,height=204))
        page.goto(url+'/health')
        rev=page.evaluate(OPEN.replace('gyumri',WORLD))
        assert rev==record['revision'] and browser.version==record['chrome']
        points=[[pose['camera'][k] for k in ('x','y','z')] for pose in boundary(test).values()]
        assert all(page.evaluate(VERIFY,points))
        doc=dict(poses=SHA(close),modes={})
        for mode in MODES:
            canvas=mode=='canvas'
            prepare(page,'360-off' if canvas else mode)
            info=doc['modes'][mode]=dict(photos={},metrics={})
            if mode in CAMERAS:
                for zoom in (1,2):
                    photos=info['photos'][str(zoom)]={}
                    for tag,name in SELECTED.items():
                        pose=close[name]
                        raw=page.evaluate(PHOTO,dict(**pose,soft=canvas,zoom=zoom))
                        frame=Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB')
                        assert frame.size==SCREEN
                        file=f'{CAMERAS[mode]}-{zoom}-{tag}.webp'
                        frame.save(folder/file,lossless=True,method=1)
                        photos[name]=dict(file=file,rgb=sha256(frame.tobytes()).hexdigest())
            for zoom in (1,2):
                instrument(page,mode,zoom)
                subset=close if zoom==2 else {k:v for k,v in close.items() if k.startswith('edge-') or k in SELECTED.values()}
                rows=info['metrics'][str(zoom)]=distinct(page,subset)
                if zoom==1:
                    original=record['modes'][mode]['still']
                    assert rows['north-11-1-SC']==original['north-11-1-SC']
                    for k,r in rows.items():
                        if k.startswith('edge-1200-'):
                            assert r['bodyHash']==original[k.replace('edge-1200','north-12')]['bodyHash']
                print(mode,zoom,[rows[k]['body'] for k in SELECTED.values()],flush=True)
        store(folder/'focus.json.gz',doc)
        page.close()

def edge_controls(test):
    series=boundary(test)
    survey=read(HERE.parent/'routes/extra.json.gz')
    runs=[r for r in survey['runs'] if r['key'][0]=='market']
    assert [(int(r['first']),int(r['last']),r['key'][1]) for r in runs]==[
        (1000,1195,[]),(1196,4700,[79])]
    matches=0
    for item in survey['cases']:
        c=item['shot']
        if c['name'] not in ('market:1195','market:1196'):
            continue
        n=int(c['name'].split(':')[1])
        tag=f"edge-{n}-{int(c['reverse'])}-{'C' if c['low'] else 'S'}{'C' if c['otherLow'] else 'S'}"
        cam=series[tag]['camera']
        assert math.dist([cam['x'],cam['y']+(.83 if c['low'] else 1.21),cam['z']],c['start'])<1e-8
        assert c['visible']==(n==1195)
        matches+=1
    assert matches==16
    return {k:int(k.split('-')[1])<=1195 for k in series}


def groups(keys):
    selections={
        'all':list(keys),
        'clear':[k for k,v in keys.items() if v['open']],
        'blocked':[k for k,v in keys.items() if not v['open']],
        'roomHits':[k for k,v in keys.items() if v['recipient']],
        'offsetClear':[k for k,v in keys.items() if v['open'] and not v['room']],
        'doorHits':[k for k,v in keys.items() if v['name'] in ('quay-door','market-door')],
        'roomBlocked':[k for k,v in keys.items() if v['room'] and not v['open']]}
    for site in (*RAILS,*DOORS,'lane-window'):
        selections[site]=[k for k,v in keys.items() if v['name']==site]
    for idx in (71,72,73,74,75,76,79):
        selections[str(idx)]=[k for k,v in keys.items() if idx in v['block']]
    selections['railTest']=[k for k,v in keys.items() if any(idx in range(71,77) or idx==79 for idx in v['block'])]
    selections['blockedOther']=[k for k,v in keys.items() if v['block'] and k not in selections['railTest']]
    return selections


def counts(a,b,names):
    result=stats(a,b,names)
    result.update(gain=result['afterPixels']-result['beforePixels'],
                  new=[k for k in names if not a[k]['body'] and b[k]['body']],
                  lostColour=[k for k in names if a[k]['onBody'] and not b[k]['onBody']])
    return result


def analyse(mode,data,focus,keys,edges):
    a,b=[doc['modes'][mode] for doc in data]
    src,dst=[doc['modes'][mode] for doc in focus]
    groups1=groups(keys)
    left,right=a['still'],b['still']
    assert left.keys()==right.keys()==keys.keys() and len(keys)==1360
    assert a['walk'].keys()==b['walk'].keys() and len(a['walk'])==368
    metrics={k:counts(left,right,names) for k,names in groups1.items()}
    metrics['ramp']=counts(a['walk'],b['walk'],list(a['walk']))
    for kind in ('uphill','gallery'):
        metrics[kind]=counts(a['walk'],b['walk'],[k for k in a['walk'] if k.startswith(kind)])
    metrics['zoom']={}
    for label in ('clear','roomHits','roomBlocked'):
        metrics['zoom'][label]=counts(src['metrics']['2'],dst['metrics']['2'],groups1[label])
    for label in ('clear','roomHits','ramp'):
        for value in ([metrics[label]] if label=='ramp' else [metrics[label],metrics['zoom'][label]]):
            assert value['total']==value['before']==value['after']==value['colourAfter']
    assert not metrics['roomHits']['changed'] and not metrics['ramp']['changed']
    assert not metrics['clear']['smaller'] and not metrics['zoom']['roomHits']['changed']
    metrics['edge']={}
    metrics['motion']={}
    for zoom in ('1','2'):
        for label,views,names in [('edge',[src['metrics'][zoom],dst['metrics'][zoom]],edges),
                                   ('motion',[a['travel'][zoom],b['travel'][zoom]],
                                    {k:keys[k]['open'] for k in a['travel'][zoom]})]:
            tests=metrics[label][zoom]={}
            for section,opened in [('clear',True),('blocked',False)]:
                tests[section]=counts(*views,[k for k,clear in names.items() if clear==opened])
            openrows=tests['clear']
            assert openrows['before']==openrows['after']==openrows['colourAfter']==openrows['total']
        for old,near in ((a,src),(b,dst)):
            if zoom=='1':
                assert near['metrics'][zoom]['north-11-1-SC']==old['still']['north-11-1-SC']
                for k,r in near['metrics'][zoom].items():
                    if k.startswith('edge-1200-'):
                        assert r['bodyHash']==old['still'][k.replace('edge-1200','north-12')]['bodyHash']
    return metrics


def pictures(keys,data,focus):
    motion,stills={},{}
    for mode,engine in CAMERAS.items():
        motion[engine],stills[engine]={},{}
        for z in ('1','2'):
            segment=motion[engine][z]=[]
            close=stills[engine][z]={}
            def shot(name,what,frames,masks,files):
                pair={}
                for stage,record in zip(('before','after'),frames):
                    samples=record['modes'][mode]
                    r=samples[masks][z][name]
                    photo=samples[files][z][name]
                    path=HERE/stage/photo['file']
                    assert path.name==f'{engine}-{z}-{what}.webp'
                    image=Image.open(path).convert('RGB')
                    assert image.size==SCREEN and sha256(image.tobytes()).hexdigest()==photo['rgb']
                    pair[stage]=dict(body=r['body'],onBody=r['onBody'],path=f'sight/{stage}/{path.name}')
                return pair
            for n in POSITIONS:
                name=f'north-{n}-1-SC'
                segment.append(dict(n=n,ms=round(1000*(n-1)/30),open=keys[name]['open'],
                                    **shot(name,name,data,'travel','photos')))
            for tag,name in SELECTED.items():
                close[tag]=shot(name,tag,focus,'metrics','photos')
    assert len(list(HERE.glob('*/*.webp')))==168
    return motion,stills


def publish(keys,data,focus):
    motion,stills=pictures(keys,data,focus)
    payload=('window.starboardSight='+encode(motion).decode()+';\n'+
             'window.starboardStills='+encode(stills).decode()+';\n').encode()
    return payload


def verify_parts(data,metrics):
    # The isolated brim and head overlap. Counts are separate render passes.
    probes=read(HERE/'parts.json.gz')
    names=[f'north-{n}-0-CS' for n in range(34,42)]
    assert set(probes)=={'head','hat','bare','rest','brim'}
    result={}
    for m in MODES:
        assert metrics[m]['blocked']['new']==names
        full=data['modes'][m]['still']
        samples=result[m]={}
        for k in names:
            head=probes['head'][m][k]
            rest=probes['rest'][m][k]
            assert rest['body']==rest['onBody']==0
            assert head['bodyHash']==full[k]['bodyHash']==probes['bare'][m][k]['bodyHash']
            assert head['onBody']==full[k]['onBody']>0
            if m!='canvas':
                assert head['colourDeltaHash']==full[k]['colourDeltaHash']
            samples[k]=dict(head=head['body'],brim=probes['brim'][m][k]['body'],
                            hat=probes['hat'][m][k]['body'],rest=rest['body'],bounds=head.get('ltrb'))
    return result


def verify(offline):
    test,keys=cases()
    series=traverse(test,keys)
    close={k:q for k,q in test.items() if keys[k]['open'] or keys[k]['room'] or k in SELECTED.values()}
    close.update(boundary(test))
    edges=edge_controls(test)
    builds=load(HERE.parent/'routes/comparison.json')['builds']
    data=[read(HERE/s/'data.json.gz') for s in ('before','after')]
    focus=[read(HERE/s/'focus.json.gz') for s in ('before','after')]
    prior,current=data
    assert prior['chrome']==current['chrome'] and prior['revision']!=current['revision']
    assert prior['static']==current['static']==SHA(test)
    assert prior['sequence']==current['sequence']==SHA(series)
    assert prior['moving']==current['moving']
    assert all(doc['poses']==SHA(close) for doc in focus)
    assert all(doc['revision']==builds[k]['revision'] for doc,k in zip(data,('Filigree','Starboard')))
    original=read(TIDE/'after/data.json.gz')
    assert original['static']==prior['static'] and original['moving']==prior['moving']
    for mode in MODES:
        for field in ('walk','still'):
            samples=prior['modes'][mode][field]
            assert all(samples[k]['bodyHash']==row['bodyHash']
                       for k,row in original['modes'][mode][field].items())
    js=publish(keys,data,focus)
    modes={m:analyse(m,data,focus,keys,edges) for m in MODES}
    report=dict(before=prior['revision'],after=current['revision'],chrome=prior['chrome'],modes=modes,
                sequence=series,edges=edges,parts=verify_parts(current,modes),framesSha256=sha256(js).hexdigest(),frames=168)
    for m,r in modes.items():
        print(m,'normal',r['clear'],'zoom',r['zoom']['clear'],'blocked gains',r['blocked']['larger'])
    if offline:
        assert encode(load(HERE/'comparison.json'))==encode(report)
        assert (HERE/'frames.js').read_bytes()==js
    else:
        write(HERE/'comparison.json',report)
        (HERE/'frames.js').write_bytes(js)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=['before','after','focus-before','focus-after','compare','verify'])
    cli.add_argument('--url')
    args=cli.parse_args()
    if args.action in ('compare','verify'):
        verify(args.action=='verify')
    else:
        phase=args.action.split('-')[-1]
        url=args.url or 'http://127.0.0.1:'+('5081' if phase=='before' else '7240')
        if not args.action.startswith('focus-'):
            capture(phase,url)
        focus(phase,url)
