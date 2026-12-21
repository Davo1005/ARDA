"""Verify a saved finish on the first live switch after a rotated room return."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lastseat_browser import CUSTOM, DEFAULT, SETTINGS

# team, slot, finish, capacity, post-rotation viewport
CASES = (('cyan', 34, 'mac-10-paper-parade', 17, (480, 850)),
         ('amber', 32, 'p90-orchard-bandit', 22, (850, 480)))
STARTER = 'm4a4-cable-crossing'


# Use the disposable packaged server's simulator only. The same in-game
# inventory survives a full navigation and provides the real worker input.
EQUIP = """async items=>{
  if(location.hostname!=='127.0.0.1')throw Error('requires loopback');
  async function api(path,body){
    const r=await fetch('/api/economy/'+path,{redirect:'error',
      ...(body&&{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})});
    if(!r.ok)throw Error('inventory '+r.status);
    return r.json();
  }
  const {provider,realPaymentsEnabled,pricingVersion,offers}=await api('checkout/catalog');
  if(provider!=='local-simulator'||realPaymentsEnabled!==false)throw Error('requires simulated credit');
  const catalog=await api('catalog');
  const prices=items.map(([slot,id])=>catalog.skins.find(s=>s.equipSlot===slot&&s.id===id).price);
  const amount=prices.reduce((a,b)=>a+b);
  const {sku,units,usdCents}=offers.find(o=>o.sku.startsWith('topup-')&&o.units>=amount);
  const order=await api('checkout',{sku,units,usdCents,pricingVersion,requestId:crypto.randomUUID()});
  if(order.provider!==provider||!order.orderId||order.sku!==sku)throw Error('simulator order');
  await api('checkout/'+encodeURIComponent(order.orderId)+'/confirm',{});
  const action=payload=>api('actions',{requestId:crypto.randomUUID(),...payload});
  for(const [i,[slot,skinId]] of items.entries()){
    const units=prices[i];
    const {itemId}=await action({operation:'buy-skin',sku:skinId,skinId,units,usdCents:units,pricingVersion});
    const chosen=await action({operation:'equip',slot,itemId});
    if(!itemId||chosen.itemId!==itemId||chosen.slot!==slot)throw Error('finish selection');
  }
}"""


# Defer only the target job's genuine response. Network traffic, worker
# ordering and game input remain untouched. No return credentials are saved.
WORKER = """({slot,early})=>{
  const saved=JSON.parse(sessionStorage.getItem('prism-yard.room-return.v1'));
  const log=window.swap={slot,hint:saved?.hand,posts:[],pending:[],frames:0,wrong:0,gap:0,steps:[],commands:[]};
  window.Worker=class extends Worker {
    constructor(url,...args){
      super(url,...args);
      if(!new URL(url,location.href).pathname.endsWith('/equip-worker.js'))return;
      let active;
      const send=this.postMessage.bind(this),cancel=this.terminate.bind(this);
      this.terminate=()=>{
        if(active?.held&&!active.passed)active.cancelled=true;
        cancel();
      };
      this.postMessage=(message,...rest)=>{
        const {slot,team,scale,skin}=message;
        active={slot,team,scale,skin,at:performance.now()};
        log.posts.push(active);
        if(slot===log.slot)log.job=active;
        return send(message,...rest);
      };
      this.addEventListener('message',event=>{
        if(!event.isTrusted)return;
        if(early&&active?.slot===35&&!log.selectAt){
          event.stopImmediatePropagation();
          active.held=true;
          const job=active,copy=new MessageEvent('message',{data:event.data});
          log.pending.push(()=>{
            job.passed=true;
            this.dispatchEvent(copy);
          });
          return;
        }
        if(active?.slot!==log.slot)return;
        event.stopImmediatePropagation();
        const reply=new MessageEvent('message',{data:event.data});
        log.replyAt=performance.now();
        log.model=event.data?.id;
        log.release=()=>{
          log.released=performance.now();
          this.dispatchEvent(reply);
        };
      });
    }
  };
  addEventListener('click',e=>{
    if(Number(e.target.closest('[data-slot]')?.dataset.slot)===slot){
      log.selectAt=performance.now();
      if(!e.isTrusted)log.wrong++;
    }
  },true);
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const cmd=JSON.parse(raw);
    if(['equip','pulse','reload'].includes(cmd.type))log.commands.push([cmd.type,cmd.slot??null]);
    if(cmd.type==='equip'){
      log.outstanding=log.posts.length;
      queueMicrotask(()=>log.pending.splice(0).forEach(pass=>pass()));
    }
    return send.call(this,raw);
  };
}"""


TRACK = """async()=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {supportForGrip}=await import('/assets/arda/devices/held-firearm.js');
  const {gloveRig}=await import('/assets/arda/devices/gloves.js');
  const {firearmCamera}=await import('/assets/arda/devices/firearm-studio.js');
  const log=swap,proto=HeldDeviceView.prototype;
  const render=ArenaView.prototype.render,frame=proto.frame,draw=proto.draw;
  const sources=[],photos=[];
  const us=start=>Math.round((performance.now()-start)*1000);
  let record,last,cached;
  proto.frame=function(ctx,player,...args){
    const start=performance.now(),f=frame.call(this,ctx,player,...args);
    if(record&&ctx.canvas.id==='arena-view'){
      record.prepareUs=us(start);
      record.scale=f?.sprite?.scale;
      cached=f?.sprite?.surface;
    }
    return f;
  };
  proto.draw=function(ctx,player,...args){
    if(!record||ctx.canvas.id!=='arena-view')return draw.call(this,ctx,player,...args);
    const original=ctx.drawImage;
    ctx.drawImage=function(surface,...rest){
      if(surface!==cached||record.submitted)log.wrong++;
      record.submitted=true;
      return original.call(this,surface,...rest);
    };
    const start=performance.now();
    try{return draw.call(this,ctx,player,...args)}
    finally{record.drawUs=us(start);ctx.drawImage=original}
  };
  ArenaView.prototype.render=function(p,others,yaw,t,active,...rest){
    if(!active||this.canvas.id!=='arena-view'||!qa.me)return render.apply(this,arguments);
    const start=performance.now(),slot=p.activeSlot,skin=skinForPlayerDevice(p);
    if(last)log.gap=Math.max(log.gap,start-last);
    last=start;
    record={slot,skin,ammo:qa.ammo(p),at:start};
    cached=null;
    const value=render.apply(this,arguments);
    record.renderUs=us(start);
    log.frames++;
    if(!cached||!record.submitted||qa.me.activeSlot!==slot||skin!==qa.me.activeSkinId)log.wrong++;
    if(log.steps.at(-1)?.slot!==slot||log.steps.at(-1).scale!==record.scale){
      record.done=performance.now();
      const node=this.canvas,b=node.getBoundingClientRect();
      record.visible=!document.hidden&&node.checkVisibility()&&b.width>0&&b.height>0&&b.bottom>0&&b.top<innerHeight;
      log.steps.push(record);
      const pixels=cached.getContext('2d').getImageData(0,0,cached.width,cached.height).data;
      sources.push({surface:cached,pixels,team:p.team});
      const pic=document.createElement('canvas');
      pic.width=Math.min(640,node.width);pic.height=Math.round(pic.width*node.height/node.width);
      pic.getContext('2d').drawImage(node,0,0,pic.width,pic.height);
      photos.push(pic);
    }
    if(cached!==sources.at(-1).surface||skin!==log.steps.at(-1).skin)log.wrong++;
    if(log.released)log.after=(log.after??0)+1;
    record=null;
    return value;
  };
  log.read=async()=>{
    const hash=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),
      v=>v.toString(16).padStart(2,'0')).join('');
    const zero=qa.t.state,rel=t=>Math.round(t-zero);
    const steps=[];
    for(const [i,step] of log.steps.entries()){
      const {slot,skin,scale}=step,{surface,pixels,team}=sources[i];
      const grip=supportForGrip(slot);
      const expected=async id=>{
        const tool=selectedProp(slot,id);
        const camera=firearmCamera(!!grip,tool.mesh.faces.some(f=>f.magazine),scale);
        return hash(camera.render([tool,gloveRig(grip,team)]).pixels);
      };
      const bytes=surface.getContext('2d').getImageData(0,0,surface.width,surface.height).data;
      steps.push({...step,at:rel(step.at),done:rel(step.done),actual:await hash(pixels),
        latest:await hash(bytes),reference:await expected(skin),base:await expected(null)});
    }
    const {hint,frames,wrong,after,commands,model,outstanding}=log;
    const posts=log.posts.map(p=>({...p,at:rel(p.at)}));
    return {hint,posts,steps,frames,after,wrong,commands,model,outstanding,maxGapMs:Math.round(log.gap),
      click:rel(qa.t.click),selection:rel(log.selectAt),response:rel(log.replyAt),release:rel(log.released),
      pictures:photos.map(p=>p.toDataURL('image/webp',.9).split(',')[1])};
  };
}"""


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def trial(actor, peer, case, out, revision, early):
    from foyer_room import PAIR, SEAT, skip, wait
    team, slot, finish, capacity, (w, h) = case
    actor.bring_to_front()
    old, other = actor.evaluate(SEAT), peer.evaluate(SEAT)
    assert old[3] == team
    sound = actor.evaluate(SETTINGS)
    actor.evaluate(EQUIP, [[19, STARTER], [slot, finish]])
    wait(actor, f'qa.me.activeSkinId==="{STARTER}"')
    wait(peer, f'qa.peer.activeSkinId==="{STARTER}"')
    prior = peer.evaluate('qa.cues.length')
    config = json.dumps(dict(slot=slot, early=early))
    actor.add_init_script(f'({WORKER})({config})')
    actor.reload(wait_until='domcontentloaded')
    skip(actor)
    wait(peer, 'qa.state.heldCount===1&&qa.state.activeCount===1')
    if not early:
        actor.set_viewport_size(dict(width=w, height=h))
    actor.evaluate(TRACK)
    actor.locator('#reconnect-game').click()
    wait(actor, PAIR+'&&swap.steps.length===1')
    if early:
        wait(actor, 'swap.pending.length===1')
        actor.set_viewport_size(dict(width=w, height=h))
        wait(actor, 'swap.steps.length===2&&(!swap.posts.at(-1).cancelled)&&swap.posts.at(-1).held')
    actor.locator('#loadout-toggle').click()
    tile = actor.locator(f'#loadout-options [data-slot="{slot}"]')
    tile.scroll_into_view_if_needed()
    if not early:
        wait(actor, '!!swap.job')
    tile.click()
    wait(actor, f'qa.me.activeSlot==={slot}&&qa.me.weaponReady&&swap.steps.at(-1)?.slot==={slot}')
    wait(peer, f'qa.peer.activeSlot==={slot}')
    print(team, slot, 'early' if early else 'late', actor.evaluate(
        'swap.steps.map(f=>[f.slot,f.scale,Math.round(f.done-qa.t.state)])'), flush=True)
    returned = actor.evaluate(SEAT)
    assert old[:-1] == returned[:-1] and old[-1] != returned[-1] and actor.evaluate('qa.welcome.returned')
    assert peer.evaluate(SEAT) == other and actor.evaluate('qa.first.revision') == revision
    assert actor.evaluate(SETTINGS) == sound

    def state():
        read = 'p=>[p.activeSlot,p.activeSkinId,...qa.ammo(p),p.lastLongUse?.outcome??null]'
        own = actor.evaluate(f'({read})(qa.me)')
        observed = peer.evaluate(f'({read})(qa.peer)')
        assert own == observed, (own, observed)
        return observed

    before = state()
    actor.keyboard.press('Space')
    wait(actor, 'qa.me.pulseSequence===1&&qa.me.weaponReady')
    wait(peer, 'qa.peer.pulseSequence===1')
    shot = state()
    wait(actor, '!!swap.release')
    actor.evaluate('swap.release()')
    wait(actor, 'swap.after>=10')
    final = state()
    assert actor.evaluate(SETTINGS) == sound
    cues = actor.evaluate('qa.cues')
    assert cues == peer.evaluate('n=>qa.cues.slice(n)', prior)
    detail = actor.evaluate('swap.read()')
    images = {}
    phase = 'rotate' if early else 'return'
    for name, raw in zip((['first','rotated','switch'] if early else ['first','switch']),
                         detail.pop('pictures'), strict=True):
        path = out/f'{phase}-{team}-{slot}-{name}.webp'
        path.write_bytes(b64decode(raw, validate=True))
        images[path.name] = digest(path)
    print(team, 'worker jobs', [job['slot'] for job in detail['posts']], flush=True)
    return dict(phase=phase, team=team, slot=slot, size=[w, h], sound=sound, images=images,
                heldSeat=True, rotatedProof=True, sameRound=True, actorPeerMatch=True,
                before=before, shot=shot, final=final, cues=cues, **detail)


def verify(data, folder):
    baseline = data['commit'] == '57f172e74750b86bd45fc4562ce5d25f9d67fda3'
    assert data['world'] == 'harbor' and len(data['rows']) == 4
    ahead, finish_ms, gaps, cancelled = [], [], [], 0
    for i, row in enumerate(data['rows']):
        team, slot, skin, capacity, size = CASES[i % 2]
        rotate = i >= 2
        phase = 'rotate' if rotate else 'return'
        assert (row['phase'], row['team'], row['slot'], row['size']) == (phase, team, slot, list(size))
        assert row['sound'] == (CUSTOM if team == 'cyan' else DEFAULT)
        assert row['heldSeat'] and row['sameRound'] and row['rotatedProof'] and row['actorPeerMatch']
        assert row['commands'] == [['equip', slot], ['pulse', None]] and row['cues'] == ['pulse']
        assert row['before'] == [slot, skin, capacity, capacity*2, 0, None]
        assert row['shot'] == row['final'] == [slot, skin, capacity-1, capacity*2, 1, 'miss']
        assert row['frames'] > row['after'] >= 10 and row['wrong'] == 0
        expected = [(19, 512, STARTER), (slot, 512, skin)]
        if rotate:
            expected.insert(0, (19, 720, STARTER))
        steps = row['steps']
        assert [(s['slot'], s['scale'], s['skin']) for s in steps] == expected
        assert row['click'] <= 0 <= steps[0]['at']
        assert steps[-2]['done'] <= row['selection'] <= steps[-1]['at']
        assert 0 <= row['selection']-steps[0]['done'] < 1000
        for s in steps:
            assert s['ammo'] == ([12, 24, 0] if s['slot'] == 19 else [capacity, 2*capacity, 0])
            assert s['submitted'] and s['visible'] and s['at'] <= s['done']
            assert s['renderUs'] >= s['prepareUs'] + s['drawUs'] >= 0
            assert s['actual'] == s['latest'] == s['reference'] != s['base']
            assert len(s['actual']) == len(s['base']) == 64
        assert len(set(s['actual'] for s in steps)) == len(steps)
        assert row['hint'] == dict(slot=19, skin=STARTER, scale=720)
        jobs = row['posts']
        assert all(job['team'] == team for job in jobs)
        assert jobs[0] == dict(team=team, at=jobs[0]['at'], **row['hint'])
        target, = [j for j in jobs if j['slot'] == slot]
        assert target['skin'] == row['model'] == skin
        assert target['at'] <= row['response'] <= row['release'] and steps[-1]['done'] <= row['release']
        n = row['outstanding']
        if rotate:
            assert jobs[n-1]['slot'] == 35 and jobs[n-1]['held'] and jobs[n-1]['passed']
            assert jobs[n-1]['at'] <= row['selection'] <= target['at']
            assert jobs[1]['scale'] == 720 and jobs[1]['held'] and jobs[1]['passed']
            assert bool(jobs[1].get('cancelled')) == (not baseline)
            cancelled += int(bool(jobs[1].get('cancelled')))
            assert target['scale'] == (720 if baseline else 512)
            ahead.append(jobs.index(target)-n)
        else:
            assert target == jobs[n-1] and target['at'] <= row['selection'] and target['scale'] == 512
        names = ['first','rotated','switch'] if rotate else ['first','switch']
        assert set(row['images']) == {f'{phase}-{team}-{slot}-{name}.webp' for name in names}
        for name, stamp in row['images'].items():
            assert digest(Path(folder)/name) == stamp
        finish_ms.append(steps[-1]['done'])
        gaps.append(row['maxGapMs'])
    assert ahead == ([15, 14] if baseline else [0, 0])
    return dict(returns=4, shots=4, frames=sum(row['frames'] for row in data['rows']),
                cancelled=cancelled, jobsAhead=ahead, stateToSwitchMs=finish_ms, maxGapsMs=gaps)


def join(browser, url, room, alias, errors):
    from playwright.sync_api import expect
    from foyer_room import WATCH, WORLD, skip
    from frontline_load_check import register
    from safestop_audio import settings
    page = browser.new_page(viewport=dict(width=1360, height=850))
    page.set_default_timeout(10000)
    page.on('pageerror', lambda _: errors.append('page'))
    page.on('response', lambda r: errors.append('server') if r.status >= 500 else None)
    register(page, url)
    page.add_init_script(f'({WATCH})(false)')
    page.goto(url+'/?world='+WORLD, wait_until='domcontentloaded')
    skip(page)
    assert page.evaluate(SETTINGS) == DEFAULT
    if alias == 'Cloud':
        settings(page, True, True)
        page.locator('[data-pane="play"]').click()
        assert page.evaluate(SETTINGS) == CUSTOM
    expect(page.locator('#world')).to_have_value(WORLD)
    page.locator('#player-name').fill(alias)
    # Looking up an existing code hides the guest's team-size selector.
    page.locator('#team-size').select_option('1')
    page.locator('#room-code').fill(room)
    page.locator('#join').click()
    if alias == 'Cloud':
        expect(page.locator('#inspect-waiting')).to_be_visible()
    return page


def run(game, receipt, out):
    from playwright.sync_api import sync_playwright
    from foyer_room import PAIR, WORLD, wait
    from verify_web_package import environment, local_game, hashes
    assert digest(game/'SHA256SUMS') == receipt['inventorySha256']
    assert hashes(game) == dict({s[66:]: s[:64] for s in (game/'SHA256SUMS').read_text('utf8').splitlines()},
                                SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False, parents=True)
    errors = []
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work, game, environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio']) as browser:
            url = f'http://127.0.0.1:{server.port}'
            revision = receipt['worlds'][WORLD]
            rows = []
            for early in (False, True):
                room = 'CF-'+token_hex(4)
                pages = [join(browser, url, room, alias, errors) for alias in ('Cloud','Copper')]
                for p in pages:
                    wait(p, PAIR)
                for i, case in enumerate(CASES):
                    rows.append(trial(pages[i], pages[1-i], case, out, revision, early))
                for p in pages:
                    p.context.close()
                assert not errors, errors
            return dict(commit=receipt['commit'], archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'], chrome=browser.version,
                        world=WORLD, worldRevision=revision, rows=rows)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game', 'receipt', 'out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve())
    print(verify(report, args.out))
    (args.out/'summary.json').write_text(json.dumps(report, allow_nan=False, separators=(',', ':'))+'\n', 'utf8')
