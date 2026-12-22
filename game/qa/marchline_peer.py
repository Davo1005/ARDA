"""Compare live and delayed AK-47 hand, stance and weapon feedback on Yerevan."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from math import dist, isfinite
import json
from pathlib import Path
import re
import sys
from time import sleep

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mixedfire_tabs import WATCH, verify_batch


# Extend the same WebSocket queue and the real trace/hand observers. Read
# ammo and stance from the states actually applied on each side, not the
# observer's earlier receipt of the queued network data.
AUDIT = """async()=>{
  await (""" + WATCH + """)();
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const long=LongEmitterFeedback.prototype;
  const update=long.update,present=long.presentPeers,draw=HeldDeviceView.prototype.draw;
  const read=p=>[p.pulseSequence,p.activeSlot,p.longAmmo.loaded,p.longAmmo.reserve,p.longAmmo.accuracy,
                 p.crouching,p.sprinting,p.grounded,p.longAmmo.reloading];
  const round=v=>Math.round(1000*v);
  let id,audit;
  window.startMarch=observer=>{
    beginMixed(observer);
    id=observer?rival.id:mine.id;
    audit=window.march={initial:read(observer?rival:mine),states:[],swaps:[],presented:[],hands:[],wrong:0};
  };
  long.update=function(packet,self,audio,now,skip){
    const result=update.apply(this,arguments);
    if(audit){
      const p=packet.players.find(v=>v.id===id);
      if(p.activeSlot===33){
        const a=p.longAmmo;
        const profile=[a.capacity,a.cadenceMs,a.reloadDurationMs,a.automatic];
        audit.profile??=profile;
        if(String(profile)!==String(audit.profile))audit.wrong++;
        if(!audit.swaps.length)audit.swaps.push([packet.inputTimeMs,!!skip,read(p)]);
        const n=p.pulseSequence;
        if(n>audit.states.length){
          const use=p.lastLongUse;
          const valid=use?.sourceId===id&&use.slot===33&&use.pulseSequence===n;
          audit.states.push([packet.inputTimeMs,read(p),position(p),valid&&use.outcome]);
        }
      }
    }
    return result;
  };
  long.presentPeers=function(players,now){
    const pending=audit?this.shots.filter(s=>s.pendingPeer&&s.sourceId===id):[];
    const result=present.apply(this,arguments);
    for(const shot of pending){
      const p=players.find(actor=>actor.id===id);
      // Compare the actual launch point to the posed wrist and muzzle,
      // including any interpolation between packet and presentation.
      const tip=this.tipAt(p,now);
      audit.presented.push([read(p),position(p),shot.from.map(round),tip.map(round)]);
    }
    return result;
  };
  HeldDeviceView.prototype.draw=function(ctx,p,now,light,recoil,frame){
    const result=draw.apply(this,arguments);
    if(audit&&p.id===id&&p.activeSlot===33&&ctx.canvas.id==='arena-view'){
      if(!frame?.sprite?.gun||!frame.authoritativeLong||!Number.isFinite(frame.x+frame.y))audit.wrong++;
      if(recoil>0&&p.pulseSequence>audit.hands.length)
        audit.hands.push([read(p),round(frame.carryAngle),round(frame.x/frame.unit),round(frame.y/frame.unit)]);
    }
    return result;
  };
  window.endMarch=()=>{
    const p=mine.id===id?mine:rival;
    const report=finishMixed();
    report.march={...audit,end:read(p),edges};
    if(p.id===mine.id)report.march.hud=[document.querySelector('.loadout-current span').textContent,
      document.getElementById('reload-device').textContent.includes('9/12 +24')];
    audit=null;
    return report;
  };
}"""


def exercise(game, away, peer, out):
    from anchor_tabs import key, mouse
    from lastseat_browser import DEFAULT, IDENTITY, SETTINGS

    def fire():
        key(peer, 'Space')
        key(peer, 'Space', False)

    def ready(accuracy):
        peer.wait(f"mine.activeSlot===33&&mine.weaponReady&&mine.longAmmo.accuracy==='{accuracy}'")

    seats = [p.read(IDENTITY) for p in (game, peer)]
    team = game.read('mine.team')
    for p in (game, peer):
        if p.read("!document.getElementById('released').hidden"):
            p.click('resume')
        p.read("document.getElementById('arena-view').focus()")
        p.wait("!document.hidden&&document.activeElement.id==='arena-view'&&mine.weaponReady")
        p.read('resetChecks()')
    peer.read('startMarch(false)')
    game.read('startMarch(true)')
    away.send('Page.bringToFront')
    game.wait('document.hidden')

    # Choose via the real rack while the observer is away. The initial
    # swap and standing shot should both be old by the time it returns.
    peer.click('loadout-toggle')
    for down in (True, False):
        mouse(peer, '#loadout-options [data-slot="33"]', 'left', down)
    ready('steady')
    peer.wait("document.activeElement.id==='arena-view'")
    fire()
    game.wait('mix.received.length===1')
    sleep(1.08)
    key(peer, 'KeyC')
    ready('braced')
    key(peer, 'KeyW')
    ready('moving')
    sleep(.17)
    game.send('Page.bringToFront')
    game.wait("!document.hidden&&document.getElementById('control-hint').textContent.includes('Connection delayed')")
    ready('moving')
    fire()
    game.wait('mix.received.length===2')
    game.read('flushMixed()')
    game.wait('march.presented.length===1')
    key(peer, 'KeyW', False)
    ready('braced')
    sleep(.22)
    fire()
    game.wait('march.presented.length===2')
    sleep(.38)
    key(peer, 'KeyC', False)
    ready('steady')
    game.wait("rival.longAmmo.accuracy==='steady'")
    sleep(.16)
    assert [p.read(IDENTITY) for p in (game, peer)] == seats
    result = dict(team=team, sameSeats=True, images={})
    for p, role in ((game, 'observer'), (peer, 'source')):
        assert p.read('(' + SETTINGS + ')()') == DEFAULT
        report = result[role] = p.read('endMarch()')
        print(team, role, report['march']['states'], 'muzzles', report['muzzles'],
              'cues', [(e[0], e[1]) for e in report['cues']], flush=True)
        for n, raw in p.read('photos').items():
            file = out / f'{team}-{role}-{n}.webp'
            file.write_bytes(b64decode(raw, validate=True))
            result['images'][file.name] = sha256(file.read_bytes()).hexdigest()
    return result


def check_pose(row):
    src = row['source']['march']
    seen = row['observer']['march']
    assert src['states'] == seen['states']
    first, moving, last = src['states']
    assert last[0] - moving[0] >= 250 and moving[0] - first[0] > 1000
    assert dist(first[2], moving[2]) > 100  # millimetres
    assert src['swaps'][0][0] == seen['swaps'][0][0] <= first[0]
    assert not src['presented'] and not seen['hands'] and not seen['edges']
    expected = [
        [1, 33, 11, 24, 'steady', False, False, True, False],
        [2, 33, 10, 24, 'moving', True, False, True, False],
        [3, 33, 9, 24, 'braced', True, False, True, False],
    ]
    assert [s[1] for s in src['states']] == expected
    assert all(s[3] == 'miss' for s in src['states'])
    for local, report in ((True, row['source']), (False, row['observer'])):
        probe = report['march']
        assert not probe['wrong'] and probe['profile'] == [12, 250, 1350, True]
        assert probe['initial'] == [0, 19, 12, 24, 'steady', False, False, True, False]
        swap, = probe['swaps']
        assert swap[1] is not local and swap[2] == [0, 33, 12, 24, 'steady', False, False, True, False]
        assert probe['end'] == [3, 33, 9, 24, 'steady', False, False, True, False]
        ticks = [state[0] - event[1] for state, event in zip(probe['states'], report['received'], strict=True)]
        assert len(set(ticks)) == 1
    assert src['hud'] == ['AK-47', True]
    assert [sample[0] for sample in src['hands']] == expected
    assert all(isfinite(v) for hand in src['hands'] for v in hand[1:])
    assert src['hands'][0][2:] != src['hands'][2][2:]
    assert [sample[0] for sample in seen['presented']] == expected[1:]
    for pose, position, origin, tip in seen['presented']:
        assert origin == tip and len(tip) == 3 and all(isfinite(v) for v in tip)
        assert dist(position, [tip[0], tip[2]]) < 2000

    def down(code):
        return ['keydown', code, False]

    def up(code):
        return ['keyup', code, False]

    tap = [down('Space'), up('Space')]
    assert src['edges'] == tap + [down('KeyC'), down('KeyW')] + tap + [up('KeyW')] + tap + [up('KeyC')]


def verify_render(report, local):
    seq = [1, 2, 3] if local else [2, 3]
    assert not report['errors'] and not report['leaks']
    assert report['final'] == [3, 33, 9, 24] and report['roster'] == [2, 0]
    assert report['visibility'] == ([] if local else [True, False])
    assert report['actions'] == ([['equip', 33]] + [['pulse', 33]] * 3 if local else [])
    events = ([('swap', 0)] if local else []) + [('pulse', n) for n in seq]
    assert [c[:-1] for c in report['cues']] == [[kind, n, 33, True, True, False, 65] for kind, n in events]
    assert report['sound'] == [[kind, local, .65] for kind, _ in events]
    assert [s[0] for s in report['received']] == [1, 2, 3]
    assert len(report['applied']) == 3
    for packet, applied in zip(report['received'], report['applied']):
        n, tick, received, hidden, held = packet
        if local:
            assert not hidden and not held
        assert applied[:2] == [n, tick] and applied[2] >= received
        assert applied[3:] == [n not in seq, n in seq]

    traces = report['traces']
    assert list(dict.fromkeys(row[0] for row in traces)) == seq
    indices = [row[5] for row in traces]
    assert indices == sorted(set(indices)) and 0 < indices[0] <= indices[-1] <= report['frames']
    assert set(report['at']) == set(map(str, seq))
    for cue, n in zip(report['cues'][-len(seq):], seq):
        samples = [r for r in traces if r[0] == n]
        # rAF supplies its frame-start timestamp. A just-arrived packet
        # can be newer. Keep signed samples and check the same age that
        # LongEmitterFeedback.faces passes to appendTrace.
        ages = [r[1] for r in samples]
        assert ages == sorted(ages) and max(0, ages[0]) <= ages[-1] < 230
        assert report['received'][n-1][2] <= cue[-1] <= report['applied'][n-1][2] <= samples[0][6]
        pictured = [r[5] for r in samples if r[1] >= 45]
        assert pictured and pictured[0] == report['at'][str(n)]
        for _, _, count, slot, anchored, _, _ in samples:
            assert count > 0 and slot == 33 and anchored is local
    if local:
        assert report['changes'] == report['muzzles'] == []
        assert list(dict.fromkeys(k[0] for k in report['kick'])) == seq
        assert all(slot == 33 and amount > 0 for _, slot, amount in report['kick'])
    else:
        assert not report['kick']
        assert len(report['muzzles']) == len(seq)
        for n, muzzle in zip(seq, report['muzzles']):
            first = next(t for t in traces if t[0] == n)
            assert muzzle == [n, n, 33, True, False, first[1]]
            assert max(0, muzzle[-1]) < 85


def verify(data, folder):
    """Validate paired Web Audio and render evidence offline, with the standard library."""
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
    aged, recent = [], []
    frames = images = 0
    for row in data['rows']:
        assert row['sameSeats']
        check_pose(row)
        old, fresh = verify_batch(row['observer'])
        aged.append(old)
        recent.append(fresh)
        names = set()
        for role in ('observer', 'source'):
            report = row[role]
            verify_render(report, role == 'source')
            frames += report['frames']
            names.update(f"{row['team']}-{role}-{n}.webp" for n in report['at'])
        assert set(row['images']) == names
        for name, stamp in row['images'].items():
            raw = (Path(folder)/name).read_bytes()
            assert sha256(raw).hexdigest() == stamp and raw[:4] == b'RIFF' and raw[8:12] == b'WEBP'
            images += 1
    return dict(teams=2, slot=33, swaps=2, shots=6, oldMs=aged, recentMs=recent, frames=frames,
                lateCues=0, oldTraces=0, peerTraces=4, freshCues=4, sourceRecoil=6,
                movingShots=2, bracedShots=2, muzzleMatches=4, images=images)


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
    print(verify(data, args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data, separators=(',', ':'))+'\n').encode())
