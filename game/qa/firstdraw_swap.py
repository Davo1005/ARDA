"""Observe first painted rifle frames under a 2 GB device hint with and without worker support."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re


PRIOR = 'a31ef522edcc3dce70f9e5b118ad591fdccd3930'
SLOTS = [27, 22, 33, 29]
CAPACITY = {27: 5, 22: 14, 33: 12, 29: 15}

# Observe the image buffer the app actually receives and its eventual canvas.
# No frames, server messages, input, or worker responses are manufactured.
AUDIT = """async()=>{
  Object.defineProperty(navigator,'deviceMemory',{get:()=>2,configurable:true});
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const tracked=[27,22,33,29];
  const mode='MODE';
  const audit=window.prep={blocked:[],sent:[],received:[],wrong:0,mode};
  const images=new WeakMap(),prepared=new WeakMap();
  const proto=CanvasRenderingContext2D.prototype,put=proto.putImageData;
  proto.putImageData=function(data){
    const entry=images.get(data.data.buffer);
    if(entry)prepared.set(this.canvas,entry);
    return put.apply(this,arguments);
  };
  const Native=Worker;
  window.Worker=class extends Native{
    constructor(url,opts){
      const kind=String(url).match(/(equip|reload)-worker[.]js/)?.[1];
      if(kind&&mode==='fallback'){
        audit.blocked.push(kind);
        throw new DOMException('No worker','SecurityError');
      }
      super(url,opts);
      if(!kind)return;
      let current;
      this.postMessage=function(job){
        current=[kind,job.slot,job.team,job.scale];
        if(tracked.includes(job.slot))audit.sent.push(current);
        return Native.prototype.postMessage.apply(this,arguments);
      };
      this.addEventListener('message',({data})=>{
        if(!current||!tracked.includes(current[1]))return;
        if(!data){audit.wrong++;return}
        audit.received.push(current);
        for(const item of (kind==='equip'?[data.image]:Object.values(data)))
          images.set(item.pixels.buffer,current);
      });
    }
  };
  const same=(a,b)=>String(a)===String(b);
  const stats=p=>[p.activeSlot,p.pulseSequence,p.longAmmo.loaded,p.longAmmo.reserve,
                  !!p.longAmmo.reloading,p.longAmmo.reloadCompletedSequence];
  const draw=HeldDeviceView.prototype.draw,render=ArenaView.prototype.render;
  let q,photos,sources,painted;
  window.beginSwap=()=>{
    photos=window.shots={};
    sources=new Map();
    q=window.swap={team:mine.team,memory:navigator.deviceMemory,frames:0,wrong:0,
      first:[],states:[],split:[],cumulative:[],motion:[],art:{},at:{}};
  };
  HeldDeviceView.prototype.draw=function(ctx,p,now,light,recoil,frame){
    if(!q||ctx.canvas.id!=='arena-view'||!tracked.includes(p.activeSlot))
      return draw.apply(this,arguments);
    const paints=[],original=ctx.drawImage;
    ctx.drawImage=function(image){paints.push(image);return original.apply(this,arguments)};
    try{return draw.apply(this,arguments)}
    finally{
      ctx.drawImage=original;
      const slot=p.activeSlot,s=frame.sprite,n=q.frames+1;
      const tag=prepared.get(s.surface);
      if(!s.gun||p.team!==q.team||p.id!==mine.id||!same(stats(p),stats(mine)))q.wrong++;
      if(tag&&!same(tag,['equip',slot,p.team,s.scale]))q.wrong++;
      if(q.first.at(-1)?.[0]!==slot)
        q.first.push([slot,n,s.scale,!!tag,state.inputTimeMs,!!s.reloadLayers]);
      if(!sources.has(slot))sources.set(slot,{sprite:s,skin:skinForPlayerDevice(p)});
      if(sources.get(slot).sprite.surface!==s.surface)q.wrong++;
      if(paints.length===3){
        const {magazine,receiver,support}=s.reloadLayers();
        if(!p.longAmmo.reloading||paints[0]!==magazine||paints[1]!==receiver||paints[2]!==support)
          q.wrong++;
        const built=paints.map(item=>prepared.get(item));
        if(built.some(v=>v&&!same(v,['reload',slot,p.team,s.scale])))q.wrong++;
        q.split.push([slot,n,p.longAmmo.reloadRemainingMs,built.filter(Boolean).length]);
      }else if(paints.length!==1||paints[0]!==s.surface)q.wrong++;
      if(recoil>0)q.motion.push([slot,p.pulseSequence,Math.round(recoil*1000)]);
      painted=slot;
    }
  };
  ArenaView.prototype.render=function(p,all,yaw,t,active){
    painted=null;
    const result=render.apply(this,arguments);
    if(!q||!active||this.canvas.id!=='arena-view'||!tracked.includes(p.activeSlot))return result;
    q.frames++;
    if(painted!==p.activeSlot||document.hidden||state.activeCount!==2||state.heldCount||
      state.players.some(x=>x.isBot)||state.phase!=='playing')q.wrong++;
    const row=stats(p);
    if(!same(row,q.states.at(-1))){
      q.states.push(row);
      q.cumulative.push([q.frames,state.inputTimeMs,p.longAmmo.accuracy,position(p)]);
    }
    const save=name=>{
      if(photos[name])return;
      q.at[name]=[row,q.frames];
      photos[name]=this.canvas.toDataURL('image/webp',.91).split(',')[1];
    };
    if(p.pulseSequence===1&&p.longAmmo.accuracy==='moving'&&optic.last.motion>0)save('moving');
    if(p.longAmmo.reloading&&p.longAmmo.reloadRemainingMs/p.longAmmo.reloadDurationMs<.58)
      save('reload'+p.pulseSequence);
    return result;
  };
  window.endSwap=async()=>{
    const r={...q,...audit,wrong:q.wrong+audit.wrong,errors:trialErrors,visibility,actions,cues,leaks};
    q=null;
    async function fingerprint(canvas){
      const {width:w,height:h}=canvas,ctx=canvas.getContext('2d');
      const pixels=ctx.getImageData(0,0,w,h).data;
      const hash=await crypto.subtle.digest('SHA-256',pixels);
      return Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join('');
    }
    // Render independently after play to avoid warming any measured first hand.
    for(const [slot,{sprite,skin}] of sources){
      const ref=heldFirearm(selectedProp(slot,skin,0),slot,r.team,sprite.scale);
      r.art[slot]=[await fingerprint(sprite.surface),await fingerprint(ref.surface)];
    }
    return r;
  };
}"""


def exercise(game, away, peer, out, mode):
    from anchor_tabs import key, mouse
    from lastseat_browser import DEFAULT, IDENTITY, SETTINGS

    seats = [p.read(IDENTITY) for p in (game, peer)]
    team = game.read('mine.team')
    for p in (game, peer):
        if p.read("!document.getElementById('released').hidden"):
            p.click('resume')
        p.read("document.getElementById('arena-view').focus()")
        p.wait("!document.hidden&&document.activeElement.id==='arena-view'&&mine.weaponReady")
        p.read('resetChecks()')

    def switch(slot):
        game.click('loadout-toggle')
        for down in (True, False):
            mouse(game, f'#loadout-options [data-slot="{slot}"]', 'left', down)
        game.wait(f'optic.last.slot==={slot}&&swap.first.at(-1)?.[0]==={slot}')

    def round_trip(slot, n):
        switch(slot)
        game.wait('mine.weaponReady')
        if n == 1:
            key(game, 'KeyW')
            game.wait("mine.longAmmo.accuracy==='moving'")
        key(game, 'Space')
        key(game, 'Space', False)
        game.wait(f'optic.last.sequence==={n}')
        if n == 1:
            game.wait('swap.at.moving')
            key(game, 'KeyW', False)
        game.wait('mine.weaponReady')
        for kind in ('keyDown', 'keyUp'):
            game.send('Input.dispatchKeyEvent', type=kind, code='KeyR', key='r', windowsVirtualKeyCode=82)
        peer.wait(f'rival.activeSlot==={slot}&&rival.longAmmo.reloading')
        game.wait(f'swap.states.at(-1)[5]===1&&mine.activeSlot==={slot}&&mine.weaponReady')
        peer.wait(f'rival.longAmmo.reloadCompletedSequence===1&&rival.longAmmo.loaded==={CAPACITY[slot]}')

    if mode == 'prepared':
        game.wait("new Set(prep.received.filter(s=>s[0]==='equip').map(s=>s[1])).size===4")
    game.read('beginSwap()')
    for slot in SLOTS:
        switch(slot)
    guns = [27, 29] if team == 'cyan' else [22, 33]
    for n, slot in enumerate(guns, 1):
        round_trip(slot, n)
    assert [p.read(IDENTITY) for p in (game, peer)] == seats
    assert all(p.read('(' + SETTINGS + ')()') == DEFAULT for p in (game, peer))
    row = game.read('endSwap()')
    row.update(images={}, sameSeats=True,
               peer=peer.read('[rival.pulseSequence,cues,actions,trialErrors]'))
    for tag in row['at']:
        path = out / f'{mode}-{team}-{tag}.webp'
        path.write_bytes(b64decode(game.read(f'shots.{tag}'), validate=True))
        row['images'][path.name] = sha256(path.read_bytes()).hexdigest()
    print(mode, team, row['frames'], 'frames,', len(row['split']), 'split,', row['wrong'],
          'wrong, first', row['first'], flush=True)
    return row


def check_row(row, prior):
    assert row['memory'] == 2 and row['sameSeats']
    assert not row['errors'] and not row['wrong'] and not row['visibility'] and not row['leaks']
    prepared = row['mode'] == 'prepared'
    team = row['team']
    guns = [27, 29] if team == 'cyan' else [22, 33]
    split = set(SLOTS) - ({29} if prior else set())
    assert [v[0] for v in row['first']] == SLOTS + guns
    assert row['first'][0][1] == 1
    assert row['first'][3][4] - row['first'][0][4] < 800
    scale, = {v[2] for v in row['first']}
    assert scale in (512, 720)
    for event, index in zip(row['first'], (0, 1, 2, 3, 4, 8)):
        slot, n, _, warmed, tick, layered = event
        assert row['cumulative'][index][:2] == [n, tick]
        assert warmed is prepared and layered is (slot in split)
    if prepared:
        assert not row['blocked'] and row['sent'] == row['received']
        assert all(e[2:] == [team, scale] for e in row['sent'])
        assert sorted(e[1] for e in row['sent'] if e[0] == 'equip') == sorted(SLOTS)
        assert set(e[1] for e in row['sent'] if e[0] == 'reload') <= split
    else:
        assert set(row['blocked']) == {'equip', 'reload'} and not row['sent'] and not row['received']
    states = [[s, 0, CAPACITY[s], CAPACITY[s]*2, False, 0] for s in SLOTS]
    actions = [['equip', s] for s in SLOTS]
    for n, slot in enumerate(guns, 1):
        cap = CAPACITY[slot]
        states.extend([[slot, n-1, cap, 2*cap, False, 0], [slot, n, cap-1, 2*cap, False, 0],
                       [slot, n, cap-1, 2*cap, True, 0], [slot, n, cap, 2*cap-1, False, 1]])
        actions.extend([['equip', slot], ['pulse', slot], ['reload', slot]])
    assert row['states'] == states and row['actions'] == actions
    cues = ['swap']*4 + ['swap', 'pulse', 'long-reload-complete']*2
    assert row['cues'] == [[kind, True, .65] for kind in cues]
    assert row['peer'] == [2, [[kind, False, .65] for kind in cues], [], 0]
    assert list(dict.fromkeys((s, n) for s, n, _ in row['motion'])) == [(guns[0], 1), (guns[1], 2)]
    timeline = row['cumulative']
    assert len(timeline) == len(states)
    for field in (0, 1):
        values = [v[field] for v in timeline]
        assert values == sorted(set(values)) and values[0] > 0
    assert timeline[-1][0] <= row['frames']
    assert timeline[5][2] == 'moving' and timeline[9][2] == 'steady'
    assert timeline[4][3] != timeline[6][3]
    assert list(dict.fromkeys(s[0] for s in row['split'])) == [g for g in guns if g in split]
    frames = [s[1] for s in row['split']]
    assert frames == sorted(set(frames))
    for slot, frame, remaining, from_worker in row['split']:
        i = 6 if slot == guns[0] else 10
        assert timeline[i][0] <= frame < timeline[i+1][0] and remaining > 0
        assert from_worker == (3 if prepared else 0)
    assert set(row['at']) == {'moving', 'reload1', 'reload2'}
    for key, index in (('moving', 5), ('reload1', 6), ('reload2', 10)):
        state, frame = row['at'][key]
        assert state == states[index] and timeline[index][0] <= frame < timeline[index+1][0]
        assert (frame in frames) is (key != 'moving' and state[0] in split)
    assert set(row['art']) == set(map(str, SLOTS))
    for held, reference in row['art'].values():
        assert held == reference and re.fullmatch('[a-f0-9]{64}', held)
    assert len({v[0] for v in row['art'].values()}) == len(SLOTS)


def verify(data, folder):
    """Reconcile first frames, worker submissions, ammo, sounds and artwork offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    private = (r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|'
               r'password|localhost|cookie|token|Copper|Willow|SA-[0-9a-f]{8}')
    assert not re.search(private, json.dumps(data), re.I)
    assert data['world'] == 'yerevan' and data['loopbackOnly'] and data['reference'] is (data['commit'] == PRIOR)
    assert data['settings'] == [65, False, False, False]
    assert re.fullmatch('[a-f0-9]{40}', data['commit']) and re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    for key in ('archiveSha256', 'serverSha256', 'inventorySha256', 'revision'):
        assert re.fullmatch('[a-f0-9]{64}', data[key])
    assert [(r['mode'], r['team']) for r in data['rows']] == [
        (m, t) for m in ('prepared', 'fallback') for t in ('cyan', 'amber')]
    frames = split = images = 0
    for row in data['rows']:
        check_row(row, data['reference'])
        frames += row['frames']
        split += len(row['split'])
        assert set(row['images']) == {f"{row['mode']}-{row['team']}-{name}.webp" for name in row['at']}
        for name, stamp in row['images'].items():
            raw = (Path(folder)/name).read_bytes()
            assert sha256(raw).hexdigest() == stamp and raw[:4] == b'RIFF' and raw[8:12] == b'WEBP'
            images += 1
    for a, b in zip(data['rows'][:2], data['rows'][2:]):
        assert a['art'] == b['art']
    return dict(teams=2, shots=8, moving=4, completed=8, prepared=12, fallback=12,
                frames=frames, splitFrames=split, wrongFrames=0, images=images)


if __name__ == '__main__':
    from shiftfire_sound import run
    parser = ArgumentParser(description=__doc__)
    for field in ('game', 'receipt', 'out'):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a new directory outside the game with assertions enabled.')
    receipt = json.loads(args.receipt.read_bytes())
    args.out.mkdir(parents=True)
    reports = []
    for mode in ('prepared', 'fallback'):
        reports.append(run(args.game.resolve(), receipt, receipt['commit'] == PRIOR,
                           observe=AUDIT.replace('MODE', mode), exercise=lambda *p: exercise(*p, args.out, mode)))
    data, other = reports
    assert all(data[k] == other[k] for k in data if k != 'rows')
    data['rows'] += other['rows']
    data.update(world='yerevan', loopbackOnly=True, inventorySha256=receipt['inventorySha256'],
                serverSha256=receipt['serverSha256'], settings=[65, False, False, False])
    data['rows'].sort(key=lambda r: (r['mode'] != 'prepared', r['team'] != 'cyan'))
    print(verify(data, args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data, separators=(',', ':'))+'\n').encode())
