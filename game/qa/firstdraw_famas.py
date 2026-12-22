"""Exercise the held FAMAS, firing and magazine change in both seats of a Chrome room."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
from time import sleep


PRIOR = 'a31ef522edcc3dce70f9e5b118ad591fdccd3930'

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
    return [p.activeSlot,p.pulseSequence,a?.loaded??null,a?.reserve??null,!!a?.reloading,
            a?.reloadStartedSequence??0,a?.reloadCompletedSequence??0];
  };
  window.beginFamas=()=>{
    q=window.famas={states:[],draws:[],layers:[],knife:0,solid:0,frames:0,at:{},kick:[],wrong:0};
    images=window.famasImages={};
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
          if(u?.sourceId!==p.id||u.pulseSequence!==row[1]||u.slot!==29||u.outcome!=='miss')q.wrong++;
        }
        q.states.push([packet.inputTimeMs,row,a?[a.capacity,a.cadenceMs,a.reloadDurationMs,a.automatic]:null]);
        last=row;
      }
    }
    return result;
  };
  HeldDeviceView.prototype.draw=function(ctx,p,now,light,recoil,frame){
    if(!q||ctx.canvas.id!=='arena-view')return draw.apply(this,arguments);
    if(p.activeSlot===35){q.knife++;return draw.apply(this,arguments)}
    const paints=[],original=ctx.drawImage;
    ctx.drawImage=function(image,x,y){
      paints.push([image,x,y,arguments[3],arguments[4],ctx.getTransform()]);
      return original.apply(this,arguments);
    };
    try{return draw.apply(this,arguments)}
    finally{
      ctx.drawImage=original;
      if(!frame?.sprite?.gun||p.activeSlot!==29||p.id!==mine.id)q.wrong++;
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
    const row=stats(player),rem=player.longAmmo?.reloadRemainingMs??0;
    if(last&&String(last)!==String(row))q.wrong++;
    if(String(q.draws.at(-1))!==String(row))q.draws.push(row);
    const hud=document.getElementById('reload-device');
    const snap=name=>{
      if(images[name])return;
      q.at[name]=[q.frames,row,rem,row[0]===35?hud.hidden:hud.textContent.includes(row[2]+'/15 +'+row[3])&&!hud.hidden];
      images[name]=this.canvas.toDataURL('image/webp',.93).split(',')[1];
    };
    if(last&&row[1]===0)snap('held');
    if(row[1]===1&&optic.last.motion>.55)snap('shot');
    if(row[0]===35)snap('knife');
    if(row[4]&&row[5]===1&&rem<=765)snap('interrupted');
    if(row[0]===29&&row[5]===1&&!row[4])snap('restored');
    if(row[4]&&row[5]===2){
      if(rem<=1050&&rem>=915)snap('reach');
      if(rem<=740&&rem>=580)snap('out');
      if(rem<=468&&rem>=275)snap('seat');
    }
    if(row[1]===2&&row[6]===1)snap('ready');
    return result;
  };
  window.endFamas=async()=>{
    const result={...q,actions,cues,edges,visibility,leaks,errors:trialErrors};
    q=null;
    const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
    const {devicePortrait}=await import('/assets/loadout/ui/device-portrait.js');
    const tool=selectedProp(29,skinForPlayerDevice(mine),0);
    const {width,height,pixels}=devicePortrait(tool,1120,440);
    const card=document.createElement('canvas');
    card.width=width;card.height=height;
    const c=card.getContext('2d');
    c.putImageData(new ImageData(pixels,width,height),0,0);
    const button=document.querySelector('#loadout-options [data-slot="29"]');
    result.inspect=[button.dataset.device,button.querySelector('img').naturalWidth,
                    tool.mesh.vertices.length,tool.mesh.faces.length,tool.mesh.faces.filter(f=>f.magazine).length];
    const canvases={side:card,held:sprite.surface,...(sprite.reloadLayers?sprite.reloadLayers():{})};
    result.art={};
    for(const [key,canvas] of Object.entries(canvases)){
      const {width:w,height:h}=canvas;
      const pixels=canvas.getContext('2d').getImageData(0,0,w,h).data;
      let ink=0;
      for(let i=3;i<pixels.length;i+=4)if(pixels[i]>128)ink++;
      const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',pixels));
      result.art[key]=[w,h,ink,Array.from(bytes,x=>x.toString(16).padStart(2,'0')).join('')];
    }
    c.globalCompositeOperation='destination-over';
    const gradient=c.createLinearGradient(0,0,0,height);
    gradient.addColorStop(0,'#e4e3db');
    gradient.addColorStop(1,'#99a5a9');
    c.fillStyle=gradient;
    c.fillRect(0,0,width,height);
    images.inspect=card.toDataURL('image/webp',.965).split(',')[1];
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
    from anchor_tabs import key, mouse
    from lastseat_browser import DEFAULT, IDENTITY, SETTINGS

    seats = [p.read(IDENTITY) for p in (game, peer)]
    team = game.read('mine.team')

    def tap(code, label):
        for kind in ('keyDown', 'keyUp'):
            game.send('Input.dispatchKeyEvent', type=kind, code=code, key=label,
                      windowsVirtualKeyCode=ord(label.upper()))

    def select():
        game.click('loadout-toggle')
        for down in (True, False):
            mouse(game, '#loadout-options [data-slot="29"]', 'left', down)
        game.wait('mine.activeSlot===29&&mine.weaponReady&&optic.last.slot===29')
        peer.wait('rival.activeSlot===29&&rival.weaponReady')

    def fire(n):
        key(game, 'Space')
        key(game, 'Space', False)
        game.wait(f'optic.last.sequence==={n}&&mine.weaponReady')
        peer.wait(f'rival.pulseSequence==={n}&&rival.activeSlot===29')

    for p in (game, peer):
        if p.read("!document.getElementById('released').hidden"):
            p.click('resume')
        p.read("document.getElementById('arena-view').focus()")
        p.wait("!document.hidden&&document.activeElement.id==='arena-view'&&mine.weaponReady")
    select()
    sleep(.30)
    for p in (game, peer):
        p.read('resetChecks()')
    game.read('beginFamas()')
    game.wait('famas.at.held')
    fire(1)
    fire(2)
    tap('KeyR', 'r')
    game.wait('mine.longAmmo.reloading')
    peer.wait('rival.longAmmo.reloading&&rival.longAmmo.loaded===13')
    game.wait('famas.at.interrupted')
    tap('KeyK', 'k')
    game.wait('famas.at.knife&&mine.weaponReady')
    peer.wait('rival.activeSlot===35')
    select()
    game.wait('famas.at.restored&&state.inputTimeMs-famas.states[3][0]>1320')
    peer.wait('rival.longAmmo.loaded===13&&!rival.longAmmo.reloading')
    tap('KeyR', 'r')
    peer.wait('rival.longAmmo.reloading&&rival.longAmmo.reloadStartedSequence===2')
    game.wait('famas.at.ready&&mine.weaponReady')
    peer.wait('rival.longAmmo.reloadCompletedSequence===1&&rival.longAmmo.loaded===15')
    fire(3)
    assert [p.read(IDENTITY) for p in (game, peer)] == seats
    assert all(p.read('(' + SETTINGS + ')()') == DEFAULT for p in (game, peer))
    row = game.read('endFamas()')
    row.update(team=team, sameSeats=True, images={},
               observer=peer.read('[rival.longAmmo.loaded,rival.longAmmo.reserve,cues,actions,trialErrors]'))
    for name in [*row['at'], 'inspect']:
        raw = game.read(f'famasImages.{name}')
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
    [29, 0, 15, 30, False, 0, 0], [29, 1, 14, 30, False, 0, 0], [29, 2, 13, 30, False, 0, 0],
    [29, 2, 13, 30, True, 1, 0], [35, 2, None, None, False, 0, 0], [29, 2, 13, 30, False, 1, 0],
    [29, 2, 13, 30, True, 2, 0], [29, 2, 15, 28, False, 2, 1], [29, 3, 14, 28, False, 2, 1],
]
IMAGES = {'held': (0, 0, 0), 'shot': (1, 0, 0), 'interrupted': (3, 220, 765), 'knife': (4, 0, 0),
          'restored': (5, 0, 0), 'reach': (6, 915, 1050), 'out': (6, 580, 740), 'seat': (6, 275, 468),
          'ready': (7, 0, 0)}


def check_layers(row, prior):
    art, parts = row['art'], row['layers']
    assert row['inspect'][:2] == ['famas', 288]
    assert row['inspect'][2] > 1000 and row['inspect'][3] > 500
    for w, h, ink, stamp in art.values():
        assert 100 < ink <= w*h and re.fullmatch('[a-f0-9]{64}', stamp)
    assert art['side'][:2] == [1120, 440]
    assert row['frames'] == row['solid'] + row['knife'] + len(parts)
    assert row['solid'] > 0 and row['knife'] > 0
    if prior:
        assert not parts and set(art) == {'side', 'held'} and not row['visible']
        assert row['inspect'][4] == 0
        return
    assert set(art) == {'side', 'held', 'receiver', 'magazine', 'support'} and row['inspect'][4] > 0
    width, height = row['viewport']
    visible = row['visible']
    assert len(visible) == len(parts) and all(0 <= ink <= width*height for ink in visible)
    assert len({values[-1] for values in art.values()}) == 5
    by_frame = {s[0]: s[1:] for s in parts}
    assert list(by_frame) == sorted(set(s[0] for s in parts)) and len(by_frame) == len(parts)
    knife = row['at']['knife'][0]
    for first in (True, False):
        samples = [s for s in parts if (s[0] < knife) == first]
        times = [s[1] for s in samples]
        assert 0 < times[-1] < times[0] <= 1270 and times == sorted(times, reverse=True)
        # A rearward magazine and support hand should move together. Coordinates
        # are in thousandths of the renderer's projected firearm unit.
        assert all(-176 <= dx <= 0 and 0 <= dy <= 197 for _, _, dx, dy, _, _ in samples)
        assert all(abs(dx * 197 + dy * 176) <= 197 for _, _, dx, dy, _, _ in samples)
        assert min(s[2] for s in samples) <= -140 and max(s[3] for s in samples) >= 157
        assert max(s[4] for s in samples) >= 285 and max(s[5] for s in samples) >= 460
        assert any(ink > 10 and s[3] > 145 for s, ink in zip(parts, visible) if (s[0] < knife) == first)
        for _, _, dx, dy, palm_x, palm_y in samples:
            if dy > 0:
                assert abs(palm_x-dx-345) <= 1 and abs(palm_y-dy-307) <= 1
        assert samples[0][2:4] == [0, 0]
        if not first:
            assert samples[-1][2:4] == [0, 0]
            assert all(s[0] > row['at']['restored'][0] for s in samples)
    for name in IMAGES:
        frame, _, rem, _ = row['at'][name]
        if name in ('interrupted', 'reach', 'out', 'seat'):
            remaining, dx, dy, sx, sy = by_frame[frame]
            assert remaining == rem and sy > 0
            if name in ('interrupted', 'out'):
                assert dx < -40 and dy > 90
        else:
            assert frame not in by_frame


def check_play(row):
    assert row['sameSeats'] and not row['errors'] and not row['wrong']
    assert not row['visibility'] and not row['leaks']
    assert [s[1] for s in row['states']] == row['draws'] == STATES
    assert all(s[2] == (None if s[1][0] == 35 else [15, 210, 1270, True]) for s in row['states'])
    times = [s[0] for s in row['states']]
    assert times == sorted(set(times)) and times[2]-times[1] >= 210
    assert 0 < times[4]-times[3] < 1270 <= times[6]-times[3] and times[7]-times[6] >= 1270
    assert list(dict.fromkeys(s[0] for s in row['kick'])) == [1, 2, 3]
    assert all(0 <= s[1] <= 900 for s in row['kick'])
    assert row['edges'] == [[kind, key, False] for key in ('Space', 'Space', 'KeyR', 'KeyK', 'KeyR', 'Space')
                            for kind in ('keydown', 'keyup')]
    assert row['actions'] == [['pulse', 29], ['pulse', 29], ['reload', 29], ['equip', 35],
                              ['equip', 29], ['reload', 29], ['pulse', 29]]
    cues = ('pulse', 'pulse', 'swap', 'swap', 'long-reload-complete', 'pulse')
    assert row['cues'] == [[key, True, .65] for key in cues]
    assert row['observer'] == [14, 28, [[key, False, .65] for key in cues], [], 0]
    previous = 0
    assert set(row['at']) == set(IMAGES)
    for name, (index, low, high) in IMAGES.items():
        frame, state, remaining, hud = row['at'][name]
        assert previous < frame <= row['frames'] and state == STATES[index]
        assert hud and low <= remaining <= high
        previous = frame


def verify(data, folder):
    """Check paired FAMAS shots, HUD, magazine animation and gameplay evidence offline."""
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
    assert len({row['art']['side'][3] for row in data['rows']}) == 1
    frames = split = images = 0
    for row in data['rows']:
        check_play(row)
        check_layers(row, data['reference'])
        frames += row['frames']
        split += len(row['layers'])
        assert set(row['images']) == {f"{row['team']}-{name}.webp" for name in [*IMAGES, 'inspect']}
        for name, stamp in row['images'].items():
            raw = (Path(folder)/name).read_bytes()
            assert sha256(raw).hexdigest() == stamp and raw[:4] == b'RIFF' and raw[8:12] == b'WEBP'
            images += 1
    return dict(teams=2, shots=6, interrupted=2, completed=2, frames=frames, splitFrames=split, images=images)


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
