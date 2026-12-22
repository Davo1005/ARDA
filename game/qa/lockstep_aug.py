"""Exercise the held AUG, firing and magazine change in both seats of a Chrome room."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
from time import sleep


PRIOR = '49f80679db2501881589623b16d8251e50a8dd50'

# Capture the actual canvas submissions. Keep only the world, never the DOM or room.
AUDIT = """async()=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const render=ArenaView.prototype.render,draw=HeldDeviceView.prototype.draw;
  const update=LongEmitterFeedback.prototype.update;
  let q,last,sprite,images,geometry;
  const round=x=>Math.round(x*1000);
  const stats=p=>{
    const a=p.longAmmo;
    return [p.activeSlot,p.pulseSequence,a.loaded,a.reserve,a.reloading,
            a.reloadStartedSequence,a.reloadCompletedSequence];
  };
  window.beginAug=()=>{
    q=window.aug={states:[],draws:[],layers:[],solid:0,frames:0,at:{},kick:[],wrong:0};
    images=window.augImages={};
    geometry=[];
    sprite=null;
    last=null;
  };
  LongEmitterFeedback.prototype.update=function(packet,self,audio,now,skip){
    const result=update.apply(this,arguments);
    if(q){
      const p=packet.players.find(p=>p.id===mine.id),a=p.longAmmo;
      if(packet.phase!=='playing'||packet.activeCount!==2||packet.heldCount||
          packet.players.some(p=>p.isBot)||skip)q.wrong++;
      const row=stats(p);
      if(String(last)!==String(row)){
        if(last&&row[1]!==last[1]){
          const u=p.lastLongUse;
          if(u?.sourceId!==p.id||u.pulseSequence!==row[1]||u.slot!==22||u.outcome!=='miss')q.wrong++;
        }
        q.states.push([packet.inputTimeMs,row,[a.capacity,a.cadenceMs,a.reloadDurationMs,a.automatic]]);
        last=row;
      }
    }
    return result;
  };
  HeldDeviceView.prototype.draw=function(ctx,p,now,light,recoil,frame){
    if(!q||ctx.canvas.id!=='arena-view')return draw.apply(this,arguments);
    const paints=[],original=ctx.drawImage;
    ctx.drawImage=function(image,x,y){
      paints.push([image,x,y,arguments[3],arguments[4],ctx.getTransform()]);
      return original.apply(this,arguments);
    };
    try{return draw.apply(this,arguments)}
    finally{
      ctx.drawImage=original;
      if(!frame?.sprite?.gun||p.activeSlot!==22||p.id!==mine.id)q.wrong++;
      if(!sprite)sprite=frame.sprite;
      if(frame.sprite.surface!==sprite.surface)q.wrong++;
      if(recoil>0)q.kick.push([p.pulseSequence,round(recoil)]);
      if(paints.length===3){
        const {receiver,magazine,support}=sprite.reloadLayers();
        const [m,r,s]=paints;
        if(!p.longAmmo.reloading||m[0]!==magazine||r[0]!==receiver||s[0]!==support)q.wrong++;
        geometry.push(paints);
        const unit=frame.unit;
        const dx=(m[1]-frame.x)/unit-.375,dy=(m[2]-frame.y)/unit-sprite.reloadLayout.magazineTop;
        q.layers.push([q.frames+1,p.longAmmo.reloadRemainingMs,round(dx),round(dy),
                       round((s[1]-r[1])/unit),round((s[2]-r[2])/unit)]);
      }else if(paints.length===1&&paints[0][0]===sprite.surface)q.solid++;
      else q.wrong++;
    }
  };
  ArenaView.prototype.render=function(player,others,yaw,now,active){
    const result=render.apply(this,arguments);
    if(!q||!active||document.hidden||this.canvas.id!=='arena-view')return result;
    q.frames++;
    const row=stats(player),rem=player.longAmmo.reloadRemainingMs;
    if(last&&String(last)!==String(row))q.wrong++;
    if(String(q.draws.at(-1))!==String(row))q.draws.push(row);
    const hud=document.getElementById('reload-device');
    const snap=name=>{
      if(images[name])return;
      q.at[name]=[q.frames,row,rem,hud.textContent.includes(row[2]+'/14 +'+row[3])&&!hud.hidden];
      images[name]=this.canvas.toDataURL('image/webp',.93).split(',')[1];
    };
    if(last&&row[1]===0)snap('held');
    if(row[1]===1&&optic.last.motion>.55)snap('shot');
    if(row[4]){
      if(rem<=1110&&rem>=920)snap('reach');
      if(rem<=760&&rem>=575)snap('out');
      if(rem<=485&&rem>=270)snap('seat');
    }
    if(row[1]===2&&row[6]===1)snap('ready');
    return result;
  };
  window.endAug=async()=>{
    const result={...q,actions,cues,edges,visibility,leaks,errors:trialErrors};
    q=null;
    const canvases={held:sprite.surface,...(sprite.reloadLayers?sprite.reloadLayers():{})};
    result.art={};
    for(const [key,canvas] of Object.entries(canvases)){
      const {width:w,height:h}=canvas;
      const pixels=canvas.getContext('2d').getImageData(0,0,w,h).data;
      let ink=0;
      for(let i=3;i<pixels.length;i+=4)if(pixels[i]>128)ink++;
      const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',pixels));
      result.art[key]=[w,h,ink,Array.from(bytes,x=>x.toString(16).padStart(2,'0')).join('')];
    }
    // Repaint recorded layer transforms after play so the pixel readback
    // cannot change the cadence of the gun or the measured reload.
    const {width:w,height:h}=document.getElementById('arena-view');
    result.viewport=[w,h];
    const mask=new OffscreenCanvas(w,h).getContext('2d',{willReadFrequently:true});
    result.visible=geometry.map(layers=>{
      mask.reset();
      for(const [image,x,y,width,height,matrix] of layers){
        mask.setTransform(matrix);
        mask.drawImage(image,x,y,width,height);
        mask.globalCompositeOperation='destination-out';
      }
      const pixels=mask.getImageData(0,0,w,h).data;
      let ink=0;
      for(let i=3;i<pixels.length;i+=4)if(pixels[i]>128)ink++;
      return ink;
    });
    geometry=null;
    return result;
  };
}"""


def exercise(game, away, peer, out):
    from anchor_tabs import key
    from lastseat_browser import DEFAULT, IDENTITY, SETTINGS

    seats = [p.read(IDENTITY) for p in (game, peer)]
    team = game.read('mine.team')

    def tap(code, label):
        for kind in ('keyDown', 'keyUp'):
            game.send('Input.dispatchKeyEvent', type=kind, code=code, key=label,
                      windowsVirtualKeyCode=ord(label.upper()))

    def fire(n):
        key(game, 'Space')
        key(game, 'Space', False)
        game.wait(f'optic.last.sequence==={n}&&mine.weaponReady')
        peer.wait(f'rival.pulseSequence==={n}&&rival.activeSlot===22')

    for p in (game, peer):
        if p.read("!document.getElementById('released').hidden"):
            p.click('resume')
        p.read("document.getElementById('arena-view').focus()")
        p.wait("!document.hidden&&document.activeElement.id==='arena-view'&&mine.weaponReady")
    tap('Digit5', '5')
    game.wait('mine.activeSlot===22&&mine.weaponReady&&optic.last.slot===22')
    peer.wait('rival.activeSlot===22&&rival.weaponReady')
    sleep(.30)
    for p in (game, peer):
        p.read('resetChecks()')
    game.read('beginAug()')
    game.wait('aug.at.held')
    fire(1)
    fire(2)
    tap('KeyR', 'r')
    game.wait('mine.longAmmo.reloading')
    peer.wait('rival.longAmmo.reloading&&rival.longAmmo.loaded===12')
    game.wait('aug.at.ready&&mine.weaponReady')
    peer.wait('rival.longAmmo.reloadCompletedSequence===1&&rival.longAmmo.loaded===14')
    fire(3)
    assert [p.read(IDENTITY) for p in (game, peer)] == seats
    assert all(p.read('(' + SETTINGS + ')()') == DEFAULT for p in (game, peer))
    row = game.read('endAug()')
    row.update(team=team, sameSeats=True, images={},
               observer=peer.read('[rival.longAmmo.loaded,rival.longAmmo.reserve,cues,actions,trialErrors]'))
    for name in row['at']:
        raw = game.read(f'augImages.{name}')
        path = out / f'{team}-{name}.webp'
        path.write_bytes(b64decode(raw, validate=True))
        row['images'][path.name] = sha256(path.read_bytes()).hexdigest()
    print(team, row['frames'], 'draws,', len(row['layers']), 'split frames,', row['wrong'],
          'errors,', sorted(row['at']), flush=True)
    if row['layers']:
        samples = [sample+[ink] for sample, ink in zip(row['layers'], row['visible'])]
        print(team, 'peak travel', max(samples, key=lambda s: s[3]),
              'most visible magazine', max(samples, key=lambda s: s[6]),
              'visible frames', sum(s[6] > 10 for s in samples), flush=True)
    return row


STATES = [
    [22, 0, 14, 28, False, 0, 0], [22, 1, 13, 28, False, 0, 0], [22, 2, 12, 28, False, 0, 0],
    [22, 2, 12, 28, True, 1, 0], [22, 2, 14, 26, False, 1, 1], [22, 3, 13, 26, False, 1, 1],
]
IMAGES = {'held': (0, 0, 0), 'shot': (1, 0, 0), 'reach': (3, 920, 1110),
          'out': (3, 575, 760), 'seat': (3, 270, 485), 'ready': (4, 0, 0)}


def check_layers(row, prior):
    art, parts = row['art'], row['layers']
    for w, h, ink, stamp in art.values():
        assert 100 < ink <= w*h and re.fullmatch('[a-f0-9]{64}', stamp)
    assert row['frames'] == row['solid'] + len(parts) and row['solid'] > 0
    if prior:
        assert not parts and set(art) == {'held'}
        return
    assert set(art) == {'held', 'receiver', 'magazine', 'support'}
    width, height = row['viewport']
    visible = row['visible']
    assert len(visible) == len(parts) and all(0 <= ink <= width*height for ink in visible)
    assert len({values[-1] for values in art.values()}) == 4
    by_frame = {s[0]: s[1:] for s in parts}
    assert list(by_frame) == sorted(set(s[0] for s in parts)) and len(by_frame) == len(parts)
    times = [s[1] for s in parts]
    assert 0 < times[-1] < times[0] <= 1320 and times == sorted(times, reverse=True)
    assert all(-160 <= dx <= 0 and 0 <= dy <= 250 for _, _, dx, dy, _, _ in parts)
    assert min(s[2] for s in parts) <= -140 and max(s[3] for s in parts) >= 220
    assert parts[0][2:4] == parts[-1][2:4] == [0, 0]
    assert max(s[4] for s in parts) >= 350 and max(s[5] for s in parts) >= 500
    # The glove partly masks this rear magazine. Require ink on screen
    # during the drop and again as it returns to the rear of the receiver.
    peak = max(range(len(parts)), key=lambda i: parts[i][3])
    assert visible[peak] > 10
    assert any(ink > 10 and sample[3] == 0
               for sample, ink in zip(parts[peak+1:], visible[peak+1:]))
    for name in IMAGES:
        frame, _, rem, _ = row['at'][name]
        if name in ('reach', 'out', 'seat'):
            remaining, dx, dy, sx, sy = by_frame[frame]
            assert remaining == rem and sx > 0 and sy > 0
            if name == 'out':
                assert dx < -80 and dy > 140
            else:
                assert dx == dy == 0
        else:
            assert frame not in by_frame


def check_play(row):
    assert row['sameSeats'] and not row['errors'] and not row['wrong']
    assert not row['visibility'] and not row['leaks']
    assert [s[1] for s in row['states']] == row['draws'] == STATES
    assert all(s[2] == [14, 240, 1320, True] for s in row['states'])
    times = [s[0] for s in row['states']]
    assert times == sorted(set(times)) and times[2]-times[1] >= 240 and times[4]-times[3] >= 1320
    assert list(dict.fromkeys(s[0] for s in row['kick'])) == [1, 2, 3]
    assert all(0 <= s[1] <= 900 for s in row['kick'])
    assert row['edges'] == [[kind, key, False] for key in ('Space', 'Space', 'KeyR', 'Space')
                            for kind in ('keydown', 'keyup')]
    assert row['actions'] == [[key, 22] for key in ('pulse', 'pulse', 'reload', 'pulse')]
    cues = ('pulse', 'pulse', 'long-reload-complete', 'pulse')
    assert row['cues'] == [[key, True, .65] for key in cues]
    assert row['observer'] == [13, 26, [[key, False, .65] for key in cues], [], 0]
    previous = 0
    assert set(row['at']) == set(IMAGES)
    for name, (index, low, high) in IMAGES.items():
        frame, state, remaining, hud = row['at'][name]
        assert previous < frame <= row['frames'] and state == STATES[index]
        assert hud and low <= remaining <= high
        previous = frame


def verify(data, folder):
    """Check paired AUG shots, HUD, magazine animation and gameplay evidence offline."""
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
    assert [r['team'] for r in data['rows']] == ['cyan', 'amber']
    assert len({row['art']['held'][3] for row in data['rows']}) == 2
    frames = split = images = 0
    for row in data['rows']:
        check_play(row)
        check_layers(row, data['reference'])
        frames += row['frames']
        split += len(row['layers'])
        assert set(row['images']) == {f"{row['team']}-{name}.webp" for name in IMAGES}
        for name, stamp in row['images'].items():
            raw = (Path(folder)/name).read_bytes()
            assert sha256(raw).hexdigest() == stamp and raw[:4] == b'RIFF' and raw[8:12] == b'WEBP'
            images += 1
    return dict(teams=2, shots=6, completed=2, frames=frames, splitFrames=split, images=images)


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
    data = run(args.game.resolve(), receipt, receipt['commit'] == PRIOR,
               observe=AUDIT, exercise=lambda *p: exercise(*p, args.out))
    data.update(world='yerevan', loopbackOnly=True, inventorySha256=receipt['inventorySha256'],
                serverSha256=receipt['serverSha256'], settings=[65, False, False, False])
    data['rows'].sort(key=lambda row: row['team'] != 'cyan')
    print(verify(data, args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data, separators=(',', ':'))+'\n').encode())
