"""Northreed. Measure the served builds, including all crossing frames from the Bluewire trial."""
import argparse
import base64
import math
from hashlib import sha256
import io
import json
from pathlib import Path
from urllib.request import urlopen

from PIL import Image
from playwright.sync_api import sync_playwright

from bluewire_lamp import (HERE as PREVIOUS, WICK, ROOT, OPEN, SOURCE, MODES_ALL, MODES_ORDER,
                           SOFTWARE, WORLD, PHOTO_OPEN, LOAD, DRAW, SHAPES, aim_result,
                           encode, prepare, roster, read, store, sweep, distinct, load,
                           extents, pass_through, f32)
from bluewire_lamp_north import crossings, delta

HERE=ROOT/'northreed/lamp'
PUBLIC={'before':('5081',0), 'after':('7232',8)}
COLUMNS=('A/a6/c6/20Hz/413','A/c6/a6/20Hz/413','A/a8/c6/20Hz/426','A/c6/a8/20Hz/426')
A3='c8A-a6B/c8/occupied/a3/28'


def sheet(page,poses,records,folder):
    image=Image.new('RGB',(256,128))
    manifest={}
    for j,key in enumerate(COLUMNS):
        snap=page.evaluate('q=>stepSample(q,true)',poses[key])
        x,y,w,h=snap['box']
        assert w<=64 and h<=64
        assert snap['alpha']==records[key]['alpha'] and len(snap['v'])==records[key]['body']
        frame=Image.open(io.BytesIO(base64.b64decode(snap['image']))).convert('RGB')
        assert frame.size==(800,450)
        if j in (0,3):
            frame.save(folder/('a6-413.webp' if not j else 'c6-426.webp'),lossless=True,method=1)
        mask=Image.new('L',frame.size)
        for code in snap['v']:
            n,value=divmod(code,256)
            mask.putpixel((n%800,n//800),value)
        left,top=x+w//2-32,y+h//2-32
        rect=(left,top,left+64,top+64)
        for line,src in enumerate([frame,mask]):
            image.paste(src.crop(rect),(64*j,64*line))
        manifest[key]={'origin':[left,top], 'camera':poses[key]['camera'],'timeMs':poses[key]['timeMs'],
                       'rgb':sha256(frame.tobytes()).hexdigest()}
    image.resize((1024,512),Image.Resampling.NEAREST).save(folder/'crossings.png')
    return manifest


def inspect_lamp(browser,url,revision):
    page=browser.new_page(viewport={'width':960,'height':540})
    page.goto(url+'/health')
    page.evaluate(PHOTO_OPEN)
    loader=LOAD.replace('view.art.skyline','view.art?.skyline').replace(
        '640px;height:360px','960px;height:540px')
    assert page.evaluate(loader,WORLD)==revision
    info=page.evaluate(SHAPES)
    model=page.evaluate("view.scene.meshes.find(m=>m.id==='fanlight-frame')")
    shots=read(ROOT/'gillmark/lamp/views.json.gz')['poses']
    hashes={}
    for mode in ('webgl','canvas'):
        for tag,pose in shots.items():
            im=page.evaluate(DRAW,dict(p=pose,mode=mode))
            frame=Image.open(io.BytesIO(base64.b64decode(im))).convert('RGB')
            assert frame.size==(960,540)
            hashes[f'{mode}-{tag}']=sha256(frame.tobytes()).hexdigest()
    page.close()
    return dict(images=hashes,mesh=info,frame=model)


def broad_report(a,b):
    original=read(WICK/'motion/pairs.json.gz')
    changes=read(ROOT/'fanlight/edges/wide-changes.json.gz')
    results={}
    for mode in MODES_ORDER:
        old=original[mode]
        base={k:changes[mode].get(k,r['before']) for k,r in old.items()}
        left,right=({**base,**side['wide'][mode]['changed']} for side in (a,b))
        # The browser reports the whole empty record for a fully off-screen control.
        for rows,side in ((left,a),(right,b)):
            raw={k:dict(body=r['body'],bodyHash=r['bodyHash']) if r['bodyHash'] else r
                 for k,r in rows.items()}
            assert len(raw)==side['wide'][mode]['total']==3726
            assert sha256(encode(raw)).hexdigest()==side['wide'][mode]['digest']
        info=results[mode]={}
        info['wide']=delta(left,right)
        confirmed=lambda s:{k:r for k,r in s.items() if aim_result(k,old[k]['label'])}
        equipment=lambda s:{k:r for k,r in s.items() if old[k]['label']['site'] in ('brake','aid-chest')}
        info['confirmed']=delta(confirmed(left),confirmed(right))
        info['equipment']=delta(equipment(left),equipment(right))
    return results


def run(phase,url):
    mm=PUBLIC[phase][1]
    trial=read(PREVIOUS/f'trial/band-{mm}mm.json.gz')
    folder=HERE/phase
    folder.mkdir(parents=True,exist_ok=True)
    out={'source':sha256(urlopen(url+SOURCE).read()).hexdigest()}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url+'/health')
        out['revision']=page.evaluate(OPEN.replace('gyumri',WORLD))
        out['chrome']=browser.version
        cases,labels,poses=roster(page)
        extra=crossings(page)
        out['posesSha256']=sha256(json.dumps(extra,sort_keys=True).encode()).hexdigest()
        assert out['posesSha256']==trial['posesSha256']
        print(phase,out['revision'],'poses checked',len(poses),len(extra),flush=True)
        out['wide']=sweep(page,cases,labels,None)
        if not mm:
            ref=read(PREVIOUS/'after/checks.json.gz')
            for mode in MODES_ORDER:
                assert out['wide'][mode]['digest']==ref['wide'][mode]['digest'],mode
                out['wide'][mode]['matchesTrial']=True
        store(folder/'checks.json.gz',out)
        if mm:
            print('Broad results',broad_report(read(HERE/'before/checks.json.gz'),out),flush=True)
        for mode in MODES_ALL:
            prepare(page,mode if mode!='canvas' else '800-off')
            if mode=='canvas':
                page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",SOFTWARE)
            rows=distinct(page,{**poses,**extra})
            out[mode]={'focus':{k:rows[k] for k in poses},'extra':{k:rows[k] for k in extra}}
            print(mode,'A3',rows[A3]['body'],'exact trial agreement',out[mode]==trial[mode],flush=True)
            if mode=='800-off':
                out['sheet']=sheet(page,extra,rows,folder)
            store(folder/'checks.json.gz',out)
        page.close()
        out.update(inspect_lamp(browser,url,out['revision']))
        print('frame',out['mesh']['faces'],'complete',flush=True)
        store(folder/'checks.json.gz',out)



def geometry(before,after):
    old,current=before['frame'],after['frame']
    assert old['id']==current['id']=='fanlight-frame' and current['decoration']
    assert before['mesh']['bounds']==after['mesh']['bounds']
    ident=lambda sample:{k:v for k,v in sample['mesh']['found'].items() if k!='fanlight-frame'}
    assert ident(before)==ident(after)
    assert current['vertices'][:-8]==old['vertices'] and current['faces'][:-6]==old['faces']
    vertices=current['vertices'][-8:]
    bounds=extents(vertices)
    packed=extents([list(map(f32,v)) for v in vertices])
    assert len(set(map(tuple,vertices)))==8
    assert all(v in interval for point in vertices for v,interval in zip(point,bounds))
    planes=set()
    for face in current['faces'][-6:]:
        assert face['material']=='hoistGlaze'
        assert min(face['indices'])>=len(old['vertices']) and len(set(face['indices']))==4
        for axis,(lo,hi) in enumerate(bounds):
            for value in (lo,hi):
                if all(current['vertices'][i][axis]==value for i in face['indices']):
                    planes.add((axis,value))
    assert len(planes)==6
    reference=load(PREVIOUS.parent/'routes/isolated-north.json')
    routes=HERE.parent/'routes'
    audit=load(routes/'comparison.json')
    assert audit['frame']['newlyMarked']==reference['assigned']
    for phase,data in zip(PUBLIC,[before,after]):
        assert data['revision']==audit['editions'][phase]['mapRevision']
    observed={(label,t):face for label,t,_,_,_,face in read(routes/'lines.json.gz')['contacts78']}
    chosen=[reference['dimensions'][0],[1.206,1.214],reference['dimensions'][2]]
    assert max(abs(x-y) for x0,y0 in zip(bounds,chosen) for x,y in zip(x0,y0))<1e-10
    direct={(r['label'],r['tick']):r for r in read(PREVIOUS.parent/'routes/direct.json.gz')}
    prior={(label,t):(a,b) for label,t,a,b,_,_ in read(ROOT/'fanlight/routes/after-lines.json.gz')['contacts78']}
    samples=[]
    for label,t,positions in reference['samples']:
        row=direct[label,t]
        xyz=lambda team:tuple(row[team][f] for f in ('x','torsoY','z'))
        p,q=xyz('cyan'),xyz('amber')
        signed=pass_through(p,q,bounds)
        f=pass_through(p,q,packed)
        assert signed and f and p[1]==q[1]==1.21
        # The isolated trial used clipped #78 endpoints rounded to seven decimals.
        approximate=pass_through(*prior[label,t],bounds)
        for endpoint,point in zip(('entry','exit'),positions):
            assert max(abs(x-y) for x,y in zip(approximate[endpoint],point))<1e-9
            assert max(abs(x-y) for x,y in zip(signed[endpoint],point))<1e-7
        assert all(row[k][team+'Recipient'] is None for k in ('duel','occupied') for team in ('cyan','amber'))
        # At 800 x 450, an unzoomed camera has a 562.5 px focal length.
        subtense=[]
        for team,key in [('cyan','cyanToAmber'),('amber','amberToCyan')]:
            depth=math.dist(xyz(team),signed['entry' if team=='cyan' else 'exit'])
            subtense.append(round(.008*562.5/depth,4))
            assert not row[key]['pulseReaches']
        contact=observed[label,t]
        assert contact[0]>=len(old['faces']) and math.dist(contact[1:],signed['entry'])<1e-7
        def nearest_edge(contact,limits):
            return 1000*min(min(x-lo,hi-x) for side in ('entry','exit')
                            for x,(lo,hi) in zip(contact[side][:2],limits[:2]))
        samples.append(dict(label=label,tick=t,lengthMm=signed['lengthMm'],
                            nearestEdgeMm=round(nearest_edge(signed,bounds),7),
                            packedNearestEdgeMm=round(nearest_edge(f,packed),7),
                            packedLengthMm=f['lengthMm'],heightPxBySeat=subtense))
    assert len(samples)==82
    return dict(bounds=bounds,packedBounds=packed,segments=samples,
                before=before['mesh']['found']['fanlight-frame'],after=after['mesh']['found']['fanlight-frame'])


def verify_crops(data,part):
    tab=Image.open(HERE/part/'crossings.png').convert('RGB')
    assert tab.size==(1024,512)
    small=tab.resize((256,128),Image.Resampling.NEAREST)
    assert small.resize((1024,512),Image.Resampling.NEAREST).tobytes()==tab.tobytes()
    for i,k in enumerate(COLUMNS):
        recorded=data['800-off']['extra'][k]
        packed=small.crop((64*i,64,64*i+64,128)).convert('L').tobytes()
        assert 4096-packed.count(0)==recorded['body'] and sum(packed)==recorded['alpha']
        if i in (0,3):
            frame=Image.open(HERE/part/('a6-413.webp' if i==0 else 'c6-426.webp')).convert('RGB')
            assert sha256(frame.tobytes()).hexdigest()==data['sheet'][k]['rgb']
            x,y=data['sheet'][k]['origin']
            assert frame.crop((x,y,x+64,y+64)).tobytes()==small.crop((i*64,0,i*64+64,64)).tobytes()


def four_mm(override=None):
    # Compact record of the superseded publication. The raw pilot remains in Bluewire.
    current=read(HERE/'before/checks.json.gz')
    trial=read(PREVIOUS/'trial/band-4mm.json.gz')
    assert trial['posesSha256']==current['posesSha256']
    checks=broad_report(current,trial)
    for mode in MODES_ALL:
        info=checks.setdefault(mode,{})
        for group in ('extra','focus'):
            info[group]=delta(current[mode][group],trial[mode][group])
    path=HERE/'four-mm.json'
    if override:
        data=read(override/'after/checks.json.gz')
        for mode in MODES_ALL:
            assert data[mode]==trial[mode]
        for mode in MODES_ORDER:
            assert data['wide'][mode]['digest']==trial['wide'][mode]['digest']
        doc=dict(revision=data['revision'],source=data['source'],images=data['images'],
                 controls=checks,digests={k:v['digest'] for k,v in data['wide'].items()})
        path.write_bytes((json.dumps(doc,indent=2)+'\n').encode())
    doc=load(path)
    assert doc['controls']==json.loads(json.dumps(checks))
    assert doc['digests']=={k:v['digest'] for k,v in trial['wide'].items()}


def seal():
    a,b=[read(HERE/k/'checks.json.gz') for k in PUBLIC]
    assert a['revision']==read(PREVIOUS/'after/checks.json.gz')['revision']!=b['revision']
    assert a['posesSha256']==b['posesSha256']
    measures=geometry(a,b)
    expected=set()
    for segment in measures['segments']:
        pair,marks=segment['label'].split()
        c,t=pair.lower().split('/')
        for eye,other in ((c,t),(t,c)):
            for kind in ('native','20Hz'):
                expected.add(f"{marks[0]}/{eye}/{other}/{kind}/{segment['tick']}")
    assert len(expected)==328
    report=dict(geometry=measures,before=a['revision'],after=b['revision'],controls={},views={},sheet={})
    for phase,data in zip(PUBLIC,[a,b]):
        verify_crops(data,phase)
        trial=read(PREVIOUS/f'trial/band-{PUBLIC[phase][1]}mm.json.gz')
        if phase=='before':
            broad=read(PREVIOUS/'after/checks.json.gz')
            for mode in MODES_ORDER:
                assert data['wide'][mode]['digest']==broad['wide'][mode]['digest']
        for mode in MODES_ALL:
            assert data[mode]==trial[mode],(phase,mode)
            assert data[mode]['extra'].keys()==expected
    assert a['images']==read(PREVIOUS/'after/checks.json.gz')['images']
    for tag,digest in a['images'].items():
        matches=b['images'][tag]==digest
        assert matches==('northbound' not in tag)
        report['views'][tag]=dict(before=digest,after=b['images'][tag],same=matches)
    for key in COLUMNS:
        subject=report['sheet'][key]={}
        for field in ('origin','camera','timeMs'):
            assert a['sheet'][key][field]==b['sheet'][key][field]
            subject[field]=a['sheet'][key][field]
        for mode in MODES_ALL:
            subject[mode]=[{f:q[mode]['extra'][key].get(f) for f in ('body','alpha','onBody')} for q in (a,b)]
    wide=broad_report(a,b)
    for mode in MODES_ALL:
        info=report['controls'][mode]={}
        for category in ('focus','extra'):
            left,right=a[mode][category],b[mode][category]
            counts=info[category]=delta(left,right)
            counts['fewerRGB']=sum(left[k]['onBody']>r['onBody'] for k,r in right.items())
            counts['lostRGB']=sum(left[k]['onBody']>0==r['onBody'] for k,r in right.items())
            assert not counts['disappeared'] and not counts['lostRGB']
            if category=='extra':
                assert all(r['onBody'] and r['body'] for rows in (left,right) for r in rows.values())
        assert a[mode]['focus'][A3]['bodyHash']==b[mode]['focus'][A3]['bodyHash']
        info['A3']=b[mode]['focus'][A3]['body']
        if mode in MODES_ORDER:
            info.update(wide[mode])
            assert not info['wide']['disappeared']
            assert not info['equipment']['changed']
        print(mode,info['A3'],info['extra']['worst'],info.get('wide'))
    (HERE/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['before','after','seal'])
    p.add_argument('--url')
    p.add_argument('--four',type=Path,help='Optional earlier 4 mm capture folder to refresh its concise receipt')
    args=p.parse_args()
    if args.action=='seal':
        four_mm(args.four)
        seal()
    else:
        run(args.action,(args.url or 'http://127.0.0.1:'+PUBLIC[args.action][0]).rstrip('/'))
