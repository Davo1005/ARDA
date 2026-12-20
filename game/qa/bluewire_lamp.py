"""Recheck the public Lamp model on both sides of the south tie change."""
import argparse
import base64
import gzip
from hashlib import sha256
import io
import math
import json
from pathlib import Path
from struct import pack, unpack
from urllib.request import urlopen

from PIL import Image
from playwright.sync_api import sync_playwright

from fanlight_edges import (CERULEAN, MODES, MODES_ORDER, OPEN, ROOT, SOFTWARE, WICK, WIDE,
                            aim_result, distinct, focus, load, make_cases, prepare, probe_path)
from fanlight_views import DRAW, LOAD, OPEN as PHOTO_OPEN, SHAPES, WORLD
from gillmark_lamp import SOUTH, SOURCE, read, segment

HERE = ROOT/'bluewire/lamp'
TRIAL = ROOT/'gillmark/lamp'
TRIAL_NAME = {'before':'current', 'after':'south'}
MODES_ALL = (*MODES_ORDER, 'canvas')


def encode(data):
    return json.dumps(data, separators=(',', ':'), sort_keys=True).encode()


def store(path, data):
    path.write_bytes(gzip.compress(encode(data), mtime=0))


def roster(page):
    contact = load(WICK/'native/after-cerulean-contact.json')
    walks = read(WICK/'motion/walks.json.gz')
    cases, labels, _ = make_cases(page, contact, walks, CERULEAN)
    samples = focus(cases, contact)
    for eye in ('c8', 'a6'):
        for tick in range(29, 35):
            key = f'c8A-a6B/{eye}/aim/20Hz/{tick}'
            samples[key] = cases[key]
    assert len(samples) == 132 and len(cases) == 3726
    return cases, labels, samples


def sweep(page, cases, labels, trial):
    """Use the same pose-specific unoccluded box, compare the entire packed alpha hash."""
    old = read(WICK/'motion/pairs.json.gz')
    changes = read(ROOT/'fanlight/edges/wide-changes.json.gz')
    expected = read(TRIAL/f'broad-{trial}.json.gz') if trial else None
    out = {}
    for mode in ('360-off', '360-on', '800-off'):
        w,h,smooth = MODES[mode]
        page.set_viewport_size({'width':w,'height':h})
        source = probe_path().read_text('utf-8-sig')
        source = source.replace('let control=clearCache.get(cacheKey);','let control={box:q.box};')
        source = source.replace('window.stepPhoto=q=>','window.readBody='+WIDE+';window.stepPhoto=q=>')
        page.evaluate(source,dict(width=w,height=h,smooth=smooth))
        original = old[mode]
        assert labels == {k:r['label'] for k,r in original.items()}
        rows = distinct(page,{k:{**q,'box':original[k]['before']['box']} for k,q in cases.items()})
        assert rows.keys() == cases.keys()
        diff = {}
        for k, row in rows.items():
            prior = changes[mode].get(k, original[k]['before'])
            if any(row[col] != prior[col] for col in ('body','bodyHash')):
                diff[k] = row
        matches = diff == expected[mode]['diff'] if expected else None
        print('sweep', mode, len(rows), 'vs Fanlight', len(diff), 'matches trial', matches, flush=True)
        if expected:
            assert matches
        out[mode] = dict(total=len(rows), changed=diff, digest=sha256(encode(rows)).hexdigest(),
                         matchesTrial=matches, visible=sum(r['body']>0 for r in rows.values()))
    return out


