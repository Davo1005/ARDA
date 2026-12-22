"""Pair two Chrome clients through a delayed scoped AWP shot and an interrupted reload."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from time import sleep

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mixedfire_tabs import WATCH


# Reuse the authentic WebSocket queue, trace recorder and trusted tab events.
# Observe states where the game applies them, independently of arrival.
AUDIT = """async()=>{
  await (""" + WATCH + """)();
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const feedback=LongEmitterFeedback.prototype;
  const update=feedback.update,present=feedback.presentPeers;
  const render=ArenaView.prototype.render,draw=HeldDeviceView.prototype.draw;
  let q,id,local,current;
  const stats=p=>{
    const a=p.longAmmo;
    return [p.activeSlot,p.pulseSequence,a?.loaded??null,a?.reserve??null,!!a?.reloading,
            a?.reloadStartedSequence??0,a?.reloadCompletedSequence??0];
  };
  const round=v=>Math.round(v*1000);
  window.startPair=watch=>{
    beginMixed(watch);
    id=watch?rival.id:mine.id;
    local=!watch;
    current=stats(watch?rival:mine);
    q=window.pair={states:[],draws:[],layers:[],optics:[],muzzles:[],wrong:0,initial:current};
  };
  feedback.update=function(packet,self,audio,now,skip){
    const result=update.apply(this,arguments);
    if(q){
      const p=packet.players.find(p=>p.id===id);
      const a=p.longAmmo;
      if(packet.phase!=='playing'||packet.activeCount!==2||packet.heldCount||packet.players.some(p=>p.isBot))q.wrong++;
      if(p.activeSlot===27&&(a.capacity!==5||a.cadenceMs!==820||a.reloadDurationMs!==1780||a.automatic))q.wrong++;
      const row=stats(p);
      if(String(current)!==String(row)){
        if(row[1]!==current[1]){
          const use=p.lastLongUse;
          if(use?.pulseSequence!==row[1]||use.sourceId!==id||use.slot!==27||use.outcome!=='miss')q.wrong++;
        }
        q.states.push([packet.inputTimeMs,row,!!skip]);
        current=row;
      }
    }
    return result;
  };
  feedback.presentPeers=function(peers,now){
    const pending=q?this.shots.filter(s=>s.pendingPeer&&s.sourceId===id):[];
    const result=present.apply(this,arguments);
    for(const shot of pending){
      const p=peers.find(p=>p.id===id);
      q.muzzles.push([stats(p),shot.from.map(round),this.tipAt(p,now).map(round)]);
    }
    return result;
  };
  HeldDeviceView.prototype.draw=function(ctx,p,now,light,recoil,frame){
    if(!q||!local||ctx.canvas.id!=='arena-view'||p.id!==id||p.activeSlot!==27)
      return draw.apply(this,arguments);
    const paints=[],original=ctx.drawImage;
    ctx.drawImage=function(image,x,y,...rest){
      paints.push([image,x,y]);
      return original.apply(this,arguments);
    };
    try{return draw.apply(this,arguments)}
    finally{
      ctx.drawImage=original;
      if(!frame?.sprite?.gun)q.wrong++;
      if(paints.length===3){
        const {receiver,magazine,support}=frame.sprite.reloadLayers();
        const [m,r,s]=paints;
        if(!p.longAmmo.reloading||m[0]!==magazine||r[0]!==receiver||s[0]!==support)q.wrong++;
        const unit=frame.unit;
        const dy=(m[2]-frame.y)/unit-frame.sprite.reloadLayout.magazineTop;
        q.layers.push([p.longAmmo.reloadStartedSequence,p.longAmmo.reloadRemainingMs,
          round(dy),round((s[1]-r[1])/unit),round((s[2]-r[2])/unit)]);
      }else if(paints.length!==1||paints[0][0]!==frame.sprite.surface)q.wrong++;
    }
  };
  ArenaView.prototype.render=function(player,all,yaw,now,active){
    const result=render.apply(this,arguments);
    if(!q||!active||this.canvas.id!=='arena-view'||document.hidden)return result;
    const p=local?player:all.find(p=>p.id===id);
    const row=stats(p);
    if(String(row)!==String(current))q.wrong++;
    if(String(q.draws.at(-1))!==String(row))q.draws.push(row);
    if(local&&this.scoped&&optic.last.motion>0)
      q.optics.push([p.pulseSequence,round(optic.last.motion),optic.last.draws,optic.last.cross.length]);
    return result;
  };
  window.checkPair=()=>{
    const tab=inspectTab();
    const reload=document.getElementById('reload-device'),a=mine.longAmmo;
    const hud=mine.activeSlot===35?reload.hidden:!reload.hidden&&
      reload.textContent.includes(a.loaded+'/'+a.capacity+' +'+a.reserve);
    return {player:current,draw:q.draws.at(-1),lens:tab.lens,audio:tab.audio,hud,
            scoped:document.getElementById('stage').hasAttribute('data-scoped'),
            released:!document.getElementById('released').hidden,
            delayed:document.getElementById('control-hint').textContent.includes('Connection delayed'),
            status:tab.status};
  };
  window.endPair=()=>{
    const result={...finishMixed(),...q,edges};
    q=null;
    return result;
  };
}"""


def exercise(game, away, peer, out):
    from anchor_tabs import key, mouse
    from lastseat_browser import DEFAULT, IDENTITY, SETTINGS

    seats = [p.read(IDENTITY) for p in (game, peer)]
    team = peer.read('mine.team')
    views, images = {}, {}

    def select():
        peer.click('loadout-toggle')
        for down in (True, False):
            mouse(peer, '#loadout-options [data-slot="27"]', 'left', down)
        peer.wait("mine.activeSlot===27&&mine.weaponReady&&optic.last.slot===27")
        game.wait('rival.activeSlot===27&&rival.weaponReady')

    def aim(active):
        mouse(peer, '#arena-view', 'right', active)
        peer.wait(f'optic.last.cross.length==={4 if active else 0}')

    def fire(n):
        key(peer, 'Space')
        key(peer, 'Space', False)
        peer.wait(f'optic.last.sequence==={n}&&optic.last.cross.length===4')

    def tap(code):
        for kind in ('keyDown', 'keyUp'):
            peer.send('Input.dispatchKeyEvent', type=kind, code='Key'+code, key=code.lower(),
                      windowsVirtualKeyCode=ord(code))

    def snap(tag, p):
        views[tag] = p.read('checkPair()')
        path = out / f'{team}-{tag}.webp'
        raw = p.read("document.getElementById('arena-view').toDataURL('image/webp',.90).split(',')[1]")
        path.write_bytes(b64decode(raw, validate=True))
        images[path.name] = sha256(path.read_bytes()).hexdigest()

    for p in (game, peer):
        if p.read("!document.getElementById('released').hidden"):
            p.click('resume')
        p.read("document.getElementById('arena-view').focus()")
        p.wait("!document.hidden&&document.activeElement.id==='arena-view'&&mine.weaponReady")
    select()
    sleep(.28)
    for p in (game, peer):
        p.read('resetChecks()')
        p.read('startPair(' + ('true' if p is game else 'false') + ')')
        p.wait('pair.draws.length>0')
    snap('before', peer)
    away.send('Page.bringToFront')
    game.wait('document.hidden')
    aim(True)
    fire(1)
    game.wait('mix.received.length===1')
    snap('first', peer)
    tap('R')
    peer.wait('mine.longAmmo.reloading')
    aim(False)
    peer.wait('mine.longAmmo.reloadRemainingMs<1080')
    snap('interrupt', peer)
    tap('K')
    peer.wait('optic.last.slot===35')
    snap('knife', peer)
    sleep(1.10)
    game.send('Page.bringToFront')
    game.wait("!document.hidden&&checkPair().delayed")
    snap('waiting', game)
    game.read('flushMixed()')
    game.wait('pair.draws.at(-1)[0]===35')
    snap('caught', game)
    print(team, 'caught', game.read('[mix.applied,mix.cues,pair.draws]'), flush=True)
    game.click('resume')
    select()
    peer.wait("state.inputTimeMs-pair.states[1][0]>1850")
    game.wait('pair.draws.at(-1)[0]===27')
    sleep(.25)
    snap('restored', peer)
    tap('R')
    peer.wait('mine.longAmmo.reloading&&mine.longAmmo.reloadRemainingMs<1060')
    game.wait('pair.draws.at(-1)[4]')
    snap('reload', peer)
    snap('watch', game)
    peer.wait('mine.longAmmo.reloadCompletedSequence===1&&mine.weaponReady&&pair.draws.at(-1)[6]===1')
    game.wait('pair.draws.at(-1)[6]===1')
    snap('complete', peer)
    aim(True)
    fire(2)
    snap('fresh', peer)
    game.wait('mix.received.length===2&&mix.traces.length>0')
    snap('live', game)
    sleep(.32)
    aim(False)
    peer.wait('mine.weaponReady')
    snap('ready', peer)
    assert [p.read(IDENTITY) for p in (game, peer)] == seats
    assert all(p.read('(' + SETTINGS + ')()') == DEFAULT for p in (game, peer))
    observer, source = [p.read('endPair()') for p in (game, peer)]
    for r in (source, observer):
        print(team, 'states', len(r['states']), 'draws', len(r['draws']), 'cues',
              [e[:3] for e in r['cues']], 'errors', r['wrong'],
              'split frames', len(r['layers']), 'scoped frames', len(r['optics']), flush=True)
    return dict(team=team, sameSeats=True, views=views, images=images, source=source, observer=observer)


# Slot, pulse, magazine, reserve, loading, reload starts, reload completions.
STATES = [
    [27, 0, 5, 10, False, 0, 0],
    [27, 1, 4, 10, False, 0, 0],
    [27, 1, 4, 10, True, 1, 0],
    [35, 1, None, None, False, 0, 0],
    [27, 1, 4, 10, False, 1, 0],
    [27, 1, 4, 10, True, 2, 0],
    [27, 1, 5, 9, False, 2, 1],
    [27, 2, 4, 9, False, 2, 1],
]
IMAGES = dict(before=0, first=1, interrupt=2, knife=3, waiting=0, caught=3, restored=4,
              reload=5, watch=5, complete=6, fresh=7, live=7, ready=7)


def check_timing(row):
    actor, view = row['source'], row['observer']
    first, second = view['received']
    hidden, shown = view['changes']
    assert hidden == [True, hidden[1], 0, 0, 0] and shown == [False, shown[1], 65, 0, 0]
    assert first[3:] == [True, True] and second[3:] == [False, False]
    assert hidden[1] <= first[2] < shown[1] < view['flush'] <= view['done'] < second[2]
    assert shown[1] - first[2] >= 1000 and view['batch'] >= 2
    assert view['prior'][:3] == [0, 0, 0] and view['after'] == [1, 0, 0, view['prior'][3]]
    assert view['flush'] <= view['applied'][0][2] <= view['done']
    assert view['applied'][1][2] > view['done']
    timestamps = [s[0] for s in actor['states']]
    assert timestamps == sorted(timestamps) == [s[0] for s in view['states']]
    assert 0 < timestamps[2]-timestamps[1] < 1780
    assert timestamps[4]-timestamps[1] >= 1780
    assert timestamps[5]-timestamps[4] >= 1780
    assert timestamps[6]-timestamps[0] >= 820
    return view['flush'] - first[2]


def check_traffic(report, local):
    assert not report['errors'] and not report['wrong'] and not report['leaks']
    assert report['roster'] == [2, 0] and report['initial'] == STATES[0]
    assert report['final'] == [2, 27, 4, 9]
    assert [s[1] for s in report['states']] == STATES[1:]
    assert [s[2] for s in report['states']] == ([False]*7 if local else [True]*3 + [False]*4)
    assert report['visibility'] == ([] if local else [True, False])
    assert report['draws'] == (STATES if local else STATES[:1] + STATES[3:])
    assert [r[0] for r in report['received']] == [1, 2]
    assert [r[:2] for r in report['received']] == [r[:2] for r in report['applied']]
    assert [r[3:] for r in report['applied']] == [[not local, local], [False, True]]
    if local:
        assert all(r[3:] == [False, False] for r in report['received'])
        assert not report['changes']
    events = [('pulse', 1, 27), ('swap', 1, 35), ('swap', 1, 27),
              ('long-reload-complete', 1, 27), ('pulse', 2, 27)]
    if not local:
        events = events[2:]
    assert [c[:-1] for c in report['cues']] == [[*e, True, True, False, 65] for e in events]
    assert report['sound'] == [[cue, local, .65] for cue, _, _ in events]
    assert report['cues'][-1][-1] >= report['received'][1][2]
    assert report['actions'] == ([['pulse', 27], ['reload', 27], ['equip', 35], ['equip', 27],
                                   ['reload', 27], ['pulse', 27]] if local else [])

    def tap(code):
        return [['keydown', code, False], ['keyup', code, False]]

    aim = [['mousedown', 'right']] + tap('Space')
    up = [['mouseup', 'right']]
    expected = aim + tap('KeyR') + up + tap('KeyK') + tap('KeyR') + aim + up
    assert report['edges'] == (expected if local else [['resume', 1]])


def check_rendering(row):
    assert set(row['views']) == set(IMAGES)
    rifle = 'AWP \u00b7 Hold right mouse to scope'
    for tag, index in IMAGES.items():
        sample = row['views'][tag]
        assert sample['player'] == sample['draw'] == STATES[index]
        assert sample['audio'] == [65, 0] and sample['hud']
        assert sample['released'] is (tag in ('waiting', 'caught'))
        assert sample['delayed'] is (tag == 'waiting')
        scoped = tag in ('first', 'fresh')
        assert sample['scoped'] is scoped
        slot, pulse = STATES[index][:2]
        if tag in ('waiting', 'caught', 'watch', 'live'):
            slot, pulse = (19, 0) if row['team'] == 'amber' else (27, 2)
        assert sample['lens'] == [slot, pulse, int(not scoped), True, True]
        if scoped:
            assert sample['status'] in ('Fired', 'AWP \u00b7 3\u00d7')
        else:
            label = 'Connection delayed' if tag == 'waiting' else 'Ready' if slot == 19 else rifle
            if tag == 'knife':
                label = 'Knife ready'
            if tag in ('interrupt', 'reload'):
                label = 'Reloading'
            assert sample['status'] == label

    src, peer = row['source'], row['observer']
    assert not src['muzzles'] and not peer['layers'] and not peer['kick'] and not peer['optics']
    assert list(dict.fromkeys(r[0] for r in src['optics'])) == [1, 2]
    assert all(kick > 0 and draws == 0 and cross == 4 for _, kick, draws, cross in src['optics'])
    for report, pulses in ((src, [1, 2]), (peer, [2])):
        traces = report['traces']
        assert list(dict.fromkeys(r[0] for r in traces)) == pulses
        assert all(faces > 0 and slot == 27 and not anchored for _, _, faces, slot, anchored, _, _ in traces)
        indices = [r[5] for r in traces]
        assert indices == sorted(set(indices)) and 0 < indices[0] <= indices[-1] <= report['frames']
        for seq in pulses:
            ages = [max(0, r[1]) for r in traces if r[0] == seq]
            assert ages == sorted(ages) and ages[-1] < 230
    muzzle, = peer['muzzles']
    assert muzzle[0] == STATES[-1] and muzzle[1] == muzzle[2] and len(muzzle[1]) == 3
    first = peer['traces'][0]
    assert max(0, first[1]) < 85 and first[-1] >= peer['received'][1][2]
    assert list(dict.fromkeys(m[0] for m in src['layers'])) == [1, 2]
    for n in (1, 2):
        layers = [sample for sample in src['layers'] if sample[0] == n]
        remaining = [v[1] for v in layers]
        assert remaining == sorted(remaining, reverse=True) and 0 <= remaining[-1] < remaining[0] <= 1780
        assert all(0 <= s[2] <= 1000 for s in layers)
        assert max(s[2] for s in layers) >= 200
        assert any(x or y for _, _, _, x, y in layers)
        if n == 2:
            assert layers[-1][2] == 0 and remaining[-1] < 650


def verify(data, folder):
    """Recheck paired states, rendered optics, magazine motion and evidence offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    private = (r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|'
               r'password|localhost|cookie|token|Copper|Willow|SA-[0-9a-f]{8}')
    assert not re.search(private, json.dumps(data), re.I)
    assert data['world'] == 'yerevan' and data['loopbackOnly'] and not data['reference']
    assert data['settings'] == [65, False, False, False]
    assert re.fullmatch('[a-f0-9]{40}', data['commit']) and re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    for key in ('archiveSha256', 'serverSha256', 'inventorySha256', 'revision'):
        assert re.fullmatch('[a-f0-9]{64}', data[key])
    assert [r['team'] for r in data['rows']] == ['cyan', 'amber']
    delays = []
    frames = split = images = 0
    for row in data['rows']:
        assert row['sameSeats']
        delays.append(check_timing(row))
        for role in ('source', 'observer'):
            check_traffic(row[role], role == 'source')
            frames += row[role]['frames']
        check_rendering(row)
        split += len(row['source']['layers'])
        assert set(row['images']) == {f"{row['team']}-{name}.webp" for name in IMAGES}
        for name, stamp in row['images'].items():
            raw = (Path(folder)/name).read_bytes()
            assert sha256(raw).hexdigest() == stamp and raw[:4] == b'RIFF' and raw[8:12] == b'WEBP'
            images += 1
    return dict(teams=2, shots=4, interrupted=2, completed=2, delayMs=delays, frames=frames,
                splitFrames=split, freshTraces=2, lateCues=0, oldTraces=0, images=images)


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
    data = run(args.game.resolve(), receipt, False, observe=AUDIT, exercise=lambda *p: exercise(*p, args.out))
    data.update(world='yerevan', loopbackOnly=True, inventorySha256=receipt['inventorySha256'],
                serverSha256=receipt['serverSha256'], settings=[65, False, False, False])
    data['rows'].sort(key=lambda row: row['team'] != 'cyan')
    print(verify(data, args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data, separators=(',', ':'))+'\n').encode())
