"""Underleaf. Match active 16-seat Rain Gardens snapshots to native hit and motion samples."""
import argparse
import base64
import gzip
import io
import json
import shutil
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from afterrain_visibility import isolate
from drawell_sight import digest
from frontline_render_check import OPEN, write
from prismline_art import LOAD

WORLD = 'rain-gardens'
ROUTES = {'a7': ('c6', 'SC', '101'), 'c6': ('a7', 'CS', 'mirror')}
STEPS = ('forward', 'back')
POLICIES = ('native', 'blend')
SIZES = {360: 204, 800: 450}
TICKS = range(23)

# Static tracking samples, no muzzle or hit effects. Keep a natural equipped
# frame first. For masks, clear only colour after world and peer depth.
PROBE = """([w,h])=>{
  const {canvas,depot:r}=view,gl=r.gl,rig=r.mechanics;
  const draw=rig.draw,held=view.heldDevice.draw;
  const copy=document.createElement('canvas');
  copy.width=w;copy.height=h;
  const reader=copy.getContext('2d',{willReadFrequently:true});
  reader.globalCompositeOperation='copy';
  canvas.style.cssText='width:'+w+'px;height:'+h+'px;display:block';
  const rgba=new Uint8Array(w*h*4);
  function frame(q,remove=false,bare=false,noLocal=false){
    window.omitProp=bare?q.target:null;
    const {camera,actors,target,timeMs}=q;
    view.movement.reset();view.heldDevice.observe(null,timeMs);
    view.heldDevice.draw=noLocal?()=>{}:held;
    r.lastView=null;
    view.render(camera,remove?actors.filter(a=>a.id!==target):actors,
                camera.yaw,timeMs,true,[],[],[],null);
    if(canvas.width!==w || canvas.height!==h || gl.getError() ||
       view.software || r.surface.width!==w || r.surface.height!==h)
      throw Error('Unexpected raster');
  }
  function pixels(q,...args){
    frame(q,...args);
    reader.drawImage(canvas,0,0);
    return reader.getImageData(0,0,w,h).data;
  }
  function alpha(q,bare){
    let mask;
    rig.draw=function(p,peers,t,hf){
      draw.call(this,p,peers.filter(a=>a.id!==q.target),t,hf);
      gl.clear(gl.COLOR_BUFFER_BIT);
      draw.call(this,p,peers.filter(a=>a.id===q.target),t,hf);
      gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,rgba);
      mask=[];
      for(let i=3;i<rgba.length;i+=4)if(rgba[i]){
        const at=i>>2;
        mask.push((h-1-Math.floor(at/w))*w+at%w);
      }
      return mask.sort((a,b)=>a-b);
    };
    try{frame(q,false,bare)}finally{rig.draw=draw}
    return mask;
  }
  function changed(a,b){
    let n=0;
    for(let i=0;i<a.length;i+=4)n+=a[i]!==b[i]||a[i+1]!==b[i+1]||a[i+2]!==b[i+2];
    return n;
  }
  function supported(mask,a,b){
    const strong=[],dots=[];
    for(const p of mask){
      const i=p*4,d=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]));
      if(d>0)dots.push(p);
      if(d>=32)strong.push(p);
    }
    const points=new Set(strong);
    const square=strong.some(p=>p%w!==w-1&&points.has(p+1)&&points.has(p+w)&&points.has(p+w+1));
    return {strong,dots,square};
  }
  window.underleaf=async (q,probe)=>{
    try{
      const clean=pixels(q);
      const digest=await crypto.subtle.digest('SHA-256',clean);
      const result={rgba:Array.from(new Uint8Array(digest),i=>i.toString(16).padStart(2,'0')).join('')};
      if(!probe)return result;
      if(w===360)result.png=canvas.toDataURL('image/png').split(',')[1];
      const minus=pixels(q,true),plain=pixels(q,false,true);
      const body=alpha(q,true),full=alpha(q,false);
      const a=supported(body,plain,minus),b=supported(full,clean,minus);
      const localOff=pixels(q,false,false,true),localMinus=pixels(q,true,false,true);
      Object.assign(result,{
        body:body.length,full:full.length,bodyRgb:changed(plain,minus),rgb:changed(clean,minus),
        onBody:a.dots.length,onFull:b.dots.length,strong:a.strong.length,square:a.square,
        local:changed(clean,localOff),unheldRgb:changed(localOff,localMinus)
      });
      if(result.rgb&&!full.length){
        window.omitBoot=q.target;
        result.noBootRgb=changed(pixels(q),minus);
        window.omitBoot=null;
      }
      if(w===360)Object.assign(result,{bodyMask:body,fullMask:full,strongMask:a.strong});
      return result;
    }finally{view.heldDevice.draw=held;window.omitProp=null;rig.draw=draw;window.omitBoot=null}
  };
}"""


