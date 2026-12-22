"""Cancel a live AK-47 reload with K, reselect by keyboard and check both browsers."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, digest, focus, join, setup

BASELINE = '165bee1ceda50acd537d8c7cf4f780adf42c00d3'


# Observe each client after the passive room audit. Compare the first hand
# actually drawn with an independent render made only after play finishes.
WATCH = """async team=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const {heldBlade}=await import('/assets/arda/devices/held-blade.js');
  const q=window.swap={frames:0,layouts:[],wrong:0,wire:[],draws:[],keys:[],cues:[],steps:[],split:[0,0]};
  const images={},sources=[];
  const mine=()=>audit.me?.team===team;
  const actor=()=>audit.state.players.find(p=>p.team===team);
  const live=()=>audit.state?.phase==='playing'&&audit.state.activeCount===2&&!audit.state.heldCount;
  const stats=p=>{
    const m=p.longAmmo;
    return [p.activeSlot,p.pulseSequence,m?.loaded??null,m?.reserve??null,!!m?.reloading,
      m?.reloadStartedSequence??0,m?.reloadCompletedSequence??0];
  };
  const push=(rows,row)=>{if(String(row)!==String(rows.at(-1)))rows.push(row)};
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!e.isTrusted||!live())return;
        const s=audit.state;
        if(s.players.some(p=>p.isBot)||s.activeCount!==2||s.heldCount||s.scores.cyan||s.scores.amber)q.wrong++;
        push(q.wire,stats(actor()));
      });
    }
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(live()&&d.actorId===actor().id)q.cues.push([d.cue,d.slot,d.pulseSequence]);
  });
  addEventListener('keydown',e=>{
    if(live()&&e.isTrusted)q.keys.push([e.code,e.repeat,e.shiftKey,
      document.activeElement.dataset.slot??document.activeElement.id]);
  },true);
  const proto=HeldDeviceView.prototype,draw=proto.draw,render=ArenaView.prototype.render;
  let painted,composed;
  // Guns are composed in ArenaView. Blades are composed by draw's default
  // argument, so observe the very same frame function in both cases.
  const compose=proto.frame;
  proto.frame=function(){
    composed=compose.apply(this,arguments);
    return composed;
  };
  proto.draw=function(ctx,p,t,light,motion,frame){
    if(!live()||ctx.canvas.id!=='arena-view')return draw.apply(this,arguments);
    const calls=[],original=ctx.drawImage;
    ctx.drawImage=function(...args){calls.push(args[0]);return original.apply(this,args)};
    try{draw.apply(this,arguments)}finally{ctx.drawImage=original}
    const sprite=(frame??composed).sprite,m=p.longAmmo;
    if(calls.length===3&&m?.reloading){
      const {receiver,magazine,support}=sprite.reloadLayers();
      if(calls[0]!==magazine||calls[1]!==receiver||calls[2]!==support)q.wrong++;
      q.split[m.reloadStartedSequence-1]++;
    }else if(calls.length!==1||calls[0]!==sprite.surface)q.wrong++;
    painted={sprite,slot:p.activeSlot,count:calls.length};
  };
  ArenaView.prototype.render=function(player,all,yaw,t,active){
    if(!active||this.canvas.id!=='arena-view'||!live())return render.apply(this,arguments);
    painted=composed=null;
    const result=render.apply(this,arguments);
    const p=mine()?player:all.find(a=>a.team===team);
    q.frames++;
    if(!p||!painted||painted.slot!==player.activeSlot||this.scoped){q.wrong++;return result}
    const row=stats(p),m=p.longAmmo;
    if(String(row)!==String(stats(actor())))q.wrong++;
    push(q.draws,row);
    const {sprite,slot,count}=painted;
    if(slot!==(mine()?p.activeSlot:19)||!!sprite.blade!==(slot===35)||skinForPlayerDevice(player)!==null)
      q.wrong++;
    const box=e=>{
      if(e.hidden)return null;
      const r=e.getBoundingClientRect();
      return [r.x,r.y,r.width,r.height].map(v=>Math.round(v*100)/100);
    };
    const controls=document.getElementById('round-actions');
    const layout=[slot,this.canvas.width,this.canvas.height,sprite.scale,box(this.canvas),
      box(controls),...['use-device','team-beacon','reload-device'].map(id=>box(document.getElementById(id)))];
    const last=q.layouts.at(-1);
    if(last&&String(last.boxes)===String(layout))last.frames++;
    else q.layouts.push({first:q.frames,frames:1,boxes:layout});
    if(sources.at(-1)?.surface!==sprite.surface){
      sources.push(sprite);
      q.steps.push({slot,scale:sprite.scale,frame:q.frames,row,count,view:[this.canvas.width,this.canvas.height],
        name:document.querySelector('.loadout-current span').textContent});
    }
    const capture=tag=>{
      if(tag in images)return;
      const c=images[tag]=document.createElement('canvas');
      c.width=this.canvas.width;c.height=this.canvas.height;
      c.getContext('2d').drawImage(this.canvas,0,0);
    };
    if(mine()){
      if(m?.reloading&&count===3&&m.reloadRemainingMs<=m.reloadDurationMs*.58)
        capture(m.reloadStartedSequence===1?'cancel':'complete');
      if(slot===35)capture('knife');
      if(slot===33&&!m.reloading){
        if(!p.pulseSequence)capture('first');
        else if(m.reloadCompletedSequence)capture('loaded');
        else if(p.pulseSequence===2)capture('fresh');
        else if(m.reloadStartedSequence)capture('back');
      }
    }
    return result;
  };
  window.hasImage=tag=>!!images[tag];
  window.shots=()=>Object.fromEntries(Object.entries(images).map(([tag,c])=>
    [tag,c.toDataURL('image/webp',.86).split(',')[1]]));
  window.readSwap=async()=>{
    const snapshot=structuredClone(q);
    snapshot.commands=audit.sent.filter(e=>['pulse','reload','equip'].includes(e[1])).map(e=>[e[1],e[2]]);
    async function digest(surface){
      const bytes=surface.getContext('2d').getImageData(0,0,surface.width,surface.height).data;
      const hash=await crypto.subtle.digest('SHA-256',bytes);
      return [...new Uint8Array(hash)].map(v=>v.toString(16).padStart(2,'0')).join('');
    }
    for(const [i,step] of snapshot.steps.entries()){
      const make=step.slot===35?heldBlade:heldFirearm;
      const expected=make(selectedProp(step.slot,null),step.slot,audit.me.team,step.scale);
      step.actual=await digest(sources[i].surface);
      step.expected=await digest(expected.surface);
    }
    return snapshot;
  };
}"""


def choose_ak(p):
    # AK-47 is outside the numbered quick slots. Navigate the real rack,
    # whose initial focus is always the selected weapon.
    for _ in range(10):
        if p.evaluate("document.activeElement.id==='loadout-toggle'"):
            break
        p.keyboard.press('Tab')
    assert p.evaluate("document.activeElement.id==='loadout-toggle'")
    p.keyboard.press('Enter')
    p.locator('#loadout-options').wait_for(state='visible')
    offset = p.evaluate("""()=>{
        const list=Array.from(document.querySelectorAll('#loadout-options [data-slot]'));
        return list.findIndex(e=>e.dataset.slot==='33')-list.indexOf(document.activeElement);
    }""")
    for _ in range(abs(offset)):
        p.keyboard.press('Tab' if offset > 0 else 'Shift+Tab')
    assert p.evaluate("document.activeElement.dataset.slot==='33'")
    p.keyboard.press('Enter')
    p.wait_for_function("document.activeElement.id==='arena-view'&&audit.me.activeSlot===33")


def trial(browser, url, receipt, out, side):
    from changeover_tabs import picture
    from lastseat_browser import DEFAULT, SETTINGS
    errors = []
    pages = setup(browser, url, errors)
    team = TEAMS[side]
    for p in pages:
        p.evaluate(WATCH, team)
    join(pages, 'casual', 'MS-'+token_hex(4))
    a, b = pages[side], pages[1-side]
    for p in pages:
        assert p.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
    assert a.evaluate('audit.me.team') == team
    identity = '[audit.me.id,audit.me.spawnSequence,audit.state.matchId,audit.state.roundId]'
    seats = [p.evaluate(identity) for p in pages]
    views = {}

    def check(tag, state):
        for p in (a,b):
            p.wait_for_function('s=>String(swap.draws.at(-1))===String(s)', arg=state, polling=10)
        views[tag] = a.evaluate("""()=>{
          const r=document.getElementById('reload-device');
          return [document.activeElement.id,document.querySelector('.loadout-current span').textContent,
            r.hidden?null:r.textContent,r.hidden?null:r.getAttribute('aria-disabled')];
        }""")
        print(team, tag, state, views[tag], flush=True)

    focus(a)
    check('start', STATES[0])
    choose_ak(a)
    check('first', STATES[1])
    a.keyboard.press('Space')
    check('fire', STATES[2])
    a.keyboard.down('r')
    check('loading', STATES[3])
    a.wait_for_function("hasImage('cancel')", polling=10)
    a.keyboard.press('k')
    check('knife', STATES[4])
    choose_ak(a)
    check('back', STATES[5])
    a.keyboard.down('r')
    resumed = a.evaluate('performance.now()')
    a.wait_for_timeout(1510)
    settled = int(a.evaluate('performance.now()') - resumed)
    a.keyboard.up('r')
    check('settled', STATES[5])
    a.keyboard.press('Space')
    check('fresh', STATES[6])
    a.keyboard.press('r')
    check('again', STATES[7])
    a.wait_for_function("hasImage('complete')")
    check('loaded', STATES[8])
    a.wait_for_timeout(200)
    actor, peer = [p.evaluate('readSwap()') for p in (a,b)]
    print(team, 'frames', actor['frames'], peer['frames'], 'hand stages',
          [(s['slot'], s['view'], s['scale']) for s in actor['steps']], flush=True)
    images = {}
    for tag, raw in a.evaluate('shots()').items():
        name = team+'-'+tag+'.webp'
        images[name] = picture(out,name,raw)
    assert [p.evaluate(identity) for p in pages] == seats
    for p in pages:
        assert p.evaluate(SETTINGS) == DEFAULT
        p.context.close()
    assert not errors
    return dict(team=team, views=views, images=images, actor=actor, peer=peer,
                sameSeats=True, sound=DEFAULT, settledMs=settled)


STATES = [[19, 0, 12, 24, False, 0, 0], [33, 0, 12, 24, False, 0, 0],
          [33, 1, 11, 24, False, 0, 0], [33, 1, 11, 24, True, 1, 0],
          [35, 1, None, None, False, 0, 0], [33, 1, 11, 24, False, 1, 0],
          [33, 2, 10, 24, False, 1, 0], [33, 2, 10, 24, True, 2, 0],
          [33, 2, 12, 22, False, 2, 1]]


def run(game, receipt, out):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment, hashes, local_game
    inventory = game/'SHA256SUMS'
    assert digest(inventory) == receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll') == receipt['serverSha256']
    expected = {s[66:]: s[:64] for s in inventory.read_text('utf8').splitlines()}
    assert hashes(game) == dict(expected, SHA256SUMS=digest(inventory))
    out.mkdir(parents=True)
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work, game, environment(work)) as host:
            with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
                rows = [trial(browser, f'http://127.0.0.1:{host.port}', receipt, out, side) for side in range(2)]
                version = browser.version
    return dict(commit=receipt['commit'], archiveSha256=receipt['sha256'], serverSha256=receipt['serverSha256'],
                inventorySha256=receipt['inventorySha256'], world='depot', revision=receipt['worlds']['depot'],
                loopbackOnly=True, chrome=version, rows=rows)


def check_controls(actor, views):
    assert actor['commands'] == [['equip', 33], ['pulse', None], ['reload', None], ['equip', 35],
                                 ['equip', 33], ['pulse', None], ['reload', None]]
    keys = actor['keys']
    # Check both rack selections including the second trip with R still down.
    # Shift+Tab goes backwards from the selected knife to the rifle.
    gameplay = [(key, repeat, target) for key, repeat, _, target in keys if key not in ('Tab', 'ShiftLeft')]
    open_rack = [('Enter', False, 'loadout-toggle'), ('Enter', False, '33')]
    fire, reload = ('Space', False, 'arena-view'), ('KeyR', False, 'arena-view')
    expected = open_rack + [fire, reload, ('KeyK', False, 'arena-view')] + open_rack
    assert gameplay == expected + [('KeyR', True, 'arena-view'), fire, reload]
    assert [target for key, _, shift, target in keys if key == 'Tab' and shift] == ['35', '34']
    tags = ('start', 'first', 'fire', 'loading', 'knife', 'back', 'fresh', 'again', 'loaded')
    assert set(views) == set(tags) | {'settled'} and views['back'] == views['settled']
    for name, state in zip(tags, STATES, strict=True):
        slot, _, loaded, reserve, reloading, *_ = state
        if slot == 35:
            assert views[name] == ['arena-view', 'Chroma Crescent', None, None]
        else:
            label = 'Reloading' if reloading else 'Reload'
            text = f'{label} · {loaded}/12 +{reserve} · Auto · steady'
            disabled = 'true' if reloading or loaded == 12 else 'false'
            assert views[name] == ['arena-view', 'AK-47' if slot == 33 else 'M4A4', text, disabled]


def check_frames(client, actor, team, reference, art):
    assert client['wire'] == client['draws'] == STATES
    assert client['frames'] and not client['wrong']
    assert client['cues'] == [['swap', 33, 0], ['pulse', 33, 1], ['swap', 35, 1], ['swap', 33, 1],
                              ['pulse', 33, 2], ['long-reload-complete', 33, 2]]
    if actor:
        assert len(client['split']) == 2 and min(client['split']) > 0
    else:
        assert client['split'] == [0, 0] and not client['keys'] and not client['commands']

    # The run-length entries cover every frame. Compare CSS bounds, physical
    # canvas dimensions and the actual hand scale independently of screenshots.
    layouts = client['layouts']
    base = layouts[0]['boxes']
    first, frame = [], 1
    views, buttons, reloads = set(), set(), set()
    for entry in layouts:
        assert entry['first'] == frame and entry['frames'] > 0
        frame += entry['frames']
        slot, width, height, scale, canvas, group, fire, beacon, reload = entry['boxes']
        assert abs(canvas[2]-width) < 1 and abs(canvas[3]-height) < 1
        assert scale == (512 if min(width*.48, height*.76) < 400 else 720)
        assert (reload is None) == (slot == 35)
        for x, y, w, h in (canvas, group, fire, beacon, *([reload] if reload else [])):
            assert min(x, y) >= 0 and min(w, h) > 0 and x+w <= 1281 and y+h <= 801
        views.add((width, height, scale, *canvas))
        buttons.add((*group, *fire, *beacon))
        if reload:
            reloads.add(tuple(reload))
        if not first or first[-1]['boxes'][0] != slot:
            first.append(entry)
    assert frame == client['frames'] + 1
    if actor and reference:
        assert len(views) == 2 and len(buttons) >= 3 and len(reloads) >= 2
        assert base[1:4] == [1176, 504, 512] and first[2]['boxes'][1:4] == [1176, 540, 720]
    else:
        assert len(views) == len(buttons) == len(reloads) == 1

    indices = [0, 1, 4, 5] if actor else [0]
    for index, step, entry in zip(indices, client['steps'], first, strict=True):
        slot = STATES[index][0]
        assert step['row'] == STATES[index] and step['slot'] == slot and step['count'] == 1
        assert step['name'] == {19:'M4A4', 33:'AK-47', 35:'Chroma Crescent'}[slot]
        assert step['frame'] == entry['first']
        assert entry['boxes'][:4] == [slot, *step['view'], step['scale']]
        stamp = step['actual']
        assert re.fullmatch('[a-f0-9]{64}', stamp) and stamp == step['expected']
        assert art.setdefault((team, slot, step['scale']), stamp) == stamp
    return client['frames']


def verify(data, folder, reference=False):
    """Check keyboard actions, actual first-frame sprites, HUD, reload and geometry offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from shiftfire_effects import webp_size
    private = (r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|'
               r'password|localhost|cookie|token|MS-[0-9a-f]{8}')
    assert not re.search(private, json.dumps(data), re.I)
    assert data['world'] == 'depot' and data['loopbackOnly'] is True
    assert re.fullmatch('[a-f0-9]{40}', data['commit'])
    assert reference is (data['commit'] == BASELINE)
    assert re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    for key in ('archiveSha256', 'serverSha256', 'inventorySha256', 'revision'):
        assert re.fullmatch('[a-f0-9]{64}', data[key])
    assert [row['team'] for row in data['rows']] == list(TEAMS)
    art = {}
    frames = 0
    for side, row in enumerate(data['rows']):
        team = row['team']
        assert row['sameSeats'] is True and row['sound'] == [65, False, False, False]
        assert row['settledMs'] >= 1350
        check_controls(row['actor'], row['views'])
        frames += check_frames(row['actor'], True, team, reference, art)
        frames += check_frames(row['peer'], False, TEAMS[1-side], reference, art)
        names = ('first', 'cancel', 'knife', 'back', 'fresh', 'complete', 'loaded')
        assert set(row['images']) == {team+'-'+tag+'.webp' for tag in names}
        for tag, step in zip(names, (1, 1, 2, 3, 3, 3, 3), strict=True):
            name = team+'-'+tag+'.webp'
            path = Path(folder)/name
            assert digest(path) == row['images'][name]
            assert webp_size(path.read_bytes()) == row['actor']['steps'][step]['view']
    assert len(art) == len(set(art.values())) == 6
    return dict(rooms=2, shots=4, interrupted=2, reloads=2, swaps=6, frames=frames, wrongFrames=0,
                canvasJumps=4 if reference else 0, images=14)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game', 'receipt', 'out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use a new directory outside the game.')
    report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve())
    print(verify(report, args.out, reference=report['commit'] == BASELINE))
    (args.out/'summary.json').write_bytes((json.dumps(report, separators=(',', ':'))+'\n').encode())
