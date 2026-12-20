"""Drawell. Compare occupied release and brake poses down the salt shelf sightline."""
import argparse
import base64
import gzip
import hashlib
import io
import json
import shutil
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from afterrain_visibility import isolate
from frontline_render_check import OPEN, write
from prismline_art import LOAD

WORLD = 'salt-archive'
POLICIES = {'released': 'release', 'held': 'parked'}
TICKS = range(310, 315)
VIEWS = {'a2': ('c5', 'c7'), 'c5': ('a2',)}
SIZES = {640: 360, 360: 204}

# Use the client's 20 Hz tracker for the animation. Retain native positions,
# body heading, weapon and posture, including the 13 players away from this lane.
GAIT = """async samples=>{
  const {RivalMotion}=await import('/rival-motion.js');
  const tracks=new Map(),result={};
  for(const {tick,players} of samples){
    const clock=4500+1000*tick/60;
    if(tick>=310)result[tick]={};
    for(const [id,p] of Object.entries(players)){
      if(!tracks.has(id))tracks.set(id,new RivalMotion());
      const track=tracks.get(id);
      if(tick%3===0)track.observe(p,clock);
      if(tick>=310){
        const {walkPhase,walkAmount}=track.sample(clock);
        result[tick][id]={...p,walkPhase,walkAmount};
      }
    }
  }
  return result;
}"""

