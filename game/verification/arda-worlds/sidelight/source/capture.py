import argparse,base64,gzip,hashlib,json,struct,sys,time
from pathlib import Path
from playwright.sync_api import sync_playwright

MODES={'360-off':(360,204,False),'360-on':(360,204,True),'800-off':(800,450,False)}
RUN="""async()=>{const {ArenaView}=await import('/arena.js'); const {eyeHeight}=await import('/movement-stance.js');const c=document.createElement('canvas');c.style.cssText='display:block';document.body.replaceChildren(c);window.view=new ArenaView(c);window.boardingEyeHeight=eyeHeight;const a=await(await fetch('/api/arena?world=yerevan')).json();await view.setArena(a);if(!view.depot?.gl || a.world!=='yerevan')throw Error('missing Rosevault WebGL');return a.mapRevision;}"""
actor_fields=('id','team','modelId','x','y','z','yaw','crouching','grounded','sprinting','spawnSequence','activeSlot','walkPhase','walkAmount','wallContactSequence','pulseSequence','catalogUsePulse')
def actor(a):return {k:a.get(k,0)for k in actor_fields}
def case(d):
    inputs={};alias={};start={};centre={}
    for f in d['frames']:
        assert f['hit']==f['shot']['recipient'] and f['shot']['accepted']and f['shot']['yaw']==f['camera']['yaw']
        key=(f['side'],f['posture']);t=f['tick'];camera=actor(f['camera'])
        if t==0:start[key]=actor(next(a for a in f['renderActors']if a['id']=='c1'))
        for label,field in [('live','renderActors'),('native','actors'),('held-c1','renderActors'),('omit-c1','renderActors')]:
            crew=[actor(a)for a in f[field]if a['id']!=camera['id']]
            if label=='held-c1':crew=[start[key]if v['id']=='c1'else v for v in crew]
            if label=='omit-c1':crew=[v for v in crew if v['id']!='c1']
            payload=dict(timeMs=f['timeMs'],camera=camera,actors=crew)
            sig=json.dumps(payload,separators=(',',':'))
            ident=f"{f['side']}/{f['posture']}/{label}/{t}"
            if sig not in inputs:inputs[sig]=(ident,payload)
            alias[ident]=inputs[sig][0]
            if label=='live':centre[ident]=next(a['x']for a in crew if a['id']=='c1')
    return list(inputs.values()),alias
def pack(tokens):
    return hashlib.sha256(struct.pack('<'+'I'*len(tokens),*tokens)).hexdigest()
def write(p,d):p.write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n','utf8')
def main():
    if len(sys.argv)==5 and sys.argv[4]=='800-on':
        print('800-on omitted: 800px exceeds the 480px sampling threshold.',flush=True);return
    ap=argparse.ArgumentParser()
    ap.add_argument('url');ap.add_argument('frames',type=Path);ap.add_argument('out',type=Path);ap.add_argument('mode',choices=MODES);ap.add_argument('--photos',type=Path)
    args=ap.parse_args();payload=args.frames.read_bytes();payload=gzip.decompress(payload)if args.frames.suffix=='.gz' else payload;q=json.loads(payload); inputs,alias=case(q);m=args.mode;width,h,smooth=MODES[m];args.out.mkdir(parents=True,exist_ok=True)
    report={}; png_plan={}if args.photos is None else json.loads(args.photos.read_bytes())
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows']) as br:
        p=br.new_page(viewport={'width':width,'height':h});p.goto(args.url.rstrip('/')+'/health');rev=p.evaluate(RUN);assert rev==q['revision']
        p.evaluate(Path(__file__).with_name('probe.js').read_text(encoding='utf-8-sig'),dict(width=width,height=h,smooth=smooth))
        if png_plan:
            byid=dict(inputs);images={}
            for filename,ident in png_plan.items():
                r=p.evaluate('q=>stepSample(q,true)',byid[alias[ident]])
                (args.out/(filename+'.png')).write_bytes(base64.b64decode(r['image']))
                images[filename]=dict(ident=ident,box=r['box'],alpha=r['v'],rgb=r['rgb'])
            write(args.out/(m+'-photos.json'),images)
            return
        for i in range(0,len(inputs),8):
            if i%32==0:write(args.out/(m+'-progress.json'),dict(done=i,total=len(inputs),at=time.time()))
            if i and i % 176 == 0: print(m, i, 'of', len(inputs), flush=True)
            batch=inputs[i:i+8]
            res=p.evaluate('arr=>arr.map(q=>stepSample(q))',[v for _,v in batch])
            for (ident,_),r in zip(batch,res):
                assert r['c']>0
                report[ident]=[len(r['v']),r['alpha'],r['peak'],r['colorPixels'],r['onBody'],r['peakRGB'],r['totalRGB'],r['c'],pack(r['v']),pack(r['rgb'])]
        result=dict(revision=rev,nativeSourceSha256=hashlib.sha256(payload).hexdigest(),mode=m,
          frameRateHz=q['frameRateHz'],renderedUnique=len(inputs),fields=['bodyPixels','summedAlpha','peakAlpha','naturalRgbChangedPixels','naturalRgbChangesOnBody','peakRgbDelta','summedRgbDelta','unobstructedBodyPixels','bodyAlphaSha256','naturalRgbDeltaSha256'],
          rows={k:report[ref]for k,ref in alias.items()})
        write(args.out/(m+'.json'),result)
        print(m,rev[:8],len(report),len(alias),[min((t for t in range(q['lastTick']+1)if result['rows'][f'{side}/SS/live/{t}'][0]),default=None)for side in ['left','right']],flush=True)
if __name__=='__main__':main()