def questions(ledger):
    for seat,(target,stance,aim) in ROUTES.items():
        for step in STEPS:
            for tick in TICKS:
                source=f'{seat}>{target}/fitter/{stance}/both/{step}/{aim}/{tick}'
                entry=ledger['poses'][source]
                label=ledger['labels'][source]
                assert entry['camera']['id']==seat and entry['target']==target
                assert len(entry['actors'])==15 and entry['presented']['id']==target
                assert all(p['activeSlot']==19 and p['modelId']=='fitter' for p in [entry['camera'],*entry['actors']])
                for policy in POLICIES:
                    query=dict(entry)
                    presented=query.pop('presented')
                    if policy=='blend':
                        query['actors']=[presented if p['id']==target else p for p in query['actors']]
                    key=f'{seat}-{step}-{policy}-{tick}'
                    row=dict(seat=seat,step=step,policy=policy,target=target,tick=tick,aim=label['aim'],stance=stance,
                             lagMm=label['lagMm'] if policy=='blend' else 0,
                             victim=label['victim'],pulse=label['pulse'],gapMm=label['gapMm'],
                             offsetMm=label['offsetMm'],modes={})
                    yield key,row,query


def load_ledger(nav,era):
    path=nav/era/'poses.json'
    if path.exists():
        return json.loads(path.read_bytes())
    # Room verification retains one common track after matching the two native feeds.
    sources=json.loads((nav/'comparison.json').read_bytes())['publications']
    raw=gzip.decompress((nav/'poses.json.gz').read_bytes())
    assert digest(raw)==sources[1]['posesSha256']
    return dict(json.loads(raw),revision=sources[0 if era=='before' else 1]['revision'])


def allow_omissions(route):
    # Reuse Drawell's body-only method. In shadow-only candidates, hide the
    # same player's boot projections as a separate colour control.
    class WithBoot:
        def fetch(self):
            return route.fetch()

        def fulfill(self,response,body):
            call='if(joint.sole && heightAt)appendBootShadow('
            assert body.count(call)==2
            route.fulfill(response=response,body=body.replace(call,
                          'if(joint.sole && heightAt && rival.id!==window.omitBoot)appendBootShadow('))

    isolate(WithBoot())


def setup(browser,url,probe,revision):
    p=browser.new_page()
    if probe:
        p.route('**/world-renderer.js*',allow_omissions)
    p.goto(url.rstrip('/')+'/health')
    p.evaluate(OPEN)
    rev=p.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
    assert rev==revision,(rev,revision)
    return p


def capture(browser,url,nav,out,era):
    folder=out/era
    folder.mkdir(parents=True,exist_ok=True)
    ledger=load_ledger(nav,era)
    queries=list(questions(ledger))
    rows={k:r for k,r,_ in queries}
    assert len(rows)==184
    report=dict(revision=ledger['revision'],rows=rows)
    for probe in (True,False):
        page=setup(browser,url,probe,report['revision'])
        for width,height in SIZES.items():
            mode='webgl-'+str(width)
            page.evaluate(PROBE,[width,height])
            for first in range(0,len(queries),23):
                batch=queries[first:first+23]
                result=page.evaluate("""async ([qs,probe])=>{
                  const rows=[];
                  for(const q of qs)rows.push(await underleaf(q,probe));
                  return rows;
                }""",[[q for _,_,q in batch],probe])
                for (key,row,q),r in zip(batch,result,strict=True):
                    if not probe:
                        assert row['modes'][mode]['rgba']==r['rgba'],key
                        continue
                    if width==360:
                        photo=Image.open(io.BytesIO(base64.b64decode(r.pop('png')))).convert('RGB')
                        target=folder/f'{key}.webp'
                        photo.save(target,lossless=True,method=1)
                        assert digest(photo.convert('RGBA').tobytes())==r['rgba']
                        row['sha256']=digest(target.read_bytes())
                    row['modes'][mode]=r
                print(era,mode,'sample' if probe else 'clean',batch[-1][0],flush=True)

        page.close()
    write(out/f'{era}.json',report)
    return report


def timing(rows):
    tracks={}
    for seat in ROUTES:
        for step in STEPS:
            for policy in POLICIES:
                series=f'{seat}-{step}-{policy}'
                trace=[rows[f'{series}-{t}'] for t in TICKS]
                tracks[series]={}
                for w in SIZES:
                    mode=f'webgl-{w}'
                    metrics={}
                    for field in ('hit','body','full','rgb','onBody','onFull','strong','square'):
                        active=[t for t,q in enumerate(trace)
                                if (q['pulse'] if field=='hit' else q['modes'][mode][field])]
                        assert active and active==list(range(active[0],active[-1]+1))
                        metrics[field]=[active[0],active[-1]]
                    tracks[series][mode]=metrics
    return tracks


