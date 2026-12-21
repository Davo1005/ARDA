"""Time the 3x world render at a new size, on returns and at fixed sizes.

Use real camera draws, without forcing GPU completion. Times cover synchronous
submission (including browser stalls), not display latency. The image pass
runs after the timed draws so that pixel readbacks cannot affect those gaps.
"""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
from statistics import median
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from crossfade_rejoin import CUSTOM, DEFAULT, SETTINGS, join

BASE_ARCHIVE = 'dc68090b62d13ed180b11bb1b262d46504d75f2b0590a24ed9e3fb94d2c1031a'
BASE_COMMIT = 'f020edaab717d668e23e51bcbe6d239480a1c8b8'
SIZES = {'wide': (1360,832), 'tall': (832,1360)}
PLAN = [('fixed','wide'), ('new','tall'), ('fixed','tall'), ('return','wide'),
        ('return','tall'), ('return','wide'), ('return','tall'), ('return','wide')]
FIELDS = ['sceneUs','renderUs','gapBeforeUs','gapAfterUs','backingUs','stillBlit','newBuffers']
COUNT = 10


WATCH = """async count=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {DepotRenderer}=await import('/depot-renderer.js');
  const {SoftwareWorld}=await import('/world-renderer.js');
  const host=document.getElementById('arena-view'),stage=document.getElementById('stage');
  const q=window.aperture={batches:[],bad:0,hands:0,photos:{},all:0};
  let sample,renderer,previous,request,priorCamera;
  const us=n=>Math.round(n*1000);
  // Count actual backing assignments separately from changes in CSS layout.
  for(const axis of ['width','height']){
    const proto=HTMLCanvasElement.prototype,desc=Object.getOwnPropertyDescriptor(proto,axis);
    Object.defineProperty(proto,axis,{...desc,set(value){
      const layer=this===host?'arena':this===renderer?.surface?'scene':
        this===renderer?.stillCanvas?'still':null;
      if(!sample||!layer)return desc.set.call(this,value);
      const old=desc.get.call(this),t=performance.now();
      desc.set.call(this,value);
      const cost=us(performance.now()-t);
      sample.backing+=cost;
      sample.writes.push([layer,axis,old,desc.get.call(this),cost]);
    }});
  }
  const paint=HeldDeviceView.prototype.draw;
  HeldDeviceView.prototype.draw=function(ctx,...args){
    if(sample&&ctx.canvas===host)q.hands++;
    return paint.call(this,ctx,...args);
  };
  const image=CanvasRenderingContext2D.prototype.drawImage;
  CanvasRenderingContext2D.prototype.drawImage=function(node,...args){
    if(sample&&renderer&&this.canvas===host&&node===renderer.stillCanvas)sample.still=1;
    return image.call(this,node,...args);
  };
  for(const [kind,Class] of [['webgl',DepotRenderer],['software',SoftwareWorld]]){
    const draw=Class.prototype.draw;
    Class.prototype.draw=function(ctx,p,players,yaw,t,focal,eye,...rest){
      if(!sample||ctx.canvas!==host)return draw.apply(this,arguments);
      renderer=this;
      const buffer=this.pixels,begin=performance.now();
      const result=draw.apply(this,arguments);
      sample.sceneUs=us(performance.now()-begin);
      const camera=JSON.stringify([p.x,p.z,yaw,eye]);
      priorCamera??=camera;
      if(priorCamera!==camera||sample.kind||focal!==Math.min(host.width*.77,host.height*1.25)*3)q.bad++;
      sample.kind=kind;
      sample.allocated=Number(this.pixels!==buffer);
      sample.surface=[this.surface.width,this.surface.height];
      renderer=null;
      return result;
    };
  }
  const render=ArenaView.prototype.render;
  ArenaView.prototype.render=function(p,players,yaw,t,active,...rest){
    if(!active||this.canvas!==host||!q.live)return render.apply(this,arguments);
    const start=performance.now(),gap=us(start-previous);
    previous=start;
    if(request?.last){
      request.last[3]=gap;
      if(request.rows.length===count){
        request.work=qa.workers.length-request.work;
        delete request.last;
        q.batches.push(request);
        request=null;
      }
    }
    sample={writes:[],backing:0,still:0};
    const began=performance.now();
    const result=render.apply(this,arguments);
    const cost=us(performance.now()-began);
    if(!sample.kind||!this.scoped||!stage.hasAttribute('data-scoped')||p.activeSlot!==27||
      p.pulseSequence||p.longAmmo.loaded!==5||document.hidden||!host.checkVisibility())q.bad++;
    q.all++;
    if(request&&innerWidth===request.viewport[0]&&innerHeight===request.viewport[1]){
      const sizes=[host.width,host.height,...sample.surface];
      request.size??=sizes;
      request.kind??=sample.kind;
      if(!sizes.every((n,i)=>n===request.size[i])||request.kind!==sample.kind)q.bad++;
      const f=[sample.sceneUs,cost,gap,0,sample.backing,sample.still,sample.allocated];
      for(const write of sample.writes)request.writes.push([request.rows.length,...write]);
      request.rows.push(f);
      request.last=f;
      const tag=request.capture;
      if(tag&&(request.rows.length===1||request.rows.length===count)){
        const dst=document.createElement('canvas');
        const ratio=Math.min(560/host.width,640/host.height);
        dst.width=Math.round(host.width*ratio);dst.height=Math.round(host.height*ratio);
        dst.getContext('2d').drawImage(host,0,0,dst.width,dst.height);
        q.photos[tag+(request.rows.length===1?'-first':'-steady')]=dst;
      }
    }
    sample=null;
    return result;
  };
  q.mark=({phase,viewport,capture})=>{
    if(request)throw Error('overlapping scene timing windows');
    request={phase,viewport,capture,work:qa.workers.length,rows:[],writes:[]};
  };
  q.read=()=>{
    q.live=false;
    const {bad,hands,batches,all}=q;
    return {bad,hands,all,batches:batches.filter(b=>!b.capture),
      photos:Object.fromEntries(Object.entries(q.photos).map(([k,c])=>[k,c.toDataURL('image/webp',.87).split(',')[1]]))};
  };
}"""


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def trial(actor, peer, renderer, team, folder):
    from foyer_room import PAIR, wait
    actor.bring_to_front()
    actor.set_viewport_size(dict(zip(('width','height'),SIZES['wide'])))
    actor.locator('#round-start').wait_for(state='hidden')
    wait(actor, PAIR+'&&qa.me.weaponReady')
    assert actor.evaluate('qa.me.team') == team
    offsets = [p.evaluate('qa.cues.length') for p in (actor,peer)]
    actor.locator('#loadout-toggle').click()
    actor.locator('#loadout-options [data-slot="27"]').click()
    wait(actor,'qa.me.activeSlot===27&&qa.me.weaponReady')
    wait(peer,'qa.peer.activeSlot===27')
    actor.mouse.move(640,360)
    actor.evaluate(WATCH, COUNT)
    actor.mouse.down(button='right')
    actor.wait_for_function("document.getElementById('stage').hasAttribute('data-scoped')")
    actor.evaluate('aperture.live=true')
    actor.wait_for_function('aperture.all>=12')
    actor.wait_for_timeout(650)
    for i,(phase,orientation) in enumerate(PLAN+[('photo','tall'),('photo','wide')],1):
        viewport = SIZES[orientation]
        if phase == 'fixed':
            actor.wait_for_timeout(650)
        actor.evaluate('p=>aperture.mark(p)', dict(phase=phase,viewport=viewport,
                                                   capture=orientation if phase=='photo' else None))
        if phase != 'fixed':
            actor.set_viewport_size(dict(zip(('width','height'),viewport)))
        actor.wait_for_function('n=>aperture.batches.length===n',arg=i,polling=15)
    data = actor.evaluate('aperture.read()')
    actor.mouse.up(button='right')
    data['shots'] = [p.evaluate('n=>qa.cues.slice(n)',n) for p,n in zip((actor,peer),offsets)]
    data['ammo'] = [actor.evaluate('qa.ammo(qa.me)'),peer.evaluate('qa.ammo(qa.peer)')]
    data['sound'] = actor.evaluate(SETTINGS)
    images = {}
    for name,raw in data.pop('photos').items():
        path = folder/f'{renderer}-{team}-{name}.webp'
        path.write_bytes(b64decode(raw,validate=True))
        images[path.name] = digest(path)
    print(renderer,team,'errors',data['bad'],'hand draws',data['hands'],
          'first scene us',[b['rows'][0][0] for b in data['batches']],flush=True)
    return dict(renderer=renderer,team=team,images=images,**data)