FRAME = """({q,targets,width,height,gpu,probe})=>{
  const {camera,actors,timeMs}=q;
  const {canvas,depot:r}=view,gl=r.gl,rig=r.mechanics;
  const draw=rig.draw,held=view.heldDevice.draw;
  const copy=document.createElement('canvas');
  copy.width=width;copy.height=height;
  const reader=copy.getContext('2d',{willReadFrequently:true});
  reader.globalCompositeOperation='copy';
  canvas.style.cssText='width:'+width+'px;height:'+height+'px;display:block';
  view.depot=gpu?r:null;
  view.software=null;
  function frame(remove=null,bare=null,noLocal=false){
    window.omitProp=bare;
    view.movement.reset();view.heldDevice.observe(null,timeMs);
    view.heldDevice.draw=noLocal?()=>{}:held;
    r.lastView=null;
    view.render(camera,remove?actors.filter(a=>a.id!==remove):actors,
                camera.yaw,timeMs,true,[],[],[],null);
    if(canvas.width!==width || canvas.height!==height || gl.getError() ||
       Boolean(view.software)===gpu)throw Error('Unexpected raster');
    reader.drawImage(canvas,0,0);
    return reader.getImageData(0,0,width,height).data;
  }
  function diff(a,b,mask){
    let n=0,inMask=0,high=0;
    for(let i=0;i<a.length;i+=4){
      const d=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]));
      if(d){n++;if(mask?.has(i/4))inMask++;high=Math.max(d,high)}
    }
    return {n,inMask,high};
  }
  // Draw every other actor first, then clear colour alone. Silhouette
  // samples retain cover and other players' depth, with no boot shadows.
  function alpha(id,bare){
    let result;
    rig.draw=function(p,peers,t,h){
      draw.call(this,p,peers.filter(a=>a.id!==id),t,h);
      gl.clear(gl.COLOR_BUFFER_BIT);
      draw.call(this,p,peers.filter(a=>a.id===id),t,h);
      const rgba=new Uint8Array(width*height*4);
      gl.readPixels(0,0,width,height,gl.RGBA,gl.UNSIGNED_BYTE,rgba);
      result=new Set();
      for(let i=3;i<rgba.length;i+=4)if(rgba[i]){
        const at=i>>2;
        result.add((height-1-Math.floor(at/width))*width+at%width);
      }
      return [];
    };
    try{frame(null,bare)}finally{rig.draw=draw}
    return result;
  }
  function depth(other){
    const {depth,focus:f,w}=view.software,out=new Set();
    for(let i=0;i<depth.length;i++)if(depth[i]>other[i]){
      const at=i-f.first;
      out.add(at<0?i:(f.top+Math.floor(at/f.stride))*w+f.left+at%f.width);
    }
    return out;
  }
  function bounds(mask){
    let x0=width,y0=height,x1=0,y1=0;
    for(const i of mask){
      const x=i%width,y=Math.floor(i/width);
      x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x+1);y1=Math.max(y1,y+1);
    }
    return mask.size?[x0,y0,x1,y1]:null;
  }
  try{
    const full=frame(),result={};
    const png=canvas.toDataURL('image/png').split(',')[1];
    if(!probe)return {png};
    const unheld=frame(null,null,true);
    const local=diff(full,unheld).n;
    if(!local)throw Error('Missing held equipment');
    for(const id of targets){
      const without=frame(id),other=gpu?null:view.software.depth.slice();
      const plain=frame(null,id);
      const body=gpu?alpha(id,id):depth(other);
      const replay=frame();
      if(diff(full,replay).n)throw Error('Unstable pose');
      const equipped=gpu?alpha(id,null):depth(other);
      const rgb=diff(full,without,equipped),bare=diff(plain,without,body);
      const removed=frame(id,null,true);
      const unheldRgb=diff(unheld,removed,equipped);
      result[id]={body:body.size,full:equipped.size,box:bounds(equipped),bodyBox:bounds(body),
          rgb:rgb.n,onFull:rgb.inMask,peak:rgb.high,bodyRgb:bare.n,onBody:bare.inMask,
          unheldRgb:unheldRgb.n,unheldOnFull:unheldRgb.inMask,local};
      if(gpu&&width===640){
        result[id].bodyMask=Array.from(body).sort((a,b)=>a-b);
        result[id].fullMask=Array.from(equipped).sort((a,b)=>a-b);
      }
    }
    return {png,result};
  }finally{
    view.depot=r;rig.draw=draw;view.heldDevice.draw=held;
    view.software=null;window.omitProp=null;
  }
}"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def poses(page, ledger):
    for policy, name in POLICIES.items():
        samples=ledger['policies'][name]['samples'][:315]
        assert all(i==s['tick'] for i,s in enumerate(samples))
        motion=page.evaluate(GAIT,[dict(tick=s['tick'],players=s['players']) for s in samples])
        for tick in TICKS:
            frame=samples[tick]
            roster=motion[str(tick)]
            assert len(roster)==16 and all(p['activeSlot']==19 and p['deviceKey']=='m4a4'
                                           and p['modelId']=='fitter' for p in roster.values())
            for seat,targets in VIEWS.items():
                camera=dict(roster[seat],yaw=frame['aim'][seat])
                actors=[p for k,p in roster.items() if k!=seat]
                key=f'{policy}-{seat}-{tick}'
                field=('cyan' if seat=='c5' else 'amber')+'Recipient'
                row=dict(policy=policy,seat=seat,tick=tick,target=targets[0],
                         victim=frame['occupied'][field],duel=frame['duel'][field],
                         eastMarginMm=frame['eastMarginMm'],yaw=camera['yaw'],modes={})
                yield key, row, dict(camera=camera,actors=actors,timeMs=4500+1000*tick/60)


def start(browser,url,probe):
    p=browser.new_page()
    if probe:
        p.route('**/world-renderer.js*',isolate)
    p.goto(url.rstrip('/')+'/health')
    p.evaluate(OPEN)
    return p,p.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)


def image(result):
    return Image.open(io.BytesIO(base64.b64decode(result['png']))).convert('RGB')


def ledger_for(nav,era):
    """Fresh per-build inputs or the common verified roster in the offline package."""
    source=nav/f'{era}-poses.json'
    if source.exists():
        return json.loads(source.read_bytes())
    comparison=json.loads((nav/'comparison.json').read_bytes())
    packed=(nav/'poses.json.gz').read_bytes()
    assert digest(packed)==comparison['sha256']['poses.json.gz']
    ledger=json.loads(gzip.decompress(packed))
    assert ledger['mapRevision']==comparison['publications'][1]['mapRevision']
    source=comparison['publications'][0 if era=='before' else 1]
    return dict(ledger,mapRevision=source['mapRevision'],serverSha256=source['serverSha256'])


def capture(browser,url,nav,out,era):
    folder=out/era
    folder.mkdir(parents=True,exist_ok=True)
    ledger=ledger_for(nav,era)
    p,revision=start(browser,url,False)
    assert revision==ledger['mapRevision'] and ledger['key']==WORLD and ledger['tickRate']==60
    queries=list(poses(p,ledger))
    rows={k:v for k,v,_ in queries}
    report=dict(revision=revision,serverSha256=ledger['serverSha256'],rows=rows)
    inputs={}
    for key,row,q in queries:
        row['poseSha256']=digest(json.dumps(q,sort_keys=True,separators=(',',':')).encode())
        row['frames']={}
        args=dict(q=q,targets=VIEWS[row['seat']],width=640,height=360,gpu=True,probe=False)
        inputs[key]=args
        photo=image(p.evaluate(FRAME,args))
        path=folder/f'{key}.webp'
        photo.save(path,lossless=True,method=1)
        assert Image.open(path).convert('RGB').tobytes()==photo.tobytes()
        row['sha256']=digest(path.read_bytes())
    print(era,revision,'20 photos',flush=True)
    p.close()
    p,rev=start(browser,url,True)
    assert rev==revision
    for gpu in (True,False):
        for width,height in SIZES.items():
            name=('webgl' if gpu else 'canvas')+'-'+str(width)
            for key,row,q in queries:
                sample=p.evaluate(FRAME,{**inputs[key],'gpu':gpu,'width':width,'height':height,'probe':True})
                pixels=image(sample).tobytes()
                row['frames'][name]=digest(pixels)
                if name=='webgl-640':
                    assert pixels==Image.open(folder/f'{key}.webp').convert('RGB').tobytes(),key
                row['modes'][name]=sample['result']
            print(era,name,'done',flush=True)
            write(out/f'{era}.json',report)
    p.close()
    return report


def check(report, folder):
    """Check the saved RGB frames, geometry fields and native recipient changes offline."""
    base,final=report['before'],report['after']
    keys={f'{p}-{seat}-{t}' for p in POLICIES for seat in VIEWS for t in TICKS}
    modes={f'{r}-{w}' for r in ('webgl','canvas') for w in SIZES}
    assert len(keys)==20 and base['rows'].keys()==keys==final['rows'].keys()
    assert base['revision']!=final['revision']
    for era in ('before','after'):
        assert {x.stem for x in (folder/era).glob('*.webp')}==keys
    minima={m:10**9 for m in modes}
    for key,row in final['rows'].items():
        policy,seat,tick=key.split('-')
        tick=int(tick)
        assert row['seat']==seat and row['tick']==tick and row['policy']==policy
        target=VIEWS[seat][0]
        assert row['target']==target
        opening=313 if policy=='released' else 314
        assert row['duel']==(target if tick>=opening else None)
        assert (row['eastMarginMm']>0)==(tick>=opening)
        expected=row['duel']
        if expected is None and seat=='a2' and (policy=='held' or tick>=311):
            expected='c7'
        assert row['victim']==expected
        assert row['modes'].keys()==row['frames'].keys()==modes
        for mode,actors in row['modes'].items():
            assert set(actors)==set(VIEWS[seat])
            for id_,actor in actors.items():
                minima[mode]=min(minima[mode],actor['body'])
                assert 0<actor['onBody']<=actor['body']<=actor['full']
                assert 0<actor['onFull']<=actor['full']
                assert actor['local']>0 and actor['unheldRgb']==actor['rgb']
                assert actor['unheldOnFull']==actor['onFull']
                if mode=='webgl-640':
                    for part in ('body','full'):
                        support=actor[part+'Mask']
                        assert len(support)==actor[part] and sorted(set(support))==support
                        assert min(support)>=0 and max(support)<640*360
                        x=[p%640 for p in support]
                        y=[p//640 for p in support]
                        assert actor['bodyBox' if part=='body' else 'box']==[min(x),min(y),max(x)+1,max(y)+1]
        # Only the final ledger retains the duplicate arrays.
        assert without_masks(row)==base['rows'][key],key
        for era in ('before','after'):
            path=folder/era/f'{key}.webp'
            assert digest(path.read_bytes())==row['sha256']
            pic=Image.open(path).convert('RGB')
            assert pic.size==(640,360)
            assert digest(pic.tobytes())==row['frames']['webgl-640']
    print('Verified 20 views, 80 RGB comparisons, 120 isolated targets. Minimum body pixels',minima)


def without_masks(row):
    result=dict(row,modes={**row['modes']})
    result['modes']['webgl-640']={
        id_:{k:v for k,v in actor.items() if k not in ('bodyMask','fullMask')}
        for id_,actor in row['modes']['webgl-640'].items()
    }
    return result


def check_room(report,nav):
    for era in ('before','after'):
        data=ledger_for(nav,era)
        assert data['mapRevision']==report[era]['revision']
        assert data['serverSha256']==report[era]['serverSha256']
        for row in report[era]['rows'].values():
            source=data['policies'][POLICIES[row['policy']]]['samples'][row['tick']]
            field='cyanRecipient' if row['seat']=='c5' else 'amberRecipient'
            assert len(source['players'])==16
            assert source['occupied'][field]==row['victim'] and source['duel'][field]==row['duel']
            assert source['eastMarginMm']==row['eastMarginMm'] and source['aim'][row['seat']]==row['yaw']


def archive(work,out):
    report={era:json.loads((work/f'{era}.json').read_bytes()) for era in ('before','after')}
    for key,row in report['before']['rows'].items():
        assert row==report['after']['rows'][key],key
        report['before']['rows'][key]=without_masks(row)
    check(report,work)
    out.mkdir(parents=True,exist_ok=True)
    for era in ('before','after'):
        shutil.copytree(work/era,out/era,dirs_exist_ok=True)
    write(out/'sight.json',report)
    check(json.loads((out/'sight.json').read_bytes()),out)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=['before','after','archive','verify'])
    cli.add_argument('--url')
    cli.add_argument('--nav',type=Path,default=Path('game/verification/arda-worlds/drawell/rooms'))
    cli.add_argument('--work',type=Path,default=Path('.local-check/drawell-sight'))
    cli.add_argument('--out',type=Path,default=Path('game/verification/arda-worlds/drawell/sight'))
    args=cli.parse_args()
    if args.action=='verify':
        report=json.loads((args.out/'sight.json').read_bytes())
        check_room(report,args.nav)
        check(report,args.out)
    elif args.action=='archive':
        archive(args.work,args.out)
    else:
        if not args.url:
            cli.error('Capture requires --url')
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            capture(browser,args.url,args.nav,args.work,args.action)
