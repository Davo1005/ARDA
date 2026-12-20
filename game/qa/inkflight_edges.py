"""Replay of the isolated Coil Market counter omission and the two full releases."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from gatefoil_views import ART, CANVAS, LOAD, OPEN, VIEWS, WORLD, cameras
from gatefoil_checks_rays import COIL, capture, replay, source
from gatefoil_screen import TIME, LOAD_800, paired, write
from nightferry_edges_cost import SHADOW
from threadwell_counter import boxes, install

OUT=Path('game/verification/arda-worlds/inkflight/edges')
WORK=Path('.local-check/inkflight-art')
PACKAGE=Path('.local-check/leafpress-live')
BASE='http://127.0.0.1:5081'
CASES=('full','copy','trim')
GPU="""()=>{
    const gl=view.depot.gl, info=gl.getExtension('WEBGL_debug_renderer_info');
    const v=i=>gl.getParameter(i);
    return {vendor:info&&v(info.UNMASKED_VENDOR_WEBGL),
      device:info&&v(info.UNMASKED_RENDERER_WEBGL),renderer:v(gl.RENDERER),
      version:v(gl.VERSION),samples:v(gl.SAMPLES)};
}"""
COUNT="""()=>view.scene.meshes.find(m=>m.id==='shutterfin-counter')
               .faces.reduce((n,f)=>n+f.indices.length-2,0)"""


def open_scene(browser,url,kind,plan,timed=False):
    ctx=browser.new_context()
    if kind in ('copy','trim'):
        install(ctx,plan if kind=='trim' else dict(plan,hidden={}))
    p=ctx.new_page()
    p.goto(url.rstrip('/')+'/health')
    p.evaluate(OPEN)
    revision=p.evaluate(LOAD_800 if timed else LOAD,WORLD)
    details=dict(revision=revision,device=p.evaluate(GPU),shadow=p.evaluate(SHADOW),
                 triangles=p.evaluate(COUNT))
    assert details['triangles']==plan['triangles']-(14 if kind=='trim' else 0)
    return p,details


def photo(url,case,out=OUT):
    plan=boxes(PACKAGE)
    assert len(plan['hidden'])==7
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p,data=open_scene(browser,url,case,plan)
        print(case,data,flush=True)
        poses=cameras()
        for engine,draw in [('webgl',ART),('canvas',CANVAS)]:
            data[engine]={name:hashlib.sha256(blob.encode()).hexdigest()
                          for name,blob in p.evaluate(draw,poses).items()}
        print(case,'pictures',len(poses)*2,flush=True)
        if case!='copy':
            _,traces=source()
            hits={k:t['native'] for k,t in traces.items() if t['group'] in ('direct','gapOffset')}
            corners={k:t['native'] for k,t in traces.items() if t['group']=='counter'}
            assert len(hits)==508 and len(corners)==72
            contacts=replay(p.context,url,data['revision'],hits,[])
            data.update(hits=len(hits),contacts=contacts)
            assert not contacts
            sets=dict(rows=corners,maps={COIL:data['revision']})
            rows=capture(p.context,sets,url,COIL,'body')
            data['counter']={k:r['visible'] for k,r in rows.items()}
            assert len(data['counter'])==72
            print(case,{k:v for k,v in data['counter'].items() if any(v)},flush=True)
        out.mkdir(exist_ok=True,parents=True)
        write(out/(case+'.json'),data)


def profile(url=BASE,out=OUT,blocks=18):
    plan=boxes(PACKAGE)
    assert len(plan['hidden'])==7
    out.mkdir(parents=True,exist_ok=True)
    samples=[]
    passes=[]
    with sync_playwright() as pw:
        for reverse in (False,True):
            with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                pages={}
                info={}
                for key in CASES[::-1] if reverse else CASES:
                    pages[key],info[key]=open_scene(browser,url,key,plan,True)
                assert len({row['revision'] for row in info.values()})==1
                assert info['copy']==info['full']
                passes.append(info)
                print('Prepared',reverse,info['full']['device'],flush=True)
                for tag in ('soba','bench','watch','rim'):
                    x,z,yaw=VIEWS[tag]
                    args=dict(pose=dict(x=x,y=0,z=z,yaw=yaw),tier=1,zoom=1,swing=False)
                    for p in pages.values():
                        p.evaluate(TIME,dict(args,first=-8,count=8))
                    for i in range(blocks):
                        j=i%3
                        order=CASES[j:]+CASES[:j]
                        if (i%6>=3)!=reverse:
                            order=order[::-1]
                        values={k:pages[k].evaluate(TIME,dict(args,first=i*6,count=6)) for k in order}
                        samples.append(dict(view=tag,reverse=reverse,first=i*6,values=values))
                    print('Complete',reverse,tag,flush=True)
                chrome=browser.version
    def report(rows):
        return {v:paired([dict(before=r['values']['full'],after=r['values'][v]) for r in rows])
                for v in ('copy','trim')}
    stats={tag:report([s for s in samples if s['view']==tag]) for tag in ('soba','bench','watch','rim')}
    stats.update(overall=report(samples),orders=[report([s for s in samples if s['reverse']==o])
                                                for o in (False,True)])
    (out/'samples.json.gz').write_bytes(gzip.compress(json.dumps(samples).encode(),mtime=0))
    write(out/'timing.json',dict(source=plan,browser=chrome,passes=passes,stats=stats,size=[800,450]))
    print(stats['overall'],flush=True)


def motion(url,case,out=OUT):
    import math
    import brassline_edges as b
    plan=boxes(PACKAGE)
    base=b.read(out/'full.json')
    gaps={k:v for k,v in base['counter'].items() if any(v)}
    assert len(gaps)==5
    _,traces=source()
    controls={k:t for k,t in traces.items() if t['group']=='gapOffset'}
    assert len(controls)==108
    poses={}
    # Slide through each archived camera in world X. Keep the subject still and
    # turn to track it again at each step. The offset shots retain native yaw.
    for k in gaps:
        for i in range(-3,4):
            cfg=b.configure(k,traces[k]['native'])
            observer=cfg['camera']
            target=cfg['targets'][0]
            observer['x']+=i*.05
            observer['yaw']=math.atan2(target['x']-observer['x'],target['z']-observer['z'])
            poses[k+'@'+str(50*i)]=cfg
    for k,t in controls.items():
        poses[k]=b.configure(k,t['native'])
    records={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        ctx=browser.new_context()
        if case!='full' and case!='after':
            install(ctx,plan if case=='trim' else dict(plan,hidden={}))
        for part in ('body','equipped'):
            page=ctx.new_page()
            if part=='body':
                page.route('**/loadout-model.js*',lambda r:b.hook(r,'body'))
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(b.OPEN)
            points=sorted({(p['x'],p['z']) for cfg in poses.values()
                           for p in (cfg['camera'],cfg['targets'][0])})
            meta=page.evaluate(b.SETUP.replace('montreal',COIL),points)
            assert meta['revision']==b.read(out/(case+'.json'))['revision']
            page.evaluate(b.SOFTWARE.replace('montreal',COIL))
            page.evaluate('()=>{window.glProbe='+b.ACTOR.replace('[1,.5,0]','[1]').replace(
                '[false,true]','[false]')+'}')
            # Preserve depth through actor submission. A parallel software replay compares
            # dynamic vs static depth at every pixel and hashes the full occupancy bitmap.
            records[part]=page.evaluate("""async args=>{
              const records={};
              for(const [k,cfg] of Object.entries(args)){
                const [gl]=(await glProbe(cfg)).samples, [sw]=await frostActor(cfg);
                records[k]=[gl.visible,sw.visible,gl.visibleHash,sw.sha256];
              }
              return records;
            }""",poses)
            page.close()
            print(case,part,len(records[part]),flush=True)
    for k,v in gaps.items():
        assert records['body'][k+'@0'][:2]==v
    assert all(min(records['body'][k][:2])>0 for k in controls)
    (out/(case+'-motion.json.gz')).write_bytes(gzip.compress(json.dumps(records).encode(),mtime=0))


def shade(url,case,out=OUT):
    import base64
    from nutfall_slot import GEOMETRY
    from brassline_edges import read
    plan=boxes(PACKAGE)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p,data=open_scene(browser,url,case,plan)
        assert data['revision']==read(out/(case+'.json'))['revision']
        data.update(p.evaluate(GEOMETRY+"""
          const frame=sectors.filter(t=>t.id==='shutterfin-counter');
          const xmax=Math.max(...frame.map(t=>t.x1));
          const b=view.layout.blocks.find(b=>b.x===48.75&&b.z===-7&&b.w===6.05);
          if(!b)throw Error('Missing counter');
          const counts={};
          for(const t of sectors)counts[t.id]=(counts[t.id]||0)+1;
          return {opaque:sectors.length,meshCounts:counts,
            submitted:view.depot.count/3,extent:view.depot.sunlight.extent,
            light:view.depot.sunlight.light,counterX:b.x+b.w/2,xmax};
        }"""))
        assert abs(data['counterX']-data['xmax']-.31)<1e-6
        capture_bytes=SHADOW.split(' const digest=')[0]+"""
          let out='';
          for(let i=0;i<pixels.length;i+=16384)
              out+=String.fromCharCode(...pixels.subarray(i,i+16384));
          return btoa(out);
        }"""
        blob=base64.b64decode(p.evaluate(capture_bytes))
        assert hashlib.sha256(blob).hexdigest()==data['shadow']
        WORK.mkdir(exist_ok=True,parents=True)
        (WORK/(case+'.rgba')).write_bytes(blob)
        write(WORK/(case+'-mesh.json'),data)
        print(case,'opaque',data['opaque'],'submitted',data['submitted'],
              'east',data['xmax'],'shadow',data['shadow'][:12],flush=True)


def seal(out=OUT):
    from brassline_edges import ARCHIVE,read
    report=read(out/'timing.json')
    history=read(ARCHIVE/'threadwell/counter.json')
    assert history['source']==report['source']['source']
    series=json.loads(gzip.decompress((out/'samples.json.gz').read_bytes()))
    assert len(series)==144
    def against_copy(pairs):
        return paired([dict(before=s['values']['copy'],after=s['values']['trim']) for s in pairs])
    comparison=dict(all=against_copy(series),
                    orders=[against_copy([s for s in series if s['reverse']==rev]) for rev in (False,True)])
    photos={c:read(out/(c+'.json')) for c in (*CASES,'after')}
    whole=photos['full']
    historical={engine:sum(whole[engine][k]==v for k,v in rows.items())
                for engine,rows in history['runs']['full']['photos'].items()}
    assert history['runs']['full']['windows']=={k:v for k,v in whole['counter'].items() if any(v)}
    assert all(whole[k]==v for k,v in photos['copy'].items())
    assert all(whole[k]==v for k,v in photos['trim'].items() if k!='triangles')
    assert whole['revision']!=photos['after']['revision']
    assert photos['after']['counter']==whole['counter']
    assert photos['after']['triangles']==whole['triangles']
    assert len([v for v in whole['counter'].values() if any(v)])==5
    assert all(v['triangles']==photos[k]['triangles'] and v['shadow']==photos[k]['shadow'] and
               v['device']==whole['device'] for r in report['passes'] for k,v in r.items())
    details={k:read(WORK/(k+'-mesh.json')) for k in (*CASES,'after')}
    for k,scene in details.items():
        assert scene['shadow']==photos[k]['shadow']
        assert scene['extent']==details['full']['extent'] and scene['light']==details['full']['light']
    blocks={name:row.pop('meshCounts') for name,row in details.items()}
    edges={}
    for name,rows in blocks.items():
        baseline=blocks['full']
        delta={k:rows.get(k,0)-baseline.get(k,0) for k in sorted(set(rows)|set(baseline))
               if rows.get(k,0)!=baseline.get(k,0)}
        print(name,'mesh delta',delta)
        details[name]['changedTriangles']=delta
        details[name]['staticBufferTriangles']=details[name].pop('submitted')
        src=(WORK/'full.rgba').read_bytes()
        dst=(WORK/(name+'.rgba')).read_bytes()
        assert len(src)==len(dst)==512*512*4
        changed=[i//4 for i in range(0,len(src),4) if src[i:i+4]!=dst[i:i+4]]
        details[name]['changedShadowTexels']=len(changed)
        if changed:
            x=[i%512 for i in changed]
            y=[i//512 for i in changed]
            details[name]['texelExtentXY']=[min(x),min(y),max(x),max(y)]
    assert details['trim']['changedTriangles']=={'shutterfin-counter':-14}
    assert details['after']['changedTriangles']=={'tokyo-district-interior-print-workshop':893}
    assert not details['copy']['changedTriangles']
    assert all(s['changedShadowTexels']==0 for s in details.values())
    masks={k:json.loads(gzip.decompress((out/(k+'-motion.json.gz')).read_bytes()))
           for k in (*CASES,'after')}
    for name,items in masks.items():
        for part,table in items.items():
            edges[name+'/'+part]={k:v[:2] for k,v in table.items() if '@' in k}
            assert len(edges[name+'/'+part])==35 and len(table)==143
            assert all(row==masks['full'][part][k] for k,row in table.items())
    delta={m:[k for k,x in whole[m].items() if photos['after'][m][k]!=x]
           for m in ('webgl','canvas')}
    assert not any(delta.values())
    write(out/'comparison.json',dict(scene=details,publicationPhotoChanges=delta,
          threadwellMatches=historical,trimVsCopy=comparison,
          movements=edges,offsetsMm=list(range(-150,151,50)),acceptedOffsets=108))
    print('Changed pictures',delta,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('step',choices=['trials','profile','motion','publication','seal'])
    parser.add_argument('--old',default=BASE)
    parser.add_argument('--new',default='http://127.0.0.1:7200')
    parser.add_argument('--baseline',type=Path,default=PACKAGE)
    parser.add_argument('--out',type=Path,default=OUT)
    args=parser.parse_args()
    PACKAGE=args.baseline
    if args.step=='trials':
        for variant in CASES:
            photo(args.old,variant,args.out)
    if args.step=='profile':
        profile(args.old,args.out)
    if args.step=='motion':
        for variant in CASES:
            shade(args.old,variant,args.out)
            motion(args.old,variant,args.out)
    if args.step=='publication':
        photo(args.new,'after',args.out)
        shade(args.new,'after',args.out)
        motion(args.new,'after',args.out)
    if args.step in ('publication','seal'):
        seal(args.out)
