"""Profile real Yerevan map entry, starter hand, AWP switch and shots at 2x CPU throttle."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

PRIOR = 'b795192420ac6d4b48e8f691b1d636451e4521ad'
MODES = ('cold', 'prepared', 'blocked')

# Cold queues genuine equipment work until both first draws. Blocked rejects
# construction of hand workers. No state packet or input is manufactured.
INIT = """()=>{
  Object.defineProperty(navigator,'deviceMemory',{get:()=>2,configurable:true});
  const mode='MODE',now=()=>Math.round(performance.now()*1000);
  const q=window.entry={mode,marks:{},jobs:[],blocked:[],wrong:0,frames:0,hand:[],art:{},cues:[]};
  const m=q.marks;
  const once=key=>m[key]??=now();
  const surfaces=new WeakMap(),buffers=new WeakMap(),held=new Map();
  window.entrySurface=canvas=>surfaces.get(canvas);
  const proto=CanvasRenderingContext2D.prototype,put=proto.putImageData;
  proto.putImageData=function(data){
    const job=buffers.get(data.data.buffer);
    if(job)surfaces.set(this.canvas,job);
    return put.apply(this,arguments);
  };
  const Native=Worker;
  window.Worker=class extends Native{
    constructor(url,options){
      const kind=String(url).match(/(equip|reload)-worker[.]js/)?.[1];
      if(kind&&mode==='blocked'){
        q.blocked.push(kind);
        throw new DOMException('Worker unavailable','SecurityError');
      }
      super(url,options);
      if(kind!=='equip')return;
      let current;
      this.postMessage=function(job){
        current=[job.slot,job.team,job.scale,now(),null,null];
        q.jobs.push(current);
        const send=()=>{
          current[4]=now();
          Native.prototype.postMessage.call(this,job);
        };
        if(mode==='cold'&&!m.release)held.set(this,send);
        else send();
      };
      this.terminate=function(){held.delete(this);return Native.prototype.terminate.call(this)};
      this.addEventListener('message',e=>{
        if(!e.data){q.wrong++;return}
        current[5]=now();
        buffers.set(e.data.image.pixels.buffer,current);
      });
    }
  };
  window.releaseJobs=()=>{
    m.release=now();
    for(const send of held.values())send();
    held.clear();
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      once('socket');
      this.addEventListener('open',()=>once('open'));
      this.addEventListener('message',e=>{
        const t=now(),s=JSON.parse(e.data);
        if(!e.isTrusted){q.wrong++;return}
        if(s.type==='welcome')m.welcome=t;
        if(s.type!=='state')return;
        m.firstState??=t;
        if(s.phase!=='playing')return;
        m.playing??=t;
        const p=s.players.find(a=>a.id===seat);
        if(!p||s.activeCount!==2||s.heldCount||s.players.some(a=>a.isBot))q.wrong++;
        if(p.activeSlot===27)m.equipped??=t;
        if(p.pulseSequence)m['shot'+p.pulseSequence]??=t;
      },true);
    }
    send(raw){
      const msg=JSON.parse(raw);
      if(msg.type==='pulse'){
        const name=m.fire1?'fire2':'fire1';
        if(m[name])q.wrong++;
        m[name]=now();
      }
      if(msg.type==='equip'){
        if(msg.slot!==27||m.equip)q.wrong++;
        m.equip=now();
      }
      return super.send(raw);
    }
  };
  const fetch=window.fetch;
  window.fetch=function(request){
    const result=fetch.apply(this,arguments);
    if(m.join&&String(request).includes('/api/arena?')){
      once('mapRequest');
      result.then(()=>once('headers'));
    }
    return result;
  };
  document.addEventListener('click',e=>{
    if(!e.isTrusted)return;
    if(e.target.closest('#join'))once('join');
    if(e.target.closest('#loadout-options [data-slot="27"]'))once('select');
  },true);
  addEventListener('keydown',e=>{
    if(e.isTrusted&&e.code==='Space'&&!e.repeat){
      if(!m.key1)q.banner=!document.getElementById('round-start').hidden;
      once(m.key1?'key2':'key1');
    }
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(d.actorId===d.listenerId)q.cues.push([d.cue,d.slot,d.pulseSequence,now()]);
  });
}"""

WATCH = """async()=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const q=entry,m=q.marks,now=()=>Math.round(performance.now()*1000);
  const view=ArenaView.prototype,hand=HeldDeviceView.prototype,feedback=LongEmitterFeedback.prototype;
  const {worldArt}=await import('/world-renderer.js');
  const load=view.setArena,render=view.render,compose=hand.frame,draw=hand.draw;
  const {DepotRenderer}=await import('/depot-renderer.js');
  const {WorldSunlight}=await import('/world-sunlight.js');
  const build=DepotRenderer.prototype.setScene, bake=WorldSunlight.prototype.bake;
  // Optional first-scene split. Restrict the GL hook to the synchronous
  // build of this arena and restore the native method even if it fails.
  DepotRenderer.prototype.setScene=function(scene,world){
    if(!m.lighting || m.setScene || world!=='yerevan')return build.apply(this,arguments);
    m.setScene=now();
    const gl=this.gl,send=gl.bufferData;
    gl.bufferData=function(target,values,usage){
      if(target===gl.ARRAY_BUFFER && usage===gl.STATIC_DRAW)m.upload??=now();
      return send.apply(this,arguments);
    };
    try{return build.apply(this,arguments)}
    finally{delete gl.bufferData;m.setDone=now()}
  };
  WorldSunlight.prototype.bake=function(){
    if(!m.setScene || m.bakeStart)return bake.apply(this,arguments);
    m.bakeStart=now();
    try{return bake.apply(this,arguments)}
    finally{m.bakeDone=now()}
  };
  const update=feedback.update,faces=feedback.faces;
  const sources=new Map(),photos=window.entryPhotos={};
  let frame;
  view.setArena=function(layout,inspection){
    if(inspection||this.canvas.id!=='arena-view')return load.apply(this,arguments);
    m.layout=now();
    q.revision=layout.mapRevision;
    // Read phase boundaries on this one arena. Keep the original promise
    // and values so initial scene construction and input ordering are unchanged.
    const art=worldArt[layout.world],original=art.load;
    art.load=function(){
      const source=original.apply(this,arguments);
      source.then(()=>m.imported=now());
      return source;
    };
    const fields={floorAt:'floor',scene:'dressed',lightAt:'lighting',depot:'renderer'};
    for(const [field,stamp] of Object.entries(fields)){
      let value=this[field];
      Object.defineProperty(this,field,{configurable:true,enumerable:true,
        get:()=>value,set:v=>{value=v;if(v)m[stamp]??=now()}});
    }
    const result=load.apply(this,arguments);
    art.load=original;
    result.then(()=>{
      m.mapReady=now();
      q.accelerated=!!this.depot;
      for(const field of Object.keys(fields))
        Object.defineProperty(this,field,{value:this[field],configurable:true,enumerable:true,writable:true});
    });
    return result;
  };
  feedback.update=function(s,id,a,t,skip){
    const result=update.apply(this,arguments);
    if(s.phase==='playing'){
      m.applied??=now();
      const p=s.players.find(p=>p.id===id);
      if(p.activeSlot===27)m.switched??=now();
      if(p.pulseSequence){
        const key='accepted'+p.pulseSequence;
        if(!m[key]){
          const u=p.lastLongUse;
          if(skip||u?.slot!==p.activeSlot||u.sourceId!==id||u.pulseSequence!==p.pulseSequence)q.wrong++;
          m[key]=now();
        }
      }
    }
    return result;
  };
  feedback.faces=function(t){
    const result=faces.apply(this,arguments);
    if(frame&&result.length&&this.shots.some(s=>s.sourceId===mine.id&&s.pulseSequence===frame.seq))
      frame.trace=true;
    return result;
  };
  hand.frame=function(ctx,p){
    if(!frame||ctx.canvas.id!=='arena-view')return compose.apply(this,arguments);
    frame.compose=now();
    const result=compose.apply(this,arguments);
    frame.built=now();
    return result;
  };
  hand.draw=function(ctx,p,t,light,recoil,pose){
    if(!frame||ctx.canvas.id!=='arena-view')return draw.apply(this,arguments);
    const sprite=pose.sprite,prior=ctx.drawImage;
    if(!sprite.gun||p.activeSlot!==frame.slot)q.wrong++;
    if(!sources.has(frame.slot))sources.set(frame.slot,{sprite,skin:skinForPlayerDevice(p)});
    if(sources.get(frame.slot).sprite.surface!==sprite.surface)q.wrong++;
    const job=entrySurface(sprite.surface);
    if(job&&String(job.slice(0,3))!==String([frame.slot,p.team,sprite.scale]))q.wrong++;
    frame.worker=!!job;
    frame.scale=sprite.scale;
    frame.recoil=Math.round(1000*recoil);
    ctx.drawImage=function(image){
      const result=prior.apply(this,arguments);
      if(image!==sprite.surface||frame.paint)q.wrong++;
      frame.paint=now();
      return result;
    };
    try{return draw.apply(this,arguments)}
    finally{ctx.drawImage=prior}
  };
  view.render=function(p,others,yaw,time,active){
    if(this.canvas.id!=='arena-view')return render.apply(this,arguments);
    if(!active){
      if(m.mapReady)m.waiting??=now();
      return render.apply(this,arguments);
    }
    const a=p.longAmmo;
    frame={slot:p.activeSlot,seq:p.pulseSequence,ready:p.weaponReady,trace:false,
           n:++q.frames,start:now(),loaded:a.loaded,reserve:a.reserve};
    const result=render.apply(this,arguments);
    frame.end=now();
    if(!frame.paint||this.scoped||document.hidden||p.id!==mine.id||p.activeSlot!==mine.activeSlot)q.wrong++;
    const first=q.hand.at(-1);
    if(!first||first.slot!==frame.slot||first.seq!==frame.seq||first.ready!==frame.ready)q.hand.push(frame);
    if(frame.ready)m['ready'+frame.slot]??=frame.paint;
    if(frame.trace&&frame.recoil>0&&frame.seq&&!photos[frame.seq]){
      m['visible'+frame.seq]=frame.paint;
      photos[frame.seq]=this.canvas.toDataURL('image/webp',.92).split(',')[1];
    }
    if(frame.slot===27&&q.mode==='cold'&&!m.release)releaseJobs();
    frame=null;
    return result;
  };
  window.finishEntry=async()=>{
    const result=JSON.parse(JSON.stringify(q));
    async function digest(canvas){
      const pixels=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
      const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',pixels));
      return Array.from(bytes,x=>x.toString(16).padStart(2,'0')).join('');
    }
    for(const [slot,{sprite,skin}] of sources){
      const expected=heldFirearm(selectedProp(slot,skin,0),slot,mine.team,sprite.scale);
      result.art[slot]=[await digest(sprite.surface),await digest(expected.surface)];
    }
    return result;
  };
  m.lobby=now();
}"""


def room(browser, url, mode, receipt, out):
    from frontline_load_check import register
    from lastseat_browser import ACTIVATION, DEFAULT, IDENTITY, SETTINGS, WATCH as SOCKET
    from safestop_audio import skip

    pages, errors = [], []
    code = 'EF-' + token_hex(4).upper()
    for alias in ('Copper', 'Willow'):
        p = browser.new_page(viewport=dict(width=1280, height=900))
        p.set_default_timeout(18000)
        p.on('pageerror', lambda e: errors.append(type(e).__name__))
        register(p, url)
        session = p.context.new_cdp_session(p)
        session.send('Network.enable')
        session.send('Network.setCacheDisabled', {'cacheDisabled': True})
        session.send('Emulation.setCPUThrottlingRate', {'rate': 2})
        p.add_init_script('(' + SOCKET + ')();(' + INIT.replace('MODE', mode) + ')()')
        p.goto(url + '/?world=yerevan', wait_until='domcontentloaded')
        skip(p)
        p.evaluate(ACTIVATION)
        p.evaluate(WATCH)
        assert p.evaluate(SETTINGS) == DEFAULT
        p.locator('#player-name').fill(alias)
        p.locator('#team-size').select_option('1')
        p.locator('#room-code').fill(code)
        if mode == 'prepared':
            p.wait_for_function("new Set(entry.jobs.filter(j=>j[0]===19&&j[5]).map(j=>j[1])).size===2")
        pages.append(p)

    for p in pages:
        p.locator('#join').click()
        p.wait_for_function('entry.marks.welcome')
    for p in pages:
        p.wait_for_function('entry.marks.ready19')
        p.bring_to_front()
        if p.locator('#resume').is_visible():
            p.locator('#resume').click()
        p.locator('#arena-view').focus()
        p.keyboard.press('Space')
        assert p.evaluate('state.mapRevision') == receipt['worlds']['yerevan']
    seats = [p.evaluate(IDENTITY) for p in pages]
    rows = []
    for i, p in enumerate(pages):
        peer = pages[1-i]
        p.bring_to_front()
        if p.locator('#resume').is_visible():
            p.locator('#resume').click()
        p.locator('#arena-view').focus()

        def fire(n):
            p.keyboard.press('Space')
            p.wait_for_function(f'entry.marks.visible{n}&&mine.weaponReady')
            peer.wait_for_function(f'rival.pulseSequence==={n}')

        p.wait_for_function("entry.marks.visible1&&entry.hand.at(-1).ready")
        peer.wait_for_function("rival.pulseSequence===1")
        if mode == 'prepared':
            p.wait_for_function('entry.jobs.some(j=>j[0]===27&&j[5]&&j[1]===mine.team)')
        p.locator('#loadout-toggle').click()
        p.locator('#loadout-options [data-slot="27"]').click()
        p.wait_for_function('entry.marks.ready27')
        fire(2)
        p.wait_for_function("entry.hand.at(-1).ready&&entry.hand.at(-1).seq===2")
        team = p.evaluate('mine.team')
        row = p.evaluate('finishEntry()')
        row.update(team=team, sameSeats=True, images={},
                   peer=peer.evaluate('[rival.activeSlot,rival.pulseSequence,rival.longAmmo.loaded]'))
        for n in (1, 2):
            file = out / f'{mode}-{team}-shot{n}.webp'
            file.write_bytes(b64decode(p.evaluate(f'entryPhotos[{n}]'), validate=True))
            row['images'][file.name] = sha256(file.read_bytes()).hexdigest()
        print(mode, team, row['frames'], 'frames, wrong', row['wrong'], 'hand',
              [(v['slot'], v['seq'], v['ready'], v['worker']) for v in row['hand']], flush=True)
        rows.append(row)
    assert not errors and seats == [p.evaluate(IDENTITY) for p in pages]
    assert all(p.evaluate(SETTINGS) == DEFAULT for p in pages)
    return sorted(rows, key=lambda row: row['team'] != 'cyan')


def run(game, receipt, out):
    from playwright.sync_api import sync_playwright
    from shiftfire_sound import digest, environment, hashes, local_game

    stamp = digest(game/'SHA256SUMS')
    expected = {s[66:]: s[:64] for s in (game/'SHA256SUMS').read_text('utf8').splitlines()}
    assert stamp == receipt['inventorySha256'] and expected['PrismYard.Server.dll'] == receipt['serverSha256']
    assert hashes(game) == dict(expected, SHA256SUMS=stamp)
    rows = []
    with TemporaryDirectory() as temp, sync_playwright() as pw:
        work = Path(temp)
        with local_game(work, game, environment(work)) as host:
            for mode in MODES:
                with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
                    version = browser.version
                    rows.extend(room(browser, f'http://127.0.0.1:{host.port}', mode, receipt, out))
    assert hashes(game) == dict(expected, SHA256SUMS=stamp)
    return dict(commit=receipt['commit'], archiveSha256=receipt['sha256'], serverSha256=receipt['serverSha256'],
                inventorySha256=stamp, revision=receipt['worlds']['yerevan'], reference=receipt['commit'] == PRIOR,
                world='yerevan', chrome=version, loopbackOnly=True, cacheDisabled=True, memoryHintGB=2, cpu=2,
                settings=[65, False, False, False], rows=rows)


EVENTS = [(19, 0, True, 12, 24), (19, 1, False, 11, 24), (19, 1, True, 11, 24),
          (27, 1, True, 5, 10), (27, 2, False, 4, 10), (27, 2, True, 4, 10)]


def check_row(row, revision):
    marks = row['marks']

    def ordered(*names):
        times = [marks[k] for k in names]
        assert times == sorted(times) and all(type(t) is int and t > 0 for t in times)

    assert not row['wrong'] and row['sameSeats'] and row['revision'] == revision
    assert row['accelerated'] and row['banner']
    assert row['peer'] == [27, 2, 4]
    ordered('lobby', 'join', 'socket', 'open', 'welcome', 'mapRequest', 'headers', 'layout',
            'imported', 'floor', 'dressed', 'lighting', 'renderer', 'mapReady', 'applied')
    if 'setScene' in marks:
        ordered('lighting', 'setScene', 'upload', 'bakeStart', 'bakeDone', 'setDone', 'renderer')
    ordered('welcome', 'firstState', 'playing', 'applied', 'ready19', 'key1', 'fire1', 'shot1',
            'accepted1', 'visible1', 'select', 'equip', 'equipped', 'switched', 'ready27',
            'key2', 'fire2', 'shot2', 'accepted2', 'visible2')
    assert [c[:3] for c in row['cues']] == [['pulse', 19, 1], ['swap', 27, 1], ['pulse', 27, 2]]
    for cue, a, b in zip(row['cues'], ('shot1', 'equipped', 'shot2'), ('visible1', 'ready27', 'visible2')):
        assert marks[a] <= cue[3] <= marks[b]
    assert set(row['art']) == {'19', '27'}
    for actual, reference in row['art'].values():
        assert actual == reference and re.fullmatch('[a-f0-9]{64}', actual)

    assert len(row['hand']) == len(EVENTS)
    previous = 0
    end = marks['applied']
    for frame, event in zip(row['hand'], EVENTS):
        assert tuple(frame[k] for k in ('slot', 'seq', 'ready', 'loaded', 'reserve')) == event
        assert frame['worker'] is (row['mode'] == 'prepared') and frame['scale'] in (512, 720)
        assert previous < frame['n'] <= row['frames']
        times = [frame[k] for k in ('start', 'compose', 'built', 'paint', 'end')]
        assert end <= times[0] and times == sorted(times) and times[-1] > times[0]
        previous, end = frame['n'], frame['end']
        if not frame['ready']:
            seq = str(frame['seq'])
            assert frame['trace'] and frame['recoil'] > 0
            assert frame['start'] >= marks['accepted' + seq]
            assert frame['paint'] == marks['visible' + seq]
    assert row['hand'][0]['n'] == 1
    for index, slot in ((0, 19), (3, 27)):
        frame = row['hand'][index]
        assert marks['ready'+str(slot)] == frame['paint']
        assert frame['recoil'] == 0 and not frame['trace']
    jobs = row['jobs']
    for slot, team, scale, queued, sent, received in jobs:
        assert 18 <= slot <= 64 and team in ('amber', 'cyan') and scale in (512, 720)
        assert queued > 0 and (sent is None or sent >= queued)
        assert received is None or (sent is not None and received >= sent)
    if row['mode'] == 'blocked':
        assert not jobs and set(row['blocked']) == {'equip', 'reload'}
    elif row['mode'] == 'cold':
        assert not row['blocked'] and jobs
        ordered('ready27', 'release', 'key2')
        assert any(j[3] < marks['release'] for j in jobs)
        assert all(j[4] is None or j[4] >= marks['release'] for j in jobs)
        assert any(j[5] for j in jobs)
    else:
        assert not row['blocked'] and jobs
        for index in (0, 3):
            f = row['hand'][index]
            assert any(j[:3] == [f['slot'], row['team'], f['scale']] and j[5] and j[5] <= f['compose']
                       for j in jobs)


def verify(data, folder):
    """Reconcile map entry, actual canvas hand, ammo, feedback and masked shots offline."""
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
    assert data['cpu'] == data['memoryHintGB'] == 2 and data['cacheDisabled']
    assert [(r['mode'], r['team']) for r in rows] == [
        (mode, team) for mode in MODES for team in ('cyan', 'amber')]
    art = {}
    for row in rows:
        check_row(row, data['revision'])
        for frame in row['hand']:
            key = row['team'], frame['slot'], frame['scale']
            value = row['art'][str(frame['slot'])][0]
            assert art.setdefault(key, value) == value
        assert set(row['images']) == {f"{row['mode']}-{row['team']}-shot{n}.webp" for n in (1, 2)}
        for name, stamp in row['images'].items():
            raw = (Path(folder)/name).read_bytes()
            assert raw[:4] == b'RIFF' and raw[8:12] == b'WEBP' and sha256(raw).hexdigest() == stamp

    def ms(a, b):
        return [round((row['marks'][b] - row['marks'][a])/1000, 1) for row in rows]

    return dict(teams=2, modes=3, shots=12, images=12, frames=sum(r['frames'] for r in rows),
                wrongFrames=0, joinMapMs=ms('join', 'mapReady'), buildMs=ms('lighting', 'renderer'),
                appliedReadyMs=ms('applied', 'ready19'), firstShotMs=ms('key1', 'visible1'),
                equipMs=ms('select', 'ready27'), secondShotMs=ms('key2', 'visible2'))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for field in ('game', 'receipt', 'out'):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a new directory outside the game with assertions enabled.')
    receipt = json.loads(args.receipt.read_bytes())
    args.out.mkdir(parents=True)
    data = run(args.game.resolve(), receipt, args.out)
    print(verify(data, args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data, separators=(',', ':'))+'\n').encode())
