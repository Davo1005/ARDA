"""Observe the first visible AWP after scoped viewport changes in a packaged room."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from crossfade_rejoin import CUSTOM, DEFAULT, EQUIP, SETTINGS, join

TEAMS = ('cyan','amber')
SKINS = ('awp-tern-flight','awp-night-ferry')
WIDE = (1360,832)
TALL = WIDE[::-1]


WATCH = """async skin=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {firearmCamera}=await import('/assets/arda/devices/firearm-studio.js');
  const {supportForGrip}=await import('/assets/arda/devices/held-firearm.js');
  const {gloveRig}=await import('/assets/arda/devices/gloves.js');
  const q=window.pivot={edges:[],jobs:[],commands:[],frames:0,gap:0,wrong:0,blurs:0};
  const photos=[],surfaces=[],start=performance.now(),elapsed=()=>Math.round(performance.now()-start);
  const stage=document.getElementById('stage');
  const scoped=()=>stage.hasAttribute('data-scoped');
  addEventListener('blur',()=>{if(q.live)q.blurs++});
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const cmd=JSON.parse(raw);
    if(['pulse','reload','equip'].includes(cmd.type))q.commands.push([cmd.type,cmd.slot??cmd.seenSlot]);
    return send.call(this,raw);
  };
  window.Worker=class extends Worker{
    constructor(url,...args){
      super(url,...args);
      if(!new URL(url,location.href).pathname.endsWith('/equip-worker.js'))return;
      const send=this.postMessage.bind(this),stop=this.terminate.bind(this);
      let task;
      this.postMessage=(data,...rest)=>{
        const {slot,scale}=data;
        task={slot,scale,at:elapsed(),scoped:scoped()};
        if(data.team!==qa.me.team||slot===27&&data.skin!==skin)q.wrong++;
        q.jobs.push(task);
        return send(data,...rest);
      };
      this.addEventListener('message',event=>{
        task.reply=elapsed();
        if(!event.data?.image||task.slot===27&&event.data.id!==skin)q.wrong++;
      });
      this.addEventListener('error',()=>q.wrong++);
      this.terminate=()=>{
        if(task&&task.reply==null)task.cancel=elapsed();
        stop();
      };
    }
  };
  const proto=HeldDeviceView.prototype,frame=proto.frame,draw=proto.draw,render=ArenaView.prototype.render;
  let sample,source,last;
  const us=t=>Math.round((performance.now()-t)*1000);
  proto.frame=function(...args){
    const began=performance.now(),f=frame.apply(this,args);
    if(sample&&args[0].canvas.id==='arena-view'){
      sample.prepareUs=us(began);
      source=f?.sprite?.surface;
      sample.hand=f?.sprite?.scale;
    }
    return f;
  };
  proto.draw=function(ctx,...args){
    if(!sample||ctx.canvas.id!=='arena-view')return draw.call(this,ctx,...args);
    const image=ctx.drawImage;
    ctx.drawImage=function(surface,...rest){
      if(surface!==source||sample.submitted)q.wrong++;
      sample.submitted=true;
      return image.call(this,surface,...rest);
    };
    const began=performance.now();
    try{return draw.call(this,ctx,...args)}
    finally{ctx.drawImage=image;sample.drawUs=us(began)}
  };
  ArenaView.prototype.render=function(p,others,yaw,t,active,...rest){
    if(!q.live||!active||this.canvas.id!=='arena-view')return render.apply(this,arguments);
    const now=performance.now();
    if(last)q.gap=Math.max(q.gap,Math.round(now-last));
    last=now;
    sample={ms:elapsed(),viewport:[innerWidth,innerHeight]};
    source=null;
    const result=render.apply(this,arguments);
    sample.renderUs=us(now);
    const {slot,sequence,size:[w,h],draws,cross,focal}=optic.last;
    const x=w/2,y=h/2,r=Math.min(w,h)*.47,zoom=scoped(),mag=zoom?3:1;
    const paths=zoom?[[x-r,y],[x+r,y],[x,y-r],[x,y+r]]:[];
    const scale=Math.min(.48*w,.76*h)<400?512:720;
    const ammo=p.longAmmo,reload=ammo.reloading;
    if(zoom!==!!this.scoped||slot!==27||skinForPlayerDevice(p)!==skin||qa.me.activeSkinId!==skin||
        focal!==Math.min(w*.77,h*1.25)*mag||JSON.stringify(cross)!==JSON.stringify(paths)||
        draws!==Number(!zoom)||!!sample.submitted===zoom||!!source===zoom||
        !zoom&&sample.hand!==scale||sequence!==p.pulseSequence)q.wrong++;
    Object.assign(sample,{mag,scale,draws,reload,sequence,size:[w,h],ammo:[ammo.loaded,ammo.reserve]});
    const prior=q.edges.at(-1);
    if(!prior||prior.mag!==mag||prior.scale!==scale||prior.reload!==reload||prior.sequence!==sequence){
      const label=!prior?'initial':zoom&&reload&&!prior.reload?'reloading':
        !zoom&&prior.mag===3?(reload?'released':'fresh'):null;
      q.edges.push(sample);
      if(label){
        const copy=document.createElement('canvas');
        copy.width=Math.min(576,w);copy.height=Math.round(copy.width*h/w);
        copy.getContext('2d').drawImage(this.canvas,0,0,copy.width,copy.height);
        photos.push([label,copy]);
      }
      if(source){
        const pixels=source.getContext('2d').getImageData(0,0,source.width,source.height).data;
        surfaces.push([sample,pixels,scale,p.team]);
      }
    }
    q.latest=sample;
    q.frames++;
    sample=null;
    return result;
  };
  q.report=async()=>{
    q.live=false;
    const hash=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),
      n=>n.toString(16).padStart(2,'0')).join('');
    const tool=selectedProp(27,skin),grip=supportForGrip(27),refs={};
    for(const [sample,pixels,scale,team] of surfaces){
      if(!refs[scale]){
        const cam=firearmCamera(true,tool.mesh.faces.some(f=>f.magazine),scale);
        refs[scale]=await hash(cam.render([tool,gloveRig(grip,team)]).pixels);
      }
      sample.image=await hash(pixels);
      sample.reference=refs[scale];
    }
    const {edges,jobs,commands,frames,gap,wrong,blurs}=q;
    return {edges,jobs,commands,frames,gap,wrong,blurs,
      captures:photos.map(([k,p])=>[k,p.toDataURL('image/webp',.87).split(',')[1]])};
  };
}"""


READ = """p=>{
  const a=p.longAmmo;
  return [p.activeSlot,p.activeSkinId,p.pulseSequence,a.loaded,a.reserve,
      a.reloadStartedSequence,a.reloadCompletedSequence,a.reloading,p.weaponReady];
}"""


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def trial(actor, peer, side, rotate, folder):
    from carryover_scope import OBSERVE
    from foyer_room import PAIR, wait
    team, skin = TEAMS[side], SKINS[side]
    actor.bring_to_front()
    actor.set_viewport_size(dict(zip(('width','height'), WIDE)))
    actor.locator('#round-start').wait_for(state='hidden')
    wait(actor, PAIR+'&&qa.me.weaponReady')
    seat = actor.evaluate('qa.me.team')
    assert team == seat
    actor.evaluate(EQUIP, [[27,skin]])
    actor.evaluate(OBSERVE)
    actor.evaluate(WATCH, skin)
    offsets = [p.evaluate('qa.cues.length') for p in (actor,peer)]
    sound = [p.evaluate(SETTINGS) for p in (actor,peer)]
    states = {}
    label = team+('-rotate' if rotate else '-control')

    def both(stage, predicate):
        for page, who in ((actor,'qa.me'),(peer,'qa.peer')):
            wait(page, predicate.replace('@', who))
        own = actor.evaluate(f'({READ})(qa.me)')
        seen = peer.evaluate(f'({READ})(qa.peer)')
        assert own == seen and own[:2] == [27,skin], (stage,own,seen)
        states[stage] = own

    def expect(mag, scale, reload=False):
        actor.wait_for_function("""([mag,scale,reload])=>{
          const f=pivot.latest;
          return f&&f.mag===mag&&f.scale===scale&&f.reload===reload&&f.sequence===qa.me.pulseSequence;
        }""", arg=[mag,scale,reload], polling=10, timeout=3500)

    def resize(tall, mag=3, reload=False):
        if rotate:
            actor.set_viewport_size(dict(zip(('width','height'), TALL if tall else WIDE)))
        expect(mag, 512 if tall and rotate else 720, reload)
        actor.wait_for_timeout(65)

    actor.locator('#loadout-toggle').click()
    actor.locator('#loadout-options [data-slot="27"]').click()
    both('armed','@.activeSlot===27&&@.weaponReady')
    actor.mouse.move(640,360)
    actor.evaluate('pivot.live=true')
    actor.wait_for_timeout(180)
    expect(1,720)
    actor.mouse.down(button='right')
    expect(3,720)
    resize(True)
    resize(False)
    resize(True)
    actor.keyboard.press('Space')
    both('shot','@.pulseSequence===1&&@.weaponReady')
    actor.keyboard.press('r')
    both('reload','@.longAmmo.reloading')
    expect(3,512 if rotate else 720,True)
    resize(False, reload=True)
    resize(True, reload=True)
    actor.mouse.up(button='right')
    expect(1,512 if rotate else 720,True)
    resize(False,1,True)
    both('complete','@.longAmmo.reloadCompletedSequence===1&&@.weaponReady')
    expect(1,720)
    actor.mouse.down(button='right')
    expect(3,720)
    resize(True)
    actor.mouse.up(button='right')
    expect(1,512 if rotate else 720)
    resize(False,1)
    actor.keyboard.press('Space')
    both('second','@.pulseSequence===2&&@.weaponReady')
    actor.wait_for_timeout(200)
    report = actor.evaluate('pivot.report()')
    cues = [p.evaluate('n=>qa.cues.slice(n)',n) for p,n in zip((actor,peer),offsets)]
    assert sound == [p.evaluate(SETTINGS) for p in (actor,peer)]
    images = {}
    for tag, raw in report.pop('captures'):
        path = folder/f'{label}-{tag}.webp'
        assert path.name not in images
        path.write_bytes(b64decode(raw, validate=True))
        images[path.name] = digest(path)
    print(label, 'frames', report['frames'], 'errors', report['wrong'], 'max gap', report['gap'],
          'visible hand preparation in us', [f['prepareUs'] for f in report['edges'] if f['draws']], flush=True)
    return dict(team=team,skin=skin,rotate=rotate,states=states,peerMatch=True,
                cues=cues,sound=sound,images=images,**report)


def verify(data, folder):
    assert data['world'] == 'harbor' and len(data['rows']) == 4
    # Each tuple describes a new visible state, including changes in ammo
    # or magnification without a change in the dimensions of the canvas.
    # Fields are magnification, raster resolution, reload, pulse sequence.
    changes = [
        (1,720,0,0), (3,720,0,0), (3,512,0,0), (3,720,0,0), (3,512,0,0),
        (3,512,0,1), (3,512,1,1), (3,720,1,1), (3,512,1,1),
        (1,512,1,1), (1,720,1,1), (1,720,0,1), (3,720,0,1), (3,512,0,1),
        (1,512,0,1), (1,720,0,1), (1,720,0,2)]
    control = []
    for mag, _, reloading, seq in changes:
        key = (mag,720,reloading,seq)
        if not control or control[-1] != key:
            control.append(key)
    hands, seen = {}, 0
    for i, row in enumerate(data['rows']):
        team, skin, rotate = TEAMS[i%2], SKINS[i%2], i >= 2
        assert (row['team'], row['skin'], row['rotate']) == (team, skin, rotate)
        assert row['peerMatch'] and row['blurs'] == row['wrong'] == 0
        assert row['sound'] == ([DEFAULT,CUSTOM] if i%2 else [CUSTOM,DEFAULT])
        assert row['cues'] == [['pulse','long-reload-complete','pulse']]*2
        assert row['commands'] == [[cmd,27] for cmd in ('equip','pulse','reload','pulse')]
        states = row['states']
        assert states == {
            'armed': [27,skin,0,5,10,0,0,False,True],
            'shot': [27,skin,1,4,10,0,0,False,True],
            'reload': [27,skin,1,4,10,1,0,True,True],
            'complete': [27,skin,1,5,9,1,1,False,True],
            'second': [27,skin,2,4,9,1,1,False,True]}
        edges = row['edges']
        assert row['frames'] >= len(edges) and row['gap'] > 0
        actual = [(f['mag'],f['scale'],int(f['reload']),f['sequence']) for f in edges]
        assert actual == (changes if rotate else control), actual
        before_reload = True
        for f in edges:
            w, h = f['size']
            scale = f['scale']
            assert scale == (512 if min(w*.48,h*.76)<400 else 720)
            assert tuple(f['viewport']) == (WIDE if scale == 720 else TALL)
            if f['reload']:
                before_reload = False
            if f['sequence'] == 1:
                assert f['ammo'] == ([4,10] if f['reload'] or before_reload else [5,9])
            else:
                assert f['ammo'] == ([5,10] if not f['sequence'] else [4,9])
            if f['mag'] == 3:
                assert f['draws'] == 0 and 'hand' not in f and 'submitted' not in f
            else:
                assert f['hand'] == scale and f['submitted'] and f['draws'] == 1
                assert f['renderUs'] >= f['prepareUs']+f['drawUs'] >= 0
                assert len(f['image']) == 64 and f['image'] == f['reference']
                assert hands.setdefault((skin,scale), f['image']) == f['image']
                seen += 1
        jobs = row['jobs']
        assert bool(jobs) == rotate
        if rotate:
            assert any(j['scale']==512 and j['scoped'] for j in jobs)
        for j in jobs:
            assert j['scale'] in (512,720) and 18 <= j['slot'] <= 35
            assert not ('reply' in j and 'cancel' in j)
            assert j.get('reply',j.get('cancel',j['at'])) >= j['at']
        label = team+('-rotate' if rotate else '-control')
        names = {f'{label}-{tag}.webp' for tag in ('initial','reloading','released','fresh')}
        assert set(row['images']) == names
        for name in names:
            assert digest(Path(folder)/name) == row['images'][name]
    assert len(set(hands.values())) == 4
    return dict(rooms=2, rotations=16, reloads=4, shots=8, visible=seen,
                frames=sum(r['frames'] for r in data['rows']),
                gapsMs=[r['gap'] for r in data['rows']],
                reloadReturnUs=[r['edges'][10]['prepareUs'] for r in data['rows'][2:]],
                finalReturnUs=[r['edges'][15]['prepareUs'] for r in data['rows'][2:]])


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
        with local_game(work, game, environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio']) as browser:
            url = f'http://127.0.0.1:{server.port}'
            for rotate in (False,True):
                room = 'PS-'+token_hex(4)
                pages = [join(browser, url, room, alias, errors) for alias in ('Cloud','Copper')]
                for p in pages:
                    wait(p, PAIR)
                    assert p.evaluate('qa.first.revision') == receipt['worlds'][WORLD]
                for side in (0,1):
                    rows.append(trial(pages[side], pages[1-side], side, rotate, out))
                for p in pages:
                    p.context.close()
                assert not errors, errors
            return dict(commit=receipt['commit'], archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'], chrome=browser.version,
                        world=WORLD, worldRevision=receipt['worlds'][WORLD], rows=rows)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    result = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve())
    print(verify(result, args.out))
    (args.out/'summary.json').write_text(json.dumps(result, allow_nan=False, separators=(',', ':'))+'\n', 'utf8')