def crops(page,poses,records,folder):
    # Columns are ticks 28 with A3, then 30, 31, 33 in the moving duel.
    panels=Image.new('RGB',(48*4,96))
    for column, tick in enumerate((28,30,31,33)):
        name='occupied/a3/28' if tick==28 else f'aim/20Hz/{tick}'
        key='c8A-a6B/c8/'+name
        snap=page.evaluate('q=>stepSample(q,true)',poses[key])
        x,y,w,h=snap['box']
        assert w<=48 and h<=48 and len(snap['v'])==records[key]['body']
        frame=Image.open(io.BytesIO(base64.b64decode(snap['image']))).convert('RGB')
        assert frame.size==(800,450)
        mask=Image.new('L',frame.size)
        for code in snap['v']:
            n,value=divmod(code,256)
            mask.putpixel((n%800,n//800),value)
        l,t=x+w//2-24,y+h//2-24
        for line,im in enumerate([frame,mask]):
            panels.paste(im.crop((l,t,l+48,t+48)),(column*48,line*48))
    panels.resize((960,480),Image.Resampling.NEAREST).save(folder/'uphill.png')


def controls(page, poses, trial, folder):
    result = {}
    inputs = read(TRIAL/'focus.json.gz')[trial]
    for mode in MODES_ALL:
        prepare(page,mode if mode!='canvas' else '800-off')
        if mode=='canvas':
            page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}", SOFTWARE)
        records = result[mode] = distinct(page,poses)
        print('focus',mode,'uphill A3',records['c8A-a6B/c8/occupied/a3/28']['body'],
              'full match',records==inputs[mode],flush=True)
        if mode=="800-off":
            crops(page,poses,records,folder)
        assert records.keys()==inputs[mode].keys()
        for key,row in records.items():
            assert row['bodyHash']==inputs[mode][key]['bodyHash'], (mode,key)
    return result


def shots(browser, url, folder, trial, revision):
    """Use a fresh ArenaView with the production atlas and no post substitutions."""
    page = browser.new_page(viewport=dict(width=960,height=540))
    page.goto(url+'/health')
    page.evaluate(PHOTO_OPEN)
    loader = LOAD.replace('view.art.skyline','view.art?.skyline').replace(
        '640px;height:360px','960px;height:540px')
    assert page.evaluate(loader,WORLD)==revision
    info=page.evaluate(SHAPES)
    model=page.evaluate("view.scene.meshes.find(m=>m.id==='fanlight-frame')")
    prior=read(TRIAL/'views.json.gz')
    assert info['faces']==prior[trial]['faces'] and info['bounds']==prior[trial]['bounds']
    raw = {}
    for mode in ('webgl','canvas'):
        for tag, pose in prior['poses'].items():
            name=f'{mode}-{tag}'
            response=page.evaluate(DRAW,dict(p=pose,mode=mode))
            im=Image.open(io.BytesIO(base64.b64decode(response))).convert('RGB')
            assert im.size==(960,540)
            raw[name]=sha256(im.tobytes()).hexdigest()
            print(name,'matches trial',raw[name]==prior['frames'][name][trial],flush=True)
    page.close()
    return dict(images=raw,mesh=info,frame=model)


def exercise(part, url):
    folder=HERE/part
    folder.mkdir(exist_ok=True,parents=True)
    trial=TRIAL_NAME[part]
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url+'/health')
        revision=page.evaluate(OPEN.replace('gyumri',CERULEAN.world))
        cases,labels,poses=roster(page)
        print(part,revision,flush=True)
        result=dict(revision=revision,chrome=browser.version,
                    source=sha256(urlopen(url+SOURCE).read()).hexdigest())
        result['wide']=sweep(page,cases,labels,trial)
        result['focus']=controls(page,poses,trial,folder)
        page.close()
        store(folder/'checks.json.gz',result)
        result.update(shots(browser,url,folder,trial,revision))
        store(folder/'checks.json.gz',result)



def f32(value):
    return unpack('f',pack('f',value))[0]


def extents(vertices):
    return [[min(v),max(v)] for v in zip(*vertices)]


