"""Salt Archive broadside controls. No runtime files are modified."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

from nightferry_edges_cost import SHADOW, OPEN, TIME, LOAD_800, paired
from nightferry_views import ART,CANVAS,LOAD,SCENE,WORLD,VIEWS,cameras,save
import wickflash_edges as w
from wickflash_edges import b,compare

WORK=Path('.local-check/leafpress-art')
MODULE='**/worlds/salt-archive/nightferry.js*'
PAPER="""  p.rect(night,0,0,0,1980,1200);
  p.rect(sun,0,0,1,1934,1158);
  p.rect(sky,0,0,2,1918,1142);"""
RIMS="""  // Each border runs 48 mm under the next sheet. Preserve the original
  // four outer edges and every original depth, including the pinheads.
  function border(mat,d,x,y,u,v){
    const a=[[-x,-y],[x,-y],[x,y],[-x,y]];
    const b=[[-u,-v],[u,-v],[u,v],[-u,v]];
    for(let i=0;i<4;i++){
      const j=(i+1)%4;
      shape(mat,d,a[i],a[j],b[j],b[i]);
    }
  }
  border(night,0,990,600,919,531);
  border(sun,1,967,579,911,523);
  p.rect(sky,0,0,2,1918,1142);"""
FRONT='\n'.join(reversed(PAPER.splitlines()))
VERSIONS={'copy':PAPER,'rims':RIMS,'front':FRONT}


def intercept(page,key):
    if key in ('full','release'):
        return
    def apply(route):
        response=route.fetch()
        source=response.text()
        assert source.count(PAPER)==1
        route.fulfill(response=response,body=source.replace(PAPER,VERSIONS[key]))
    page.route(MODULE,apply)


def context(browser,url,key,timed=False):
    page=browser.new_page()
    intercept(page,key)
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD_800 if timed else LOAD,WORLD)
    scene=page.evaluate(SCENE,True)
    scene.update(shadow=page.evaluate(SHADOW),revision=revision)
    return page,scene


def preview(url,root,groups):
    root.mkdir(exist_ok=True,parents=True)
    report={}
    cases=cameras()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in groups:
            p,meta=context(browser,url,key)
            print(key,'shadow',meta['shadow'][:12],meta['added'],flush=True)
            for engine,raster in (('webgl',ART),('canvas',CANVAS)):
                path=root/key/engine
                path.mkdir(exist_ok=True,parents=True)
                out=meta[engine]={}
                for name,png in p.evaluate(raster,cases).items():
                    row=out[name]={}
                    save(path,name,png,row)
                    orig=root/'full'/engine/(name+'.webp')
                    row.update(compare(orig,path/orig.name))
                delta={n:r['pixels'] for n,r in out.items() if r['pixels']}
                print(key,engine,len(out),len(delta),'changed',list(delta.items())[:7],flush=True)
            p.close()
            report[key]=meta
            b.write(root/(key+'.json'),meta)
    return report


def experiment(url,out):
    out.mkdir(exist_ok=True,parents=True)
    samples=[]
    info={}
    variants=('full','copy','rims','front')
    with sync_playwright() as pw:
        for reverse in (False,True):
            with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                pages={}
                for m in reversed(variants) if reverse else variants:
                    pages[m],geo=context(browser,url,m,True)
                    assert info.setdefault(m,geo)==geo
                assert len({g['digest'] for g in info.values()})==1
                print('Setup complete',reverse,flush=True)
                for name in ('voyage','shore'):
                    x,z,yaw=VIEWS[name]
                    for zoom in (1,2):
                        args=dict(pose=dict(x=x,y=0,z=z,yaw=yaw),zoom=zoom,tier=1,swing=False)
                        for p in pages.values():
                            p.evaluate(TIME,dict(args,first=-6,count=6))
                        for i in range(8):
                            j=i%4
                            order=variants[j:]+variants[:j]
                            if (i>=4)!=reverse:
                                order=order[::-1]
                            row={m:pages[m].evaluate(TIME,dict(args,first=i*6,count=6)) for m in order}
                            samples.append(dict(view=name,zoom=zoom,reverse=reverse,first=i*6,samples=row))
                ver=browser.version
                print('Complete',reverse,flush=True)
    def report(subset):
        return {k:paired([dict(before=r['samples']['full'],after=r['samples'][k]) for r in subset])
                for k in variants[1:]}
    stats={f'{v}-{z}x':report([r for r in samples if r['view']==v and r['zoom']==z])
           for v in ('voyage','shore') for z in (1,2)}
    stats['overall']=report(samples)
    stats['repeat']=[report([r for r in samples if r['reverse']==flag]) for flag in (False,True)]
    (out/'samples.json.gz').write_bytes(gzip.compress(json.dumps(samples).encode(),mtime=0))
    b.write(out/'timing.json',dict(browser=ver,geometry=info,stats=stats,size=[800,450],tier=1,
                                   views={k:VIEWS[k] for k in ('voyage','shore')}))
    for name,row in stats.items():
        if name!='repeat':
            print(name,{k:v['pairedBlockMedianDelta'] for k,v in row.items()})
    for row in stats['repeat']:
        print('repeat',{k:v['pairedBlockMedianDelta'] for k,v in row.items()})


def replay(url,output,version,package):
    # Both pages consume the same native shot snapshots in the same order.
    import nightferry_edges as n
    path=WORK/('released' if version=='release' else 'rooms')
    if package:
        n.native(package,path)
    archived=b.read(b.ARCHIVE/'nightferry/edges/matches.json')
    class Routed:
        def new_page(self,**options):
            page=browser.new_page(**options)
            intercept(page,version)
            return page
    results={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for loc in (path,path/'crossing'):
            room=b.read(loc/'after'/'room.json')
            plans=b.read(loc/'after'/'trials.json')
            p,revision=n.page_for(Routed(),url)
            motion=w.movement(p)['salt']
            for tag,q in plans.items():
                state=room['output'][tag]
                assert revision==state['mapRevision']
                if version!='release':
                    assert revision==archived['after']['revision']
                gait=dict(motion[str(q['tick'])])
                if 'cross' in q:
                    gait.update(p.evaluate(w.MOTION,state['path'])['6'])
                for mode in w.MODES:
                    args=dict(q=q,state=state,gpu=mode=='webgl',updated=True,gait=gait)
                    data=p.evaluate(w.DRAW,args)
                    name=w.photo_name(q,tag,mode)
                    target=WORK/'shots'/version
                    target.mkdir(exist_ok=True,parents=True)
                    save(target,name[:-5],data['png'],results.setdefault(name,{}))
                    row=results[name]
                    expected=archived['shots'][name]
                    row.update(ring=data['ring']['pixels'],marker=data['marker']['pixels'])
                    row['same']=row['sha256']==expected['afterSha256']
                    assert row['ring']==expected['ringPixels'] and row['marker']==expected['hudPixels']
            p.close()
        print(version,'matched shots',sum(r['same'] for r in results.values()),flush=True)
        actors=n.controls(Routed(),url,path)
    before=archived['after']['actors']
    differences={k:v for k,v in actors.items() if v!=before[k]}
    print(version,'actor differences',len(differences),flush=True)
    b.write(output/(version+'-controls.json'),dict(revision=revision,shots=results,actors=actors,snapshots=snapshots(path),
                                                  changedActors=list(differences)))


ORIGINAL='6f6b006bc7e3b5c1a24eab8eaf74694693523ce00af8851102b5802c335e1f4a'
RELEASE='c59b12111795fd2d67732f6bd7dc890d5b2e0a8f3f907dc499dc1b10d1bfef94'


def source(url,expected):
    with urlopen(url.rstrip('/')+'/assets/worlds/salt-archive/nightferry.js') as response:
        data=response.read()
    assert hashlib.sha256(data).hexdigest()==expected
    return data


def snapshots(folder):
    result={}
    for src in (folder,folder/'crossing'):
        doc=b.read(src/'after'/'room.json')
        for tag in b.read(src/'after'/'trials.json'):
            s=doc['output'][tag]
            result[tag]=hashlib.sha256(json.dumps([s['prior'],s['now']],sort_keys=True,
                                                   separators=(',',':')).encode()).hexdigest()
    return result


def summary(url,candidate,out):
    original=source(url,ORIGINAL)
    released=source(candidate,RELEASE)
    assert original.replace(PAPER.encode(),FRONT.encode())==released
    integrity={'full':ORIGINAL,'release':RELEASE}
    for key,v in VERSIONS.items():
        integrity[key]=hashlib.sha256(original.replace(PAPER.encode(),v.encode())).hexdigest()
    runs={}
    signatures={}
    for key in ('full','copy','front','rims','release'):
        row=b.read(WORK/(key+'.json'))
        check=runs[key]={}
        for engine in ('webgl','canvas'):
            photos=row.pop(engine)
            assert photos.keys()==cameras().keys()
            changed={name:info for name,info in photos.items() if info['pixels']}
            if key!='rims':
                assert not changed,(key,changed)
            sigs={name:info['sha256'] for name,info in photos.items()}
            if key=='full':
                signatures[engine]=sigs
                album=b.ARCHIVE/'nightferry/views/after'/engine
                for name,expected in sigs.items():
                    assert hashlib.sha256((album/(name+'.webp')).read_bytes()).hexdigest()==expected
            check[engine]=dict(views=len(photos),different=changed,
                              sameHashes=sum(sigs[name]==digest for name,digest in signatures[engine].items()))
        check.update(row)
        for item in ('sunlight','digest','retained','shadow'):
            assert runs['full'][item]==check[item]
        if key!='rims':
            assert runs['full']['added']==check['added']
    assert runs['full']['revision']!=runs['release']['revision']
    first=snapshots(WORK/'rooms')
    assert first==snapshots(WORK/'released') and len(first)==16
    old=b.read(out/'front-controls.json')
    new=b.read(out/'release-controls.json')
    assert old['revision']==runs['full']['revision'] and new['revision']==runs['release']['revision']
    assert first==old['snapshots']==new['snapshots']
    assert old['shots']==new['shots'] and len(new['shots'])==32
    assert all(test['same'] for test in new['shots'].values())
    assert old['actors']==new['actors'] and not new['changedActors']
    assert sum(len(row) for row in new['actors'].values())==40
    b.write(out/'pictures.json',dict(sources=integrity,cases=cameras(),webpHashes=signatures,
                                    tests=runs,sameRoomPairs=len(first),sameShots=len(new['shots'])))
    print('Passed all four matched builds. Rims excluded.',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('step',choices=['timing','trials','publication','summary'])
    parser.add_argument('--old',default='http://127.0.0.1:5081')
    parser.add_argument('--new',default='http://127.0.0.1:7199')
    parser.add_argument('--baseline',type=Path,default=Path('.local-check/nightferry-live'))
    parser.add_argument('--package',type=Path,default=Path('.local-check/leafpress-live'))
    parser.add_argument('--out',type=Path,default=b.ARCHIVE/'leafpress/edges')
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    source(args.old,ORIGINAL)
    if args.step=='timing':
        experiment(args.old,args.out)
    elif args.step=='trials':
        preview(args.old,WORK,['full','copy','rims','front'])
        replay(args.old,args.out,'front',args.baseline)
    else:
        if args.step=='publication':
            source(args.new,RELEASE)
            replay(args.new,args.out,'release',args.package)
            preview(args.new,WORK,['release'])
        summary(args.old,args.new,args.out)
