"""Replay Saffron's original room, readbacks and corner views on a painted scene."""
import argparse
import json
from hashlib import sha256
from urllib.parse import urlparse
import base64
from PIL import Image
from io import BytesIO
import numpy as np
from pathlib import Path
from playwright.sync_api import sync_playwright

from fernspring_edges import (
    BOOK, VIEWS, OPEN, SAMPLE, PROBE, scene, sample, cases, stats,
    comparison, motion_queries, overlaps, load_gz, isolate, read, write, probe_path, measure
)
from bookcloth_views import cameras

WORLD='saffron-tideworks'
ARCHIVE=BOOK/'saffron/motion'


def movement(browser,url,output):
    # At both ends all subdivided faces are contained in this full aluminium
    # post. Test the complete depth range, including the unpainted margin.
    extents=[[None,x,1.85*.51,z,3.8*.039,1.85*.789,.75*.972]
             for x,z in [(6+.473*3.8,-16.5),(6-.473*3.8,-23)]]
    ledger=load_gz(ARCHIVE/'samples.json.gz')
    report=dict(chrome=browser.version,world=WORLD,extents=extents,modes={})
    queries=None
    for mode,(w,h,smooth) in VIEWS.items():
        page=browser.new_page(viewport=dict(width=w,height=h))
        page.route('**/world-renderer.js*',isolate)
        page.goto(url.rstrip('/')+'/health')
        revision=page.evaluate(OPEN.replace('gyumri',WORLD))
        assert revision==report.setdefault('revision',revision)
        page.evaluate(probe_path().read_text('utf-8-sig'),dict(width=w,height=h,smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        if queries is None:
            queries=motion_queries(page,'saffron')
        old={k:v['after'] for k,v in ledger[mode].items()}
        assert queries.keys()==old.keys() and len(queries)==11416
        selected={k:q for k,q in queries.items() if overlaps(q,old[k]['box'],extents,w,h)}
        tokens={k:json.dumps(q,sort_keys=True,separators=(',',':')) for k,q in selected.items()}
        unique={token:selected[k] for k,token in tokens.items()}
        print(mode,len(old),len(selected),len(unique),flush=True)
        values=measure(page,unique)
        report['modes'][mode]=r=dict(total=len(old),overlap=len(selected),rendered=len(unique),
            masks=[],states=[],colour=0,support=0)
        for k,token in tokens.items():
            a,b=old[k],values[token]
            assert a['box']==b['box'] and a['unobstructed']==b['unobstructed']
            if a['bodyHash']!=b['bodyHash']:
                r['masks'].append(dict(key=k,body=[a['body'],b['body']],alpha=[a['alpha'],b['alpha']]))
            if any(bool(a[v])!=bool(b[v]) for v in ['body','onBody']):
                r['states'].append(k)
            r['colour']+=int(a['colourDeltaHash']!=b['colourDeltaHash'])
            r['support']+=int(a['colourSupportHash']!=b['colourSupportHash'])
        page.close()
        print(mode,len(r['masks']),len(r['states']),r['colour'],flush=True)
        write(output/'motion.json',report)
    assert not any(v['states'] or v['masks'] for v in report['modes'].values())


def colour(browser,url,work,output):
    poses,groups={},{}
    prior={'off':{},'on':{}}
    for stage in ('fixed','native','delayed','team'):
        original=load_gz(BOOK/f'readability/after/saffron-{stage}.json.gz')
        previous,query,classes,_=cases(work/'before','saffron','before',stage)
        assert previous==original['revision'] and classes==original['groups']
        for key,q in query.items():
            name=stage+'/'+key
            groups[name]=classes[key]
            poses[name]=q
            for mode in prior:
                prior[mode][name]=original['rows'][mode][key]
    page,revision=scene(browser,url,WORLD,partial=True)
    page.evaluate(PROBE.replace('![0,14].includes(others.length)','![0,13,14].includes(others.length)'))
    rows=sample(page,poses,[],{})
    page.close()

    def pack(rev,readings):
        return dict(revision=rev,groups=groups,rows=readings,counts=stats(readings,groups))

    report=comparison(pack(previous,prior),pack(revision,rows),False)
    report['chrome']=browser.version
    report['c8']={m:[sum(bool(v[k]['b']) for k in groups if groups[k]=='C8'),
                     sum(bool(v[k]['bodyRGB']) for k in groups if groups[k]=='C8')]
                  for m,v in rows.items()}
    write(output/'colour.json',report)
    print(report['totals'],report['c8'],flush=True)
    assert report['totals']['alphaChanges']==report['totals']['bodyChanges']==0
    assert all(report['c8'][m]==[34,34] for m in prior)
    assert not any(report['totals'][k] for k in ('hidden','bodyHidden','colourHidden','bodyColourHidden'))



SURFACE="""({poses,width,height,smooth})=>{
    const scene=view.scene, r=view.depot;
    const canvas=document.createElement('canvas');
    canvas.width=width;canvas.height=height;
    const ctx=canvas.getContext('2d',{willReadFrequently:true}),images={};
    r.smoothSmallScreens=smooth;r.environmentDetail=1;
    for(const [tag,p] of Object.entries(poses)){
        const camera={...p.pose,id:'field-camera',y:0};
        r.lastView=null;r.stillReady=false;
        ctx.clearRect(0,0,width,height);
        if(!r.draw(ctx,camera,[],camera.yaw,4500,Math.min(width*.77,height*1.25)*p.zoom,
             boardingEyeHeight(camera),[],view.floorAt.heightAt)||r.gl.getError()||
             r.surface.width!==width||r.surface.height!==(smooth?height*2:height))
           throw Error('Unexpected resolution');
        images[tag]=canvas.toDataURL().split(',')[1];
    }
    return images;
}"""


def snapshot(browser,url):
    page=browser.new_page()
    responses=[]
    page.on('response',lambda r:responses.append(r))
    page.goto(url.rstrip('/')+'/health')
    revision=page.evaluate(OPEN.replace('gyumri',WORLD))
    hashes={}
    for r in responses:
        key=urlparse(r.url).path.lstrip('/')
        if key.endswith(('.js','.json','.webp')):
            hashes[key]=sha256(r.body()).hexdigest()
    assert any(k.endswith('/tideprint.js') for k in hashes)
    return page,revision,hashes


def motion_identity(browser,url,work,out):
    # When the source-hosted scene was used to start a long run early, require
    # all fetched game modules, texture files and map files to match the release.
    capture=read(work/'preflight/motion.json')
    assert set(capture['modes'])==set(VIEWS) and all(not r['masks'] and not r['states'] for r in capture['modes'].values())
    requests=read(work/'dev-requests.json')
    page,revision,published=snapshot(browser,url)
    page.close()
    assert requests==published
    capture['publishedRevision']=revision
    capture['identicalFiles']=len(requests)
    capture['pathsAndContentsSha256']=sha256(json.dumps(requests,sort_keys=True).encode()).hexdigest()
    write(out/'motion.json',capture)


def surface(browser,old,new,out):
    poses={tag:pose for world,tag,pose,index in cameras() if world==WORLD}
    results={}
    revisions=[]
    for source in [old,new]:
        page,revision,files=snapshot(browser,source)
        if revisions:
            assert changed.keys()==files.keys()
            diff=[name for name in changed if files[name]!=changed[name]]
        else:
            changed=files
        revisions.append(revision)
        for name,(w,h,smooth) in {**VIEWS,'960-off':(960,540,False)}.items():
            views=page.evaluate(SURFACE,dict(poses=poses,width=w,height=h,smooth=smooth))
            for tag,b64 in views.items():
                raw=base64.b64decode(b64)
                image=np.asarray(Image.open(BytesIO(raw)).convert('RGB'),dtype='int16')
                key=name+'/'+tag
                if len(revisions)==1:
                    results[key]=(sha256(raw).hexdigest(),image)
                else:
                    original,prior=results[key]
                    delta=np.max(np.abs(prior-image),axis=2)
                    assert delta.max()>5
                    results[key]=dict(pixels=int((delta>0).sum()),overFive=int((delta>5).sum()),
                                      peak=int(delta.max()),before=original,after=sha256(raw).hexdigest())
        page.close()
    assert revisions[0]!=revisions[1]
    print('Changed files',diff,flush=True)
    print({k:v['overFive'] for k,v in results.items() if 'lane' in k},flush=True)
    write(out/'surface.json',dict(chrome=browser.version,poses=poses,revisions=revisions,
        filesCompared=len(files),filesChanged=sorted(diff),views=results))



def c8(browser,old,new,work,out):
    _,poses,groups,_=cases(work/'before','saffron','before','fixed')
    roster={k:q for k,q in poses.items() if groups[k]=='C8'}
    assert len(roster)==34
    revisions=[]
    # Only the high resolution, unsmoothed pass. The 360 passes use the original probe.
    probe=PROBE.replace('360','640').replace('204','360').replace('timeMs,255','timeMs,450')
    left={}
    for url in (old,new):
        page,rev=scene(browser,url,WORLD)
        revisions.append(rev)
        page.evaluate(probe)
        keys=list(roster)
        rows={}
        for i in range(0,len(keys),8):
            part=keys[i:i+8]
            a=page.evaluate('xs=>xs.map(measure)',[dict(q=roster[k],smooth=False,snap=False) for k in part])
            rows.update(zip(part,a,strict=True))
        page.close()
        if url==old:
            left=rows
    def alpha(r):
        return [p[:3] for p in r['pixels']]
    assert all(alpha(left[k])==alpha(rows[k]) for k in roster)
    assert revisions[0]!=revisions[1]
    data={k:[rows[k]['b'],rows[k]['n'],left[k]['bodyRGB'],rows[k]['bodyRGB']] for k in roster}
    assert all(bool(v[2])==bool(v[3]) for v in data.values())
    print('C8 640',sum(bool(v[3]) for v in data.values()),min(v[0] for v in data.values()))
    write(out/'c8-640.json',dict(chrome=browser.version,revisions=revisions,alphaIdentical=True,
          columns=['body','equipped','bodyColourBefore','bodyColourAfter'],views=data))


def witness(browser,old,new,out):
    # These samples changed under previous geometry experiments. Replay
    # directly against BOTH served editions without any projection culling.
    earlier=read(ARCHIVE/'edge-pixels.json')['modes']
    test=read(BOOK.parent/'fernspring/edges/saffron-motion.json')['views']['foil']
    report=dict(chrome=browser.version,modes={})
    casts={}
    for mode,(w,h,smooth) in VIEWS.items():
        keys=sorted(set(earlier[mode]['masks'])|{v['key'] for v in test[mode]['changes']})
        editions=[]
        revisions=[]
        for origin in (old,new):
            p=browser.new_page(viewport=dict(width=w,height=h))
            p.route('**/world-renderer.js*',isolate)
            p.goto(origin.rstrip('/')+'/health')
            revisions.append(p.evaluate(OPEN.replace('gyumri',WORLD)))
            p.evaluate(probe_path().read_text('utf-8-sig'),dict(width=w,height=h,smooth=smooth))
            p.evaluate("src=>{window.readBody=(0,eval)(src)}",SAMPLE)
            if origin not in casts:
                casts[origin]=motion_queries(p,'saffron')
            assert all(casts[old][k]==casts[origin][k] for k in keys)
            editions.append(measure(p,{k:casts[origin][k] for k in keys}))
            p.close()
        assert revisions[0]!=revisions[1]
        a,b=editions
        required=['bodyHash','unobstructed','body','alpha','box']
        assert all(all(a[k][f]==b[k][f] for f in required) and bool(a[k]['onBody'])==bool(b[k]['onBody'])
                   for k in keys)
        def seal(d):
            return sha256(json.dumps({k:d[k]['bodyHash'] for k in keys},sort_keys=True).encode()).hexdigest()
        report['modes'][mode]=dict(revisions=revisions,paired=len(keys),before=seal(a),after=seal(b),
            changedColour=sum(a[k]['colourDeltaHash']!=b[k]['colourDeltaHash'] for k in keys),
            changedSupport=sum(a[k]['colourSupportHash']!=b[k]['colourSupportHash'] for k in keys))
        print(mode,len(keys),'paired silhouettes equal',flush=True)
    write(out/'witness.json',report)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('job',choices=['motion','colour','surface','identity','preflight','c8','witness'])
    cli.add_argument('url')
    cli.add_argument('work',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--old',default='http://127.0.0.1:5081')
    args=cli.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        if args.job=='motion':
            movement(browser,args.url,args.output)
        elif args.job=='identity':
            motion_identity(browser,args.url,args.work,args.output)
        elif args.job=='preflight':
            page,_,files=snapshot(browser,args.url)
            write(args.work/'dev-requests.json',files)
            page.close()
            movement(browser,args.url,args.work/'preflight')
        elif args.job=='witness':
            witness(browser,args.old,args.url,args.output)
        elif args.job=='c8':
            c8(browser,args.old,args.url,args.work,args.output)
        elif args.job=='colour':
            colour(browser,args.url,args.work,args.output)
        else:
            surface(browser,args.old,args.url,args.output)


if __name__=='__main__':
    main()