def inspect_mesh(old, new):
    a,b=old['frame'],new['frame']
    assert a['id']==b['id']=='fanlight-frame'
    assert a['decoration'] and b['decoration']
    assert new['mesh']['bounds']==old['mesh']['bounds']
    assert b['vertices'][:-8]==a['vertices'] and b['faces'][:-6]==a['faces']
    assert len(a['faces'])==280 and len(b['faces'])==286
    retained={k for k in old['mesh']['found'] if old['mesh']['found'][k]!=new['mesh']['found'].get(k)}
    assert retained=={'fanlight-frame'} and old['mesh']['found'].keys()==new['mesh']['found'].keys()
    vertices=b['vertices'][-8:]
    limits=extents(vertices)
    assert len(set(map(tuple,vertices)))==8
    for corner in vertices:
        assert all(value in axis for value,axis in zip(corner,limits))
    for axis,(c,d) in zip(limits, zip(SOUTH[:3],SOUTH[3:])):
        assert abs(axis[0]-c+d/2)<1e-10 and abs(axis[1]-c-d/2)<1e-10
    walls=set()
    for face in b['faces'][-6:]:
        assert face['material']=='hoistGlaze'
        ids=face['indices']
        assert len(set(ids))==4 and min(ids)>=len(a['vertices'])
        for i,axis in enumerate(limits):
            for edge in axis:
                if all(b['vertices'][j][i]==edge for j in ids):
                    walls.add((i,edge))
    assert len(walls)==6
    supports=[]
    for start in range(0,len(a['vertices'])-7):
        post=extents(a['vertices'][start:start+8])
        if all(abs(hi-lo-d)<1e-9 for (lo,hi),d in zip(post,(.014,2.8,.014))):
            overlap=[min(hi,h)-max(lo,l) for (lo,hi),(l,h) in zip(post,limits)]
            if min(overlap)>0:
                supports.append([round(x*1000,6) for x in overlap])
    # The packed vertices have repeated corners, so count distinct staves only.
    assert supports and all(v==[1,8,6] for v in supports),supports
    return limits, extents([list(map(f32,point)) for point in vertices])


def pass_through(p,q,limits):
    """Closed segment vs axis-aligned planes. Units in m unless the field says mm."""
    box=[(lo+hi)*.5 for lo,hi in limits]+[hi-lo for lo,hi in limits]
    a,b=segment(p,q,box),segment(q,p,box)
    if not a:
        return None
    assert b
    def mm(distance):
        return round(distance*1e3,7)
    return dict(entry=a,exit=b,lengthMm=mm(math.dist(a,b)),
                entryInsetMm=[mm(min(x-lo,hi-x)) for x,(lo,hi) in zip(a[:2],limits)],
                exitFace=['xyz'[i]+side for i,(lo,hi) in enumerate(limits)
                          for side,c in [('-',lo),('+',hi)] if abs(b[i]-c)<1e-10])


def contacts(limits,packed):
    rows=read(WICK/'native/after-cerulean-tracks.json.gz')['paths']
    paths={r['name']:[(x,y+1.21,z) for t,x,y,z,*_ in r['samples']] for r in rows}
    old=read(ROOT/'fanlight/routes/after-lines.json.gz')
    expected=read(TRIAL/'crossings.json.gz')['trial']['south']
    earlier={(tag,t) for tag,t,_,_ in expected}
    hits=[]
    for tag,t,_,_,shaft,frame in old['contacts78']:
        pair,marks=tag.lower().split()
        p,q=[paths[name+'-'+mark][t] for name,mark in zip(pair.split('/'),marks.upper())]
        exact=pass_through(p,q,limits)
        single=pass_through(p,q,packed)
        assert bool(exact)==bool(single)==((tag,t) in earlier)
        if exact and not (shaft or frame):
            hits.append(dict(assignment=tag,tick=t,entry=exact,packed=single))
    assert len(hits)==8 and len(earlier)==20
    for r in hits:
        mirror=next(h for h in hits if h['tick']==r['tick'] and h['assignment']!=r['assignment'])
        assert r['entry']==mirror['entry'] and r['packed']==mirror['packed']
    return hits


def panels(edition,data,limits):
    contact=load(WICK/'native/after-cerulean-contact.json')
    case=next(c for c in contact['assignments'] if c['pair']=='c8-a6' and c['cyanMark']=='A')
    tab=Image.open(HERE/edition/'uphill.png').convert('RGB')
    assert tab.size==(960,480)
    small=tab.resize((192,96),Image.Resampling.NEAREST)
    assert tab.tobytes()==small.resize(tab.size,Image.Resampling.NEAREST).tobytes()
    info={}
    for column,tick in enumerate((28,30,31,33)):
        row=case['samples'][tick]
        source=row['cyan']
        assert not source['crouching']
        yaw=row['cyanToAmber']['aimYaw']
        co,si=math.cos(yaw),math.sin(yaw)
        eye=source['y']+1.33
        def project(x,y,z):
            dx,dz=x-source['x'],z-source['z']
            depth=dx*si+dz*co
            assert depth>0
            return [(dx*co-dz*si)*562.5/depth,(eye-y)*562.5/depth]
        target=contact['rosterAtSpawn']['a3'] if tick==28 else row['amber']
        key='c8A-a6B/c8/'+('occupied/a3/28' if tick==28 else f'aim/20Hz/{tick}')
        sample=data['focus']['800-off'][key]
        x,y,w,h=sample['box']
        l,t=x+w//2-24,y+h//2-24
        mask=small.crop((48*column,48,48*column+48,96)).convert('L')
        assert sum(mask.tobytes())==sample['alpha'] and 2304-mask.tobytes().count(0)==sample['body']
        targetOffset=project(target['x'],target['torsoY'],target['z'])
        band=[project(x,y,z) for x in limits[0] for y in limits[1] for z in limits[2]]
        atZ=limits[2][0]
        station=(atZ-source['z'])/co
        axis=source['x']+station*si
        offsetY=[(eye-h)*562.5/station for h in reversed(limits[1])]
        info[tick]=dict(key=key,aimYaw=yaw,frameOrigin=[l,t],torsoOffsetPx=targetOffset,
                        tieBoundsPx=extents(band),aimXatSouthMetres=axis,
                        southFaceYDownPx=offsetY,relativeAimXmm=round(1000*(axis-limits[0][0]),6),
                        pixels=sample['body'],coverage255=sample['alpha'])
    return info

