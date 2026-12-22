"""Measure each Gun Game trace, audio event and drawn weapon during both promotions."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from coldframe_ladder import WATCH, WORKERS
from roundtrip_series import TEAMS, center, digest, focus, join, save, setup

BASELINE = '5be4d56632c1b0b0b23d94050a014db7efc31d13'
DELAYS = (1050, 210)

# Only the shooter arms the gate. Capture native events ahead of ordinary
# listeners and deliver their original data in order, including the promotion.
GATE = """()=>{
  const q=window.holdPromotion={waiting:0,delays:[]};
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      let blocked=false;
      const queue=[];
      this.addEventListener('message',event=>{
        if(!q.waiting||!event.isTrusted)return;
        const state=JSON.parse(event.data);
        if(state.type!=='state')return;
        const me=state.players.find(p=>p.id===audit.id);
        if(!blocked){
          if(me?.activeSlot!==q.waiting)return;
          blocked=true;
          const started=q.started=performance.now();
          setTimeout(()=>{
            const age=Math.round(performance.now()-started);
            q.delays.push([document.querySelector('.loadout-current span').textContent,
              me.activeSlot,me.pulseSequence,queue.length,age,
              document.getElementById('control-hint').textContent.includes('Connection delayed')]);
            q.waiting=0;
            blocked=false;
            for(const data of queue.splice(0))this.dispatchEvent(new MessageEvent('message',{data}));
          },q.delay);
        }
        queue.push(event.data);
        event.stopImmediatePropagation();
      },true);
    }
  };
}"""

# Capture actual feedback, including the coordinates before any camera or
# peer correction. For a promotion the old muzzle must remain frozen even
# when the replacement weapon appears on the same frame.
MEASURE = """async()=>{
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const q=window.effects={shots:[],audio:[],draws:[],misses:0,surfaces:[]};
  const sources=[];
  window.readSurfaces=async()=>{
    async function digest(canvas){
      const raw=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
      const hash=await crypto.subtle.digest('SHA-256',raw);
      return [...new Uint8Array(hash)].map(v=>v.toString(16).padStart(2,'0')).join('');
    }
    for(const [row,surface,skin,team] of sources){
      const expected=heldFirearm(selectedProp(row.slot,skin),row.slot,team,row.scale).surface;
      row.actual=await digest(surface);
      row.expected=await digest(expected);
    }
    return q;
  };
  const proto=LongEmitterFeedback.prototype;
  const accept=proto.acceptShot,faces=proto.faces,draw=HeldDeviceView.prototype.draw;
  const mm=point=>point?.map(v=>Math.round(v*1000));
  const byShot=new WeakMap();
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(['pulse','long-hit','long-empty','long-reload-complete'].includes(d.cue))
      q.audio.push([d.cue,d.pulseSequence,d.slot,d.actorId===d.listenerId]);
  });
  proto.acceptShot=function(p,previous,now,cue){
    const n=this.shots.length;
    const result=accept.apply(this,arguments);
    const s=this.shots[n],u=p.lastLongUse;
    if(!s){q.misses++;return result}
    const old={...p,activeSlot:u.slot,deviceKey:u.weaponId,weaponId:u.weaponId,
      activeSkinId:u.skinId,longAmmo:u.slot===p.activeSlot?p.longAmmo:null};
    const row={use:[u.pulseSequence,u.slot,u.weaponId,u.outcome,p.activeSlot,p.longAmmo.loaded],
      shot:[s.pulseSequence,s.slot,s.hit,s.sourceId===p.id,s.targetId===u.targetId,s.pendingPeer],
      emission:mm(s.from),source:mm(this.tipAt(old,now)),active:mm(this.tipAt(p,now)),
      endpoint:mm(s.to),target:mm([u.x,u.y,u.z]),drawn:0,moved:0};
    q.shots.push(row);
    byShot.set(s,row);
    return result;
  };
  proto.faces=function(now,origin){
    const result=faces.apply(this,arguments);
    for(const s of this.shots){
      const row=byShot.get(s);
      if(!row)continue;
      const usesOrigin=origin?.pulseSequence===s.pulseSequence&&origin.sourceId===s.sourceId;
      const from=mm(s.from);
      if(row.drawn===0){
        row.initial={age:Math.round(now-s.born),from,anchor:s.carrierAnchored,
          carrier:usesOrigin?mm(origin.from):null,faces:result.length};
      }
      if(from.some((v,i)=>v!==row.initial.from[i]))row.moved++;
      row.drawn++;
    }
    return result;
  };
  let last,phase,first,previous;
  HeldDeviceView.prototype.draw=function(ctx,p,t,light,motion,frame){
    const result=draw.apply(this,arguments);
    if(ctx.canvas.id==='arena-view'&&audit.state?.phase==='playing'){
      // The connection hint can resize the canvas across a sprite scale
      // boundary. Keep every surface, including changes within one stage.
      const key=p.activeSlot+'/'+p.spawnSequence;
      const {surface,scale}=frame.sprite;
      if(phase!==key){
        phase=key;
        first=surface;
        previous=null;
      }
      if(surface!==previous){
        previous=surface;
        const row={slot:p.activeSlot,spawn:p.spawnSequence,scale,first:surface===first,
          view:[ctx.canvas.width,ctx.canvas.height],frames:0,
          paused:document.getElementById('control-hint').textContent.includes('Connection delayed')};
        sources.push([row,surface,skinForPlayerDevice(p),p.team]);
        q.surfaces.push(row);
      }
      q.surfaces.at(-1).frames++;
      // The wire audit can see the new state before the gate opens. Match
      // renders to the receipt the game has actually processed.
      const used=q.shots.at(-1)?.use;
      if(last!==(used?.[0]??0)){
        last=used?.[0]??0;
        q.draws.push([last,used?.[4]??19,p.activeSlot,p.longAmmo.loaded]);
      }
    }
    return result;
  };
}"""


CAPTURE = """()=>{
  const canvas=document.getElementById('arena-view');
  const {x,y,width,height}=canvas.getBoundingClientRect();
  const last=effects.surfaces.at(-1);
  return {position:[x,y,width,height].map(v=>Math.round(v*100)/100),view:[canvas.width,canvas.height],
    slot:last.slot,scale:last.scale,draw:effects.draws.at(-1),waiting:holdPromotion.waiting,
    age:holdPromotion.waiting?Math.round(performance.now()-holdPromotion.started):null,
    paused:document.getElementById('control-hint').textContent.includes('Connection delayed'),
    pixels:canvas.toDataURL('image/webp',.84).split(',')[1]};
}"""


def trial(browser, url, out, receipt, side, delay):
    from hinge_ladder import prepare
    from lastseat_browser import DEFAULT, SETTINGS
    errors = []

    def observe(page, site):
        page.add_init_script('(' + WORKERS + ')()')
        page.add_init_script('(' + GATE + ')()')
        prepare(page, site)

    tabs = setup(browser, url, errors, observe)
    team = TEAMS[side]
    for page in tabs:
        page.evaluate(WATCH)
        page.evaluate(MEASURE)
    join(tabs, 'gun-game', 'SF-' + token_hex(4))
    for page in tabs:
        assert page.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
        assert page.evaluate('audit.state.gunGame.slots') == [19,18,33]
        assert page.evaluate('audit.state.players.length===2&&audit.state.players.every(p=>!p.isBot)')
    a,b = tabs[side],tabs[1-side]
    assert a.evaluate('audit.me.team') == team
    views = {'actor': [], 'peer': []}

    def capture(n, stage):
        for role,page in [('actor',a),('peer',b)]:
            record = page.evaluate(CAPTURE)
            file = out/f'{team}-{n}-{role}-{stage}.webp'
            file.write_bytes(b64decode(record.pop('pixels')))
            record.update(image=file.name,sha256=digest(file))
            views[role].append(record)

    center(a)
    for i, shots in enumerate(((1,2,3),(4,5,6,7),(8,))):
        center(b)
        focus(a)
        a.keyboard.down('c')
        a.wait_for_function('audit.me.crouching&&audit.me.weaponReady')
        for n in shots:
            sample = n in (3,7) and delay > 500
            if sample:
                capture(n, 'before')
            if n in (3,7):
                a.evaluate('([slot,ms])=>{holdPromotion.waiting=slot;holdPromotion.delay=ms}',[[18,33][i],delay])
            a.keyboard.press('Space')
            if sample:
                a.wait_for_function("""()=>holdPromotion.waiting&&performance.now()-holdPromotion.started>=625&&
                    document.getElementById('control-hint').textContent.includes('Connection delayed')""",
                    timeout=2200,polling=10)
                capture(n, 'delayed')
            for page in (a,b):
                page.wait_for_function('n=>effects.draws.at(-1)?.[0]===n',arg=n,polling=10)
            a.wait_for_function('n=>audit.me.pulseSequence===n&&audit.me.weaponReady',arg=n,polling=10)
            if sample:
                a.wait_for_timeout(150)
                capture(n, 'after')
        a.keyboard.up('c')
    a.wait_for_timeout(350)
    result = dict(team=team,delay=delay,sound=DEFAULT)
    for role, page in [('actor',a),('peer',b)]:
        stats = page.evaluate('cold.read()')
        row = result[role] = page.evaluate('readSurfaces()')
        row.update(views=views[role],delays=page.evaluate('holdPromotion.delays'),frames=sum(s['frames'] for s in row['surfaces']),
                   changedFrames=stats['wrong'],steps=stats['steps'],equips=stats['equips'])
        assert page.evaluate(SETTINGS) == DEFAULT
        for index,raw in enumerate(page.evaluate('cold.images')):
            file = out / f'{team}-{delay}-{role}-{index}.webp'
            file.write_bytes(b64decode(raw))
            row['steps'][index].update(image=file.name,sha256=digest(file))
        print(team,delay,role,row['delays'],stats['wrong'],[(s['slot'],s['scale'],s['view'],s['frames'],s['paused'],s['actual']==s['expected']) for s in row['surfaces']],flush=True)
    for page in tabs:
        page.context.close()
    assert not errors
    return result


def webp_size(raw):
    """Read a Chrome WebP canvas size without external image libraries."""
    assert raw[:4] == b'RIFF' and raw[8:12] == b'WEBP'
    chunk = raw[12:16]
    if chunk == b'VP8X':
        return [int.from_bytes(raw[i:i+3], 'little')+1 for i in (24,27)]
    if chunk == b'VP8L':
        assert raw[20] == 0x2f
        dims = int.from_bytes(raw[21:25], 'little')
        return [(dims & 0x3fff)+1, ((dims>>14) & 0x3fff)+1]
    assert chunk == b'VP8 ' and raw[23:26] == bytes.fromhex('9d012a')
    return [int.from_bytes(raw[i:i+2], 'little') & 0x3fff for i in (26,28)]


def check_views(views, team, role, reference, delay, folder):
    if delay < 500:
        assert not views
        return 0
    actor = role == 'actor'
    assert len(views) == 6
    changed = 0
    for i,(n,old,new) in enumerate(((3,19,18),(7,18,33))):
        group = views[3*i:3*i+3]
        assert len(group)==3
        before,paused,after = group
        for stage,sample in zip(('before','delayed','after'),group):
            assert sample['image'] == f'{team}-{n}-{role}-{stage}.webp'
            path = folder/sample['image']
            raw = path.read_bytes()
            assert digest(path)==sample['sha256'] and webp_size(raw)==sample['view']
            width,height = sample['view']
            assert len(sample['position'])==4
            assert all(abs(x-y)<1 for x,y in zip(sample['position'][2:],(width,height)))
            assert sample['scale'] == (512 if min(width*.48,height*.76)<400 else 720)
            pending = actor and stage=='delayed'
            assert sample['paused'] is pending and sample['waiting'] == (new if pending else 0)
            if pending:
                assert 600 <= sample['age'] < delay
            else:
                assert sample['age'] is None
            advanced = stage!='before' and not pending
            slot = new if advanced else old
            assert sample['slot'] == (slot if actor else 19)
            assert sample['draw'][:3] == [n if advanced else n-1,slot,sample['slot']]
        assert before['position']==after['position'] and before['view']==after['view']
        assert before['scale']==after['scale']
        if actor and reference:
            assert paused['view'][0]==before['view'][0]
            assert paused['view'][1]-before['view'][1]==50
            assert (before['scale'],paused['scale'])==(512,720)
            changed += 1
        else:
            assert paused['position']==before['position'] and paused['view']==before['view']
            assert paused['scale']==before['scale']
    return changed


def verify(data, folder):
    """Verify local alignments, emitted cues and rendered surfaces offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder = Path(folder)
    assert data['loopbackOnly'] and data['world'] == 'depot'
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|SF-[0-9a-f]{8}',
                         json.dumps(data), re.I)
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    for key in ('archiveSha256','serverSha256','inventorySha256','revision'):
        assert re.fullmatch('[0-9a-f]{64}',data[key])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    assert [(r['team'],r['delay']) for r in data['rows']] == [(team,d) for d in DELAYS for team in TEAMS]
    firing = [19]*3 + [18]*4 + [33]
    active = [19]*2 + [18]*4 + [33]*2
    loaded = [11,10,10,9,8,7,12,11]
    names = {19:'m4a4',18:'five-seven',33:'ak-47'}
    stages = [(19,'M4A4',[12,24,0]),(18,'Five-SeveN',[10,20,3]),(33,'AK-47',[12,24,7])]
    assert data['reference'] is (data['commit']==BASELINE)
    frames = changed = jumps = 0
    sprites = {}
    delays = []
    for row in data['rows']:
        team, delay = row['team'], row['delay']
        assert row['sound'] == [65,False,False,False]
        assert len(row['actor']['delays']) == 2 and row['peer']['delays'] == []
        for i,(visible,next_slot,pulse,count,elapsed,paused) in enumerate(row['actor']['delays']):
            assert (visible,next_slot,pulse) == (stages[i][1],stages[i+1][0],(3,7)[i])
            assert count >= 2 and elapsed >= delay-2 and paused is (delay > 500)
            delays.append(elapsed)
        for role in ('actor','peer'):
            r, carrier = row[role], role=='actor'
            owner = team if carrier else TEAMS[1-TEAMS.index(team)]
            jumps += check_views(r['views'],team,role,data['reference'],delay,folder)
            assert r['misses'] == r['equips'] == 0
            assert r['audio'] == [[kind,n,slot,carrier] for n,slot in enumerate(firing,1)
                                  for kind in ('pulse','long-hit')]
            expected = [[0,19,19,12]]
            for n,(slot,ammo) in enumerate(zip(active,loaded),1):
                expected.append([n,slot,slot if carrier else 19,ammo if carrier else 12])
            assert r['draws'] == expected and len(r['shots']) == 8
            for n,shot in enumerate(r['shots'],1):
                slot, held = firing[n-1],active[n-1]
                promoted = slot != held
                assert shot['use'] == [n,slot,names[slot],'hit',held,loaded[n-1]]
                assert shot['shot'] == [n,slot,True,True,True,not (carrier or promoted)]
                for key in ('emission','source','active','endpoint','target'):
                    assert len(shot[key])==3 and all(type(x) is int for x in shot[key])
                assert shot['endpoint'] == shot['target'] == row['peer']['shots'][n-1]['target']
                assert shot['emission'] == shot['source']
                assert (shot['emission'] != shot['active']) == promoted
                assert shot['drawn'] > 0 and shot['moved'] == 0
                first = shot['initial']
                # The rAF timestamp can precede the event timestamp when
                # the packet lands during that frame. The renderer clamps at 0.
                assert max(0,first['age']) < 220 and first['faces'] >= 16
                assert first['anchor'] is (carrier and not promoted)
                if first['anchor']:
                    assert first['carrier'] == first['from']
                else:
                    assert first['carrier'] is None
                if promoted:
                    assert first['from'] == shot['emission']
            assert len(r['steps']) == 3
            spawn = r['steps'][0]['spawn']
            for i,step in enumerate(r['steps']):
                stage = i if carrier else 0
                assert (step['slot'],step['name'],step['ammo']) == stages[stage]
                assert step['stage'] == f'{stage+1}/3' and step['finish'] is None
                assert step['spawn'] == spawn + (0 if carrier else i)
                assert step['actual'] == step['expected']
                assert step['image'] == f'{team}-{delay}-{role}-{i}.webp'
                path = folder / step['image']
                assert digest(path) == step['sha256'] and path.read_bytes()[8:12] == b'WEBP'
            assert sum(s['frames'] for s in r['surfaces']) == r['frames']
            assert sum(s['frames'] for s in r['surfaces'] if not s['first']) == r['changedFrames']
            # A resized hint can change the available canvas height and
            # select a new scale. Compare each hand with art for that size.
            groups = []
            base_view = r['surfaces'][0]['view']
            for surface in r['surfaces']:
                slot,scale = surface['slot'],surface['scale']
                w,h = surface['view']
                assert min(w,h)>0 and surface['frames']>0
                assert scale == (512 if min(w*.48,h*.76)<400 else 720)
                sha = surface['actual']
                assert re.fullmatch('[0-9a-f]{64}',sha) and surface['expected']==sha
                assert sprites.setdefault((owner,slot,scale),sha)==sha
                key = (slot,surface['spawn'])
                if not groups or key!=groups[-1][:2]:
                    assert surface['first']
                    groups.append((slot,surface['spawn'],sha))
                if surface['view'] != base_view:
                    assert data['reference'] and carrier and delay>500 and surface['paused']
                    changed += surface['frames']
            assert groups == [(s['slot'],s['spawn'],s['actual']) for s in r['steps']]
            frames += r['frames']
    assert len(set(sprites.values())) == len(sprites) >= 6
    assert jumps == (4 if data['reference'] else 0)
    return dict(rooms=4,promotions=8,shots=32,observedTraces=64,pulseCues=64,hitCues=64,
                frames=frames,resizedFrames=changed,canvasJumps=jumps,delaysMs=delays,images=48)


def run(game, receipt, out):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment, local_game, hashes
    inventory = game/'SHA256SUMS'
    assert digest(inventory) == receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll') == receipt['serverSha256']
    assert hashes(game) == dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                                SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    rows = []
    with TemporaryDirectory(dir=out) as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            for delay in DELAYS:
                for side in (0,1):
                    rows.append(trial(browser,f'http://127.0.0.1:{server.port}',out,receipt,side,delay))
            return dict(reference=receipt['commit']==BASELINE,commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        inventorySha256=receipt['inventorySha256'],loopbackOnly=True,world='depot',
                        revision=receipt['worlds']['depot'],chrome=browser.version,rows=rows)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--reference',action='store_true')
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    receipt = json.loads(args.receipt.read_bytes())
    assert args.reference is (receipt['commit']==BASELINE)
    report = run(args.game.resolve(),receipt,args.out.resolve())
    print(verify(report,args.out))
    save(args.out/'summary.json',report)
