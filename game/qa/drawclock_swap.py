"""Time real loadout menu selections, socket dispatch and first rifle draws in Chromium."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
from time import sleep

PRIOR = 'ea4a13c7266b9e54e49469f329186aecb48e0800'
SLOTS = [27, 22, 33, 29]
CAPACITY = {27: 5, 22: 14, 33: 12, 29: 15}
RATES = (1, 2)
MODES = ('prepared', 'fallback')

# Wrap the firstdraw worker / pixel comparison audit. All timestamps except
# server ticks use one monotonic performance.now() origin in the active page.
# An incoming stamp is browser dispatch, not a network interface timestamp.
AUDIT = """async()=>{
  await (WORKER_AUDIT)();
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {ArenaView}=await import('/arena.js');
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  let clock,base,current;
  const us=()=>Math.round(1000*(performance.now()-base));
  window.beginClock=()=>{
    beginSwap();
    base=performance.now();
    clock=window.drawClock={events:[],bad:0,frames:0};
  };
  window.stopClock=()=>{const r=clock;clock=current=null;return r};
  for(const type of ['pointerdown','click'])document.addEventListener(type,e=>{
    if(!clock||!e.isTrusted)return;
    const t=us();
    const toggle=e.target.closest('#loadout-toggle');
    const button=e.target.closest('#loadout-options [data-slot]');
    if(!toggle&&!button)return;
    if(toggle&&type==='pointerdown'){
      if(current&&current.end==null)clock.bad++;
      current={open:t};
      clock.events.push(current);
    }else if(toggle)current.menu=t;
    else if(type==='pointerdown'){
      current.down=t;
      current.slot=Number(button.dataset.slot);
    }else{
      current.click=t;
      if(current.slot!==Number(button.dataset.slot))clock.bad++;
    }
  },true);
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    if(clock&&this===ws){
      const request=JSON.parse(raw);
      if(request.type==='equip'){
        if(request.slot!==current.slot||current.send!=null)clock.bad++;
        current.send=us();
        const result=send.apply(this,arguments);
        current.sent=us();
        return result;
      }
    }
    return send.apply(this,arguments);
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!clock||this!==ws||!e.isTrusted||current?.sent==null||current.rx!=null)return;
        const t=us();
        const s=JSON.parse(e.data);
        if(s.type!=='state'||s.players.find(p=>p.id===seat)?.activeSlot!==current.slot)return;
        current.rx=t;
        current.tick=s.inputTimeMs;
        current.expected=clock.frames+1;
      },true);
    }
  };
  const feedback=LongEmitterFeedback.prototype,update=feedback.update;
  feedback.update=function(s){
    const result=update.apply(this,arguments);
    if(clock&&current?.rx!=null&&current.applied==null){
      current.applied=us();
      if(s.inputTimeMs!==current.tick||mine.activeSlot!==current.slot)clock.bad++;
    }
    return result;
  };
  const hand=HeldDeviceView.prototype,compose=hand.frame,draw=hand.draw;
  hand.frame=function(ctx,p){
    if(!clock||current?.render==null||current.end!=null||ctx.canvas.id!=='arena-view')
      return compose.apply(this,arguments);
    current.compose=us();
    const frame=compose.apply(this,arguments);
    current.ready=us();
    if(!frame?.sprite?.gun||p.activeSlot!==current.slot)clock.bad++;
    return frame;
  };
  hand.draw=function(ctx,p){
    if(!clock||current?.render==null||current.end!=null||ctx.canvas.id!=='arena-view')
      return draw.apply(this,arguments);
    const prior=ctx.drawImage;
    current.draw=us();
    ctx.drawImage=function(){
      const result=prior.apply(this,arguments);
      if(current.paint!=null)clock.bad++;
      current.paint=us();
      return result;
    };
    try{return draw.apply(this,arguments)}
    finally{ctx.drawImage=prior}
  };
  const render=ArenaView.prototype.render;
  ArenaView.prototype.render=function(p,others,yaw,now,active){
    if(!clock||!active||this.canvas.id!=='arena-view')return render.apply(this,arguments);
    clock.frames++;
    if(current?.rx==null||current.end!=null)return render.apply(this,arguments);
    current.render=us();
    current.actual=clock.frames;
    const result=render.apply(this,arguments);
    current.end=us();
    current.tickAtDraw=state.inputTimeMs;
    current.first=swap.frames;
    if(document.hidden||p.activeSlot!==current.slot||current.paint==null)clock.bad++;
    return result;
  };
}"""


def exercise(game, away, peer, out, rate):
    from anchor_tabs import mouse
    from lastseat_browser import DEFAULT, IDENTITY, SETTINGS

    seats = [p.read(IDENTITY) for p in (game, peer)]
    team, mode = game.read('[mine.team,prep.mode]')
    for p in (game, peer):
        if p.read("!document.getElementById('released').hidden"):
            p.click('resume')
        p.read("document.getElementById('arena-view').focus()")
        p.wait("!document.hidden&&document.activeElement.id==='arena-view'&&mine.weaponReady")
        p.read('resetChecks()')
    if mode == 'prepared':
        game.wait("new Set(prep.received.filter(s=>s[0]==='equip').map(s=>s[1])).size===4")
    game.send('Emulation.setCPUThrottlingRate', rate=rate)
    try:
        game.read('beginClock()')
        for repeat in range(2):
            if repeat:
                sleep(.30)
            for slot in SLOTS:
                game.click('loadout-toggle')
                for down in (True, False):
                    mouse(game, f'#loadout-options [data-slot="{slot}"]', 'left', down)
                game.wait(f'optic.last.slot==={slot}&&swap.first.at(-1)?.[0]==={slot}')
        clock = game.read('stopClock()')
    finally:
        game.send('Emulation.setCPUThrottlingRate', rate=1)
    peer.wait('rival.activeSlot===29&&rival.weaponReady')
    assert [p.read(IDENTITY) for p in (game, peer)] == seats
    assert all(p.read('(' + SETTINGS + ')()') == DEFAULT for p in (game, peer))
    row = game.read('endSwap()')
    row.update(clock=clock, cpu=rate, sameSeats=True, peer=peer.read('[cues,actions,trialErrors]'))
    assert row['team'] == team and row['mode'] == mode
    raw = game.read("document.getElementById('arena-view').toDataURL('image/webp',.91).split(',')[1]")
    image = out / f'{rate}x-{mode}-{team}.webp'
    image.write_bytes(b64decode(raw, validate=True))
    row['images'] = {image.name: sha256(image.read_bytes()).hexdigest()}
    print(rate, mode, team, 'events', len(clock['events']), 'errors', clock['bad'], row['wrong'],
          'burst ms', [row['first'][i+3][4]-row['first'][i][4] for i in (0, 4)], flush=True)
    return row


ORDER = ('open', 'menu', 'down', 'click', 'send', 'sent', 'rx', 'applied',
         'render', 'compose', 'ready', 'draw', 'paint', 'end')
# Server inputTimeMs is never subtracted from a browser timestamp. Keep
# the firstdraw_swap threshold as a separate observation in this diagnostic.
STAGES = {
    'clickToSend': ('click', 'send'), 'sendToReceipt': ('send', 'rx'),
    'receiptToApplied': ('rx', 'applied'), 'receiptToRender': ('rx', 'render'),
    'compose': ('compose', 'ready'), 'drawToPaint': ('draw', 'paint'),
    'receiptToPaint': ('rx', 'paint'), 'clickToPaint': ('click', 'paint'),
}


def measurements(rows):
    bursts, outliers = [], []
    for row in rows:
        for start in (0, 4):
            events = row['clock']['events'][start:start+4]
            elapsed = events[-1]['tickAtDraw'] - events[0]['tickAtDraw']
            spans = {name: [e[b]-e[a] for e in events] for name, (a, b) in STAGES.items()}
            spans['betweenSelections'] = [b['click']-a['end'] for a, b in zip(events, events[1:])]
            item = dict(cpu=row['cpu'], mode=row['mode'], team=row['team'], repeat=bool(start),
                        firstToFourthTickMs=elapsed, durationsUs=spans)
            if elapsed >= 800:
                outliers.append(len(bursts))
            bursts.append(item)
    return dict(slots=SLOTS, limitMs=800, bursts=bursts, outlierIndices=outliers)


def check_row(row):
    assert row['memory'] == 2 and row['sameSeats']
    assert not row['errors'] and not row['wrong'] and not row['visibility'] and not row['leaks']
    assert not row['motion'] and not row['split'] and not row['at']
    assert row['actions'] == [['equip', slot] for slot in SLOTS*2]
    assert row['cues'] == [['swap', True, .65]]*8
    assert row['peer'] == [[['swap', False, .65]]*8, [], 0]
    assert row['states'] == [[s, 0, CAPACITY[s], 2*CAPACITY[s], False, 0] for s in SLOTS*2]
    assert set(row['art']) == set(map(str, SLOTS))
    assert len({a for a, b in row['art'].values()}) == 4
    for held, ref in row['art'].values():
        assert held == ref and re.fullmatch('[0-9a-f]{64}', held)

    clock = row['clock']
    prepared = row['mode'] == 'prepared'
    assert clock['bad'] == 0
    assert len(clock['events']) == len(row['first']) == len(row['cumulative']) == 8
    last_time = last_tick = last_frame = 0
    for i, (slot, e) in enumerate(zip(SLOTS*2, clock['events'])):
        assert e['slot'] == slot and e['expected'] == e['actual'] <= clock['frames']
        times = [e[k] for k in ORDER]
        assert all(type(t) is int and t >= 0 for t in times)
        assert times == sorted(times) and last_time <= times[0] < times[-1]
        assert last_tick < e['tick'] <= e['tickAtDraw']
        assert last_frame < e['actual']
        first_slot, frame, scale, worker, tick, layered = row['first'][i]
        assert first_slot == slot and worker is prepared and layered
        assert scale in (512, 720) and frame == e['first'] <= row['frames']
        assert row['cumulative'][i][:3] == [frame, tick, 'steady']
        assert tick == e['tickAtDraw']
        assert frame == e['actual'] - clock['events'][0]['actual'] + 1
        last_time, last_tick, last_frame = times[-1], tick, e['actual']

    if prepared:
        assert not row['blocked'] and row['sent'] == row['received']
        assert sorted(j[1] for j in row['sent'] if j[0] == 'equip') == sorted(SLOTS)
        for kind, slot, team, scale in row['sent']:
            assert kind in ('equip', 'reload') and team == row['team']
            assert scale == row['first'][SLOTS.index(slot)][2]
    else:
        assert set(row['blocked']) == {'equip', 'reload'}
        assert not row['sent'] and not row['received']


def verify(data, folder):
    """Check timing order and frame identity offline. Keep slow samples in the report."""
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
    rows = data['rows']
    assert [(r['cpu'], r['mode'], r['team']) for r in rows] == [
        (rate, mode, team) for rate in RATES for mode in MODES for team in ('cyan', 'amber')]
    seen = {}
    for row in rows:
        check_row(row)
        for slot, _, scale, _, _, _ in row['first']:
            key = row['team'], scale, slot
            actual = row['art'][str(slot)][0]
            assert seen.setdefault(key, actual) == actual
        name = f"{row['cpu']}x-{row['mode']}-{row['team']}.webp"
        raw = (Path(folder)/name).read_bytes()
        assert raw[:4] == b'RIFF' and raw[8:12] == b'WEBP'
        assert row['images'] == {name: sha256(raw).hexdigest()}
    profile = measurements(rows)
    assert data['timing'] == profile
    return dict(teams=2, rooms=4, selections=64, firstFrames=64, wrongFrames=0,
                frames=sum(r['frames'] for r in rows), images=len(rows),
                burstMs=[r['firstToFourthTickMs'] for r in profile['bursts']],
                overBudget=profile['outlierIndices'])


if __name__ == '__main__':
    from firstdraw_swap import AUDIT as WORKERS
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
    for rate in RATES:
        for mode in MODES:
            observe = AUDIT.replace('WORKER_AUDIT', WORKERS.replace('MODE', mode))
            reports.append(run(args.game.resolve(), receipt, receipt['commit'] == PRIOR,
                               observe=observe, exercise=lambda *p: exercise(*p, args.out, rate)))
    data = reports[0]
    for other in reports[1:]:
        assert all(data[k] == other[k] for k in data if k != 'rows')
        data['rows'] += other['rows']
    data.update(world='yerevan', loopbackOnly=True, inventorySha256=receipt['inventorySha256'],
                serverSha256=receipt['serverSha256'], settings=[65, False, False, False])
    data['rows'].sort(key=lambda r: (r['cpu'], r['mode'] != 'prepared', r['team'] != 'cyan'))
    data['timing'] = measurements(data['rows'])
    print(verify(data, args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data, separators=(',', ':'))+'\n').encode())