def summarize(rows):
    batches = [b for r in rows for b in r['batches']]
    changed = [b for b in batches if b['phase']!='fixed']
    fixed = [b for b in batches if b['phase']=='fixed']
    writes = [w for b in changed for w in b['writes']]

    def timing(samples):
        return dict(sceneUs=median(f[0] for f in samples), renderUs=median(f[1] for f in samples),
                    gapAfterUs=median(f[3] for f in samples), peakGapAfterUs=max(f[3] for f in samples),
                    backingUs=median(f[4] for f in samples))

    return dict(first=timing([b['rows'][0] for b in changed if b['phase']=='new']),
                returns=timing([b['rows'][0] for b in changed if b['phase']=='return']),
                warm=timing([f for b in changed for f in b['rows'][2:]]),
                fixed=timing([f for b in fixed for f in b['rows']]),
                backingWrites=len(writes), backingChanges=sum(old!=new for _,_,_,old,new,_ in writes),
                sceneWrites=sum(w[1]=='scene' for w in writes),
                bufferChanges=sum(f[-1] for b in batches for f in b['rows']))


def check_writes(batches, baseline):
    # Reconstruct each intermediate canvas from the actual native setter
    # calls. A resize to a narrower or shorter target need not exceed both
    # endpoint areas, even transiently. The still cache is optional in a room.
    oversized = redundant = peak = 0
    previous = {}
    for b in batches:
        width,height,rw,rh = b['size']
        targets = {'arena':(width,height), 'scene':(rw,rh), 'still':(width,height)}
        for layer, target in targets.items():
            writes = [w for w in b['writes'] if w[1]==layer]
            if layer=='still' and not writes:
                continue
            if layer not in previous:
                # The still canvas can be created during the second draw.
                previous[layer] = tuple(next((w[3] for w in writes if w[2]==axis),end)
                                        for axis,end in zip(('width','height'),target))
            x,y = previous[layer]
            limit = max(x*y,target[0]*target[1])
            axes = set()
            for _,_,axis,old,new,_ in writes:
                assert axis not in axes and old==(x if axis=='width' else y)
                axes.add(axis)
                if axis=='width':
                    x = new
                else:
                    y = new
                redundant += int(old==new)
                oversized += int(x*y>limit)
                peak = max(peak,x*y)
                if not baseline:
                    assert old!=new and x*y<=limit, (layer,old,new,x,y,limit)
            assert (x,y)==target
            previous[layer] = target
    return oversized,redundant,peak