def seal():
    a,b=[read(HERE/side/'checks.json.gz') for side in TRIAL_NAME]
    limits,single=inspect_mesh(a,b)
    hits=contacts(limits,single)
    trial=read(TRIAL/'focus.json.gz')
    photos=read(TRIAL/'views.json.gz')
    report=dict(exactBoundsM=limits,packedBoundsM=single,contacts=hits,versions={},wide={},changes={})
    for part in TRIAL_NAME:
        data=a if part=='before' else b
        trialName=TRIAL_NAME[part]
        report['versions'][part]=dict(revision=data['revision'],source=data['source'],
             browser=data['chrome'],panels=panels(part,data,limits),photos=data['images'])
        assert all(p[trialName]==data['images'][tag] for tag,p in photos['frames'].items())
        for mode in MODES_ALL:
            assert data['focus'][mode]==trial[trialName][mode]
    for mode in MODES_ALL:
        first,second=a['focus'][mode],b['focus'][mode]
        key='c8A-a6B/c8/occupied/a3/28'
        assert first[key]['bodyHash']==second[key]['bodyHash']
        report['changes'][mode]=dict(focus=len(first),matchedTrial=len(second),
                a3Count=second[key]['body'],a3Alpha=second[key].get('alpha'),
                changed=sum(first[k]['bodyHash']!=v['bodyHash'] for k,v in second.items()))
        if mode=='canvas':
            continue
        rows=read(WICK/'motion/pairs.json.gz')[mode]
        ref=read(ROOT/'fanlight/edges/wide-changes.json.gz')[mode]
        prior={k:{f:ref.get(k,row['before'])[f] for f in ('body','bodyHash')} for k,row in rows.items()}
        # The shared browser helper emits its complete empty record for out-of-frame actors.
        for row in prior.values():
            if row['bodyHash'] is None:
                row.update(unobstructed=0,alpha=0,onBody=0,onBodyDelta=0,offBody=0,
                           colourSupportHash=None,colourDeltaHash=None,box=None)
        original=a['wide'][mode]
        final=b['wide'][mode]
        assert sha256(encode(prior)).hexdigest()==original['digest'] and not original['changed']
        complete={**prior,**final['changed']}
        assert sha256(encode(complete)).hexdigest()==final['digest']
        assert final['changed']==read(TRIAL/'broad-south.json.gz')[mode]['diff']
        assert all(v['body'] or not prior[k]['body'] for k,v in complete.items())
        report['wide'][mode]=dict(total=len(rows),visible=final['visible'],matchedTrial=len(complete),
              changed=len(final['changed']),lost=0,fewer=sum(v['body']<prior[k]['body'] for k,v in complete.items()))
    for r in hits[:4]:
        print(r['assignment'],r['tick'],r['entry']['entryInsetMm'],r['packed']['entryInsetMm'],r['entry']['exitFace'])
    print(report['wide'])
    (HERE/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['before','after','seal'])
    parser.add_argument('--url',help='Already running local publication')
    args=parser.parse_args()
    if args.action=='seal':
        seal()
    else:
        exercise(args.action,(args.url or 'http://127.0.0.1:'+('5081' if args.action=='before' else '7220')).rstrip('/'))