def strip(folder):
    # Exact, unannotated 32 x 28 crop and nearest enlargement. Order is
    # hit, boot shadow, first visible body sample, first 2 x 2 colour patch.
    sheet=Image.new('RGB',(128,56))
    for y,(seat,ticks) in enumerate([('a7',[11,14,15,17]),('c6',[13,14,15,17])]):
        for x,tick in enumerate(ticks):
            name=f'{seat}-forward-blend-{tick}.webp'
            src=Image.open(folder/'after'/name).convert('RGB')
            sheet.paste(src.crop((164,90,196,118)),(32*x,28*y))
    return sheet.resize((768,336),Image.Resampling.NEAREST)


def marker(mask):
    pts=set(mask)
    return any(p%360<359 and {p+1,p+360,p+361}<=pts for p in mask)


def check(folder,nav,report):
    prior=Path(__file__).resolve().parents[1]/'verification/arda-worlds/sunshower/motion'
    reference=json.loads(gzip.decompress((prior/'sunshower-samples.json.gz').read_bytes()))
    rows=report['after']['rows']
    assert len(rows)==184 and report['before']['rows']==rows
    assert report['windows']==timing(rows)
    assert report['before']['revision']!=report['after']['revision']
    for era in ('before','after'):
        ledger=load_ledger(nav,era)
        assert report[era]['revision']==ledger['revision']
        assert {p.stem for p in (folder/era).glob('*.webp')}==set(rows)
        for key,fields,_ in questions(ledger):
            row=rows[key]
            assert all(row[k]==v for k,v in fields.items() if k!='modes')
            path=folder/era/(key+'.webp')
            assert row['sha256']==digest(path.read_bytes())
            img=Image.open(path).convert('RGBA')
            assert img.size==(360,204) and digest(img.tobytes())==row['modes']['webgl-360']['rgba']
    for mode in ('webgl-360','webgl-800'):
        for key,row in rows.items():
            m=row['modes'][mode]
            assert 0<=m['strong']<=m['onBody']<=m['body']<=m['full']
            assert m['local']>0 and m['unheldRgb']==m['rgb'] and m['onFull']<=m['full']
            if m['rgb'] and not m['full']:
                assert m['noBootRgb']==0
            if mode=='webgl-360':
                for field in ('strong','body','full'):
                    a=m[field+'Mask']
                    assert a==sorted(set(a)) and len(a)==m[field]
                    assert all(0<=p<360*204 for p in a)
                assert set(m['strongMask'])<=set(m['bodyMask'])
                assert m['square']==marker(m['strongMask'])
            if key.startswith('a7-forward-'):
                tag='exact' if row['policy']=='native' else 'presented'
                code='fitter/SC/both/101/'+str(row['tick'])
                assert [m['body'],m['full']]==reference[mode][tag][code]
                if tag=='exact' and code in reference[mode]['colour']:
                    assert m['rgb']==reference[mode]['colour'][code][2]
        print(mode,'shadow-only',sum('noBootRgb' in q['modes'][mode] for q in rows.values()),
              'room hits with zero body',sum(q['pulse'] and q['modes'][mode]['body']==0 for q in rows.values()))
    assert Image.open(folder/'detail.webp').convert('RGB').tobytes()==strip(folder).tobytes()
    print('Verified 184 pairs, 368 RGBA comparisons and 92 Sunshower controls')


def archive(work,out,nav):
    report={}
    for era in ('before','after'):
        version=json.loads((work/f'{era}.json').read_bytes())
        ledger=load_ledger(nav,era)
        for key,fields,_ in questions(ledger):
            row=version['rows'][key]
            # Initial labels used whole millimetres during acceleration.
            # The archived native samples preserve their half-millimetres.
            assert abs(fields['lagMm']-row['lagMm'])<=.5
            row['lagMm']=fields['lagMm']
        report[era]=version
    assert report['before']['rows']==report['after']['rows']
    report['windows']=timing(report['after']['rows'])
    strip(work).save(work/'detail.webp',lossless=True,method=1)
    check(work,nav,report)
    out.mkdir(parents=True,exist_ok=True)
    for era in ('before','after'):
        shutil.copytree(work/era,out/era,dirs_exist_ok=True)
    shutil.copyfile(work/'detail.webp',out/'detail.webp')
    write(out/'sight.json',report)
    check(out,nav,json.loads((out/'sight.json').read_bytes()))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['before','after','archive','verify'])
    parser.add_argument('--url')
    parser.add_argument('--nav',type=Path,default=Path('game/verification/arda-worlds/underleaf/rooms'))
    parser.add_argument('--work',type=Path,default=Path('.local-check/underleaf-sight'))
    parser.add_argument('--out',type=Path,default=Path('game/verification/arda-worlds/underleaf/sight'))
    args=parser.parse_args()
    if args.action=='verify':
        check(args.out,args.nav,json.loads((args.out/'sight.json').read_bytes()))
    elif args.action=='archive':
        archive(args.work,args.out,args.nav)
    else:
        if not args.url:
            parser.error('Set --url to the local build')
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            capture(browser,args.url,args.nav,args.work,args.action)