def verify(data, folder):
    assert data['world']=='harbor' and data['fields']==FIELDS and len(data['rows'])==4
    baseline = data['archiveSha256']==BASE_ARCHIVE
    assert baseline==(data['commit']==BASE_COMMIT)
    modes = ('webgl','software')
    counts = {mode:[] for mode in modes}
    for i,row in enumerate(data['rows']):
        mode, team = modes[i//2], ('cyan','amber')[i%2]
        assert (row['renderer'],row['team'])==(mode,team)
        assert row['bad']==row['hands']==0 and row['all']>=len(PLAN)*COUNT
        assert row['shots']==[[],[]] and row['ammo']==[[5,10,0],[5,10,0]]
        assert row['sound']==(CUSTOM if team=='cyan' else DEFAULT)
        layouts = {}
        for b,(phase,orientation) in zip(row['batches'],PLAN,strict=True):
            assert b['kind']==mode and b['phase']==phase and tuple(b['viewport'])==SIZES[orientation]
            assert not b['capture'] and b['work']>=0 and len(b['rows'])==COUNT
            assert layouts.setdefault(orientation,b['size'])==b['size']
            width,height,rw,rh = b['size']
            assert min(b['size'])>0 and (width>height)==(orientation=='wide')
            if mode=='software':
                assert (rw,rh)==(min(640,width),round(height*rw/width))
            else:
                assert (rw,rh)==(width,height)
            costs = [0]*COUNT
            for index,layer,axis,old,new,cost in b['writes']:
                assert 0<=index<COUNT and layer in ('arena','scene','still') and axis in ('width','height')
                assert old>=0 and new>0 and cost>=0
                costs[index]+=cost
            if phase=='fixed':
                assert not b['writes']
            else:
                assert {w[2] for w in b['writes'] if w[0]==0 and w[1]=='arena'}=={'width','height'}
            for j,sample in enumerate(b['rows']):
                scene,total,prev,nxt,backing,still,allocated = sample
                assert all(type(v) is int and v>=0 for v in sample)
                assert scene<=total and backing==costs[j] and still<=1 and allocated<=1
                if j:
                    assert prev==b['rows'][j-1][3]
        count = check_writes(row['batches'],baseline)
        if baseline:
            assert count[:2]==((6,0) if mode=='webgl' else (3,6))
        counts[mode].append(count)
        assert set(row['images'])=={f'{mode}-{team}-{size}-{phase}.webp'
                                    for size in SIZES for phase in ('first','steady')}
        for name,stamp in row['images'].items():
            assert digest(Path(folder)/name)==stamp
        for size in SIZES:
            prefix = f'{mode}-{team}-{size}'
            assert row['images'][prefix+'-first.webp']==row['images'][prefix+'-steady.webp']
    result = dict(rooms=2, shots=0, frames=COUNT*len(PLAN)*4, changes=24)
    for mode in modes:
        stats = summarize([r for r in data['rows'] if r['renderer']==mode])
        oversize,redundant,peaks = zip(*counts[mode])
        result[mode] = dict(stats,oversized=sum(oversize),redundant=sum(redundant),peakPixels=max(peaks))
    return result


def run(game, receipt, out):
    from playwright.sync_api import sync_playwright
    from foyer_room import PAIR, WORLD, wait
    from verify_web_package import environment, local_game, hashes
    assert digest(game/'SHA256SUMS') == receipt['inventorySha256']
    assert hashes(game) == dict({s[66:]: s[:64] for s in (game/'SHA256SUMS').read_text('utf8').splitlines()},
                                SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False, parents=True)
    errors, rows = [], []
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work, game, environment(work)) as server:
            url = f'http://127.0.0.1:{server.port}'
            for mode, flags in [('webgl',[]),('software',['--disable-webgl'])]:
                with pw.chromium.launch(channel='chrome',args=['--mute-audio',*flags]) as browser:
                    room = 'AS-'+token_hex(4)
                    pages = [join(browser,url,room,alias,errors) for alias in ('Cloud','Copper')]
                    for p in pages:
                        wait(p,PAIR)
                        assert p.evaluate('qa.first.revision') == receipt['worlds'][WORLD]
                    for i, team in enumerate(('cyan','amber')):
                        rows.append(trial(pages[i],pages[1-i],mode,team,out))
                    for p in pages:
                        p.context.close()
                    assert not errors, errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'],chrome=browser.version,
                        world=WORLD,worldRevision=receipt['worlds'][WORLD],fields=FIELDS,rows=rows)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    result = run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(result,args.out))
    (args.out/'summary.json').write_text(json.dumps(result,allow_nan=False,separators=(',', ':'))+'\n','utf8')
