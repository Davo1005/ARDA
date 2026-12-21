"""Check the AK-47's partial and canceled reloads and real held triggers on both teams."""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beacon_input as harness

SLOT = 33
CAPACITY = 12
CADENCE = 250
RELOAD = 1350
PICTURES = ('before', 'loading', 'after', 'dry')

# Observe both recipients of each authoritative transition. Keep only the
# magazine counters, server clock, checked use sequence and trusted key edges.
WATCH = """local=>{
  const q=window.triggerAudit={frames:[],commands:[],edges:[],held:false,shots:[],errors:0};
  const actor=()=>local?mine:rival;
  const now=()=>state.inputTimeMs;
  q.read=()=>{
    const p=actor(),m=p.longAmmo;
    return [p.activeSlot,p.pulseSequence,...(m?[m.loaded,m.reserve,m.reloadStartedSequence,
            m.reloadCompletedSequence,m.emptySequence,m.reloading]:[])];
  };
  let last='',previous=0;
  const sample=()=>{
    const p=actor(),m=p.longAmmo;
    if(p.activeSlot===19 && !last)return;
    if(p.activeSlot===33){
      const profile=[m.capacity,m.cadenceMs,m.reloadDurationMs,m.automatic];
      q.profile??=profile;
      if(String(q.profile)!==String(profile))q.errors++;
    }
    const row=q.read(),key=String(row);
    if(key===last)return;
    if(p.pulseSequence!==previous){
      const u=p.lastLongUse;
      if(u?.sourceId!==p.id||u?.slot!==p.activeSlot||u?.pulseSequence!==p.pulseSequence||
         !['hit','miss'].includes(u?.outcome))q.errors++;
      q.shots.push(p.pulseSequence);
      previous=p.pulseSequence;
    }
    last=key;
    q.frames.push([now(),...row]);
  };
  ws.addEventListener('message',sample);
  q.finish=()=>{
    ws.removeEventListener('message',sample);
    const {frames,errors,profile,shots}=q;
    return {frames,errors,profile,shots};
  };
  if(!local)return;
  for(const type of ['keydown','keyup'])addEventListener(type,e=>{
    if(!['Space','KeyR','KeyK'].includes(e.code))return;
    if(!e.isTrusted||e.repeat)q.errors++;
    if(e.code==='Space')q.held=type==='keydown';
    q.edges.push([now(),type,e.code]);
  },true);
  const send=ws.send;
  ws.send=function(raw){
    const m=JSON.parse(raw);
    if(m.type==='pulse'&&!q.held)q.errors++;
    if(['pulse','reload','equip'].includes(m.type))q.commands.push(m.type==='equip'?'equip-'+m.slot:m.type);
    return send.call(this,raw);
  };
  q.snap=()=>{
    const button=document.querySelector('#reload-device');
    return {time:now(),ammo:q.read(),held:q.held,commands:q.commands.length,
      hud:button.innerText,disabled:button.getAttribute('aria-disabled')==='true',
      marked:button.hasAttribute('data-empty'),status:document.querySelector('#pulse-status').textContent};
  };
  window.cues.length=0;
}"""


def trial(page, peer, team, out):
    page.bring_to_front()
    if page.locator('#resume').is_visible():
        page.locator('#resume').click()
    page.locator('#arena-view').focus()
    page.evaluate(WATCH, True)
    peer.evaluate(WATCH, False)
    keys = page.keyboard
    images, samples = {}, {}

    def both(test):
        for p, name in ((page, 'mine'), (peer, 'rival')):
            p.wait_for_function(test.replace('actor', name), timeout=9000, polling=20)

    def select():
        page.locator('#loadout-toggle').click()
        page.locator(f'#loadout-options [data-slot="{SLOT}"]').click()
        both(f'actor.activeSlot==={SLOT} && actor.weaponReady')
        page.locator('#arena-view').focus()

    def note(tag):
        row = page.evaluate('triggerAudit.snap()')
        assert row['ammo'] == peer.evaluate('triggerAudit.read()')
        samples[tag] = row
        if tag in PICTURES:
            path = out/f'{team}-{tag}.png'
            page.screenshot(path=path, mask=[page.locator('#room-display')], mask_color='#18212b')
            images[path.name] = harness.digest(path)
        print(team, tag, row['ammo'], row['commands'], flush=True)

    def taps(start, end):
        for shot in range(start, end+1):
            page.wait_for_function('mine.weaponReady')
            keys.press('Space')
            both(f'actor.pulseSequence==={shot}')

    def depletion(end, tag):
        page.wait_for_function('mine.weaponReady')
        keys.down('Space')
        both(f'actor.pulseSequence==={end} && !actor.longAmmo.loaded')
        note(tag+'Zero')
        page.wait_for_function(f'state.inputTimeMs>={samples[tag+"Zero"]["time"]+3*CADENCE}')
        note(tag+'Held')
        keys.up('Space')

    def away():
        keys.press('k')
        both('actor.activeSlot===35')
        select()

    select()
    note('start')
    taps(1, 4)
    keys.press('r')
    both('actor.longAmmo.reloadCompletedSequence===1')
    note('topUp')
    depletion(16, 'reserve')
    # An empty press initiates a reload only while rounds remain in reserve.
    keys.press('Space')
    both('actor.longAmmo.reloadCompletedSequence===2')
    note('recovered')
    taps(17, 26)
    page.wait_for_function('mine.weaponReady && mine.feedback===0')
    note('before')
    keys.press('r')
    both('actor.longAmmo.reloading')
    note('interrupted')
    away()
    note('returned')
    page.wait_for_function(f'state.inputTimeMs>={samples["interrupted"]["time"]+RELOAD+CADENCE}')
    note('cancelled')
    keys.press('r')
    both('actor.longAmmo.reloading')
    # A press inside the new reload must not become a deferred burst.
    keys.down('Space')
    page.wait_for_function('mine.longAmmo.reloading && mine.longAmmo.reloadRemainingMs < 840')
    note('loading')
    both('actor.longAmmo.reloadCompletedSequence===3')
    page.wait_for_function('until=>state.inputTimeMs>=until', arg=page.evaluate('state.inputTimeMs')+2*CADENCE)
    note('after')
    keys.up('Space')
    depletion(36, 'final')
    keys.press('r')
    keys.down('Space')
    both('actor.longAmmo.emptySequence===2')
    page.wait_for_timeout(3*CADENCE+80)
    note('dry')
    keys.up('Space')
    away()
    keys.press('r')
    page.wait_for_function('until=>state.inputTimeMs>=until', arg=page.evaluate('state.inputTimeMs')+RELOAD)
    note('stillDry')
    local, remote = (p.evaluate('triggerAudit.finish()') for p in (page, peer))
    assert local == remote
    inputs = page.evaluate("""()=>({commands:triggerAudit.commands,edges:triggerAudit.edges,
      sounds:cues.filter(([cue,self])=>self&&['pulse','long-reload-complete','long-empty'].includes(cue))
        .map(([cue])=>cue)})""")
    return dict(team=team, samples=samples, images=images, peerMatched=True, **local, **inputs)


def verify_row(row):
    assert row['sameSeats'] and row['peerMatched'] and row['errors'] == 0
    assert row['profile'] == [CAPACITY, CADENCE, RELOAD, True]
    assert row['shots'] == list(range(1, 37))
    assert set(row['images']) == {f"{row['team']}-{tag}.png" for tag in PICTURES}
    assert all(re.fullmatch('[0-9a-f]{64}', value) for value in row['images'].values())

    # Every round is either still loaded, held in reserve or spent, including
    # the gap after canceling the reload and returning to this same slot.
    frames = row['frames']
    expected = []
    moments = {}

    def mag(shot, reserve, starts, done, empty, reloading=False):
        loaded = 3*CAPACITY-shot-reserve
        assert 0 <= loaded <= CAPACITY
        return [SLOT, shot, loaded, reserve, starts, done, empty, reloading]

    def record(label, state):
        moments[label] = len(expected)
        expected.append(state)

    record('start', mag(0, 24, 0, 0, 0))
    expected.extend(mag(n, 24, 0, 0, 0) for n in range(1, 5))
    record('firstStart', mag(4, 24, 1, 0, 0, True))
    record('topUp', mag(4, 20, 1, 1, 0))
    expected.extend(mag(n, 20, 1, 1, 0) for n in range(5, 16))
    record('reserveZero', mag(16, 20, 1, 1, 0))
    record('emptyStart', mag(16, 20, 2, 1, 1, True))
    record('recovered', mag(16, 8, 2, 2, 1))
    expected.extend(mag(n, 8, 2, 2, 1) for n in range(17, 26))
    record('before', mag(26, 8, 2, 2, 1))
    record('interrupted', mag(26, 8, 3, 2, 1, True))
    expected.append([35, 26])
    record('returned', mag(26, 8, 3, 2, 1))
    record('loading', mag(26, 8, 4, 2, 1, True))
    record('after', mag(26, 0, 4, 3, 1))
    expected.extend(mag(n, 0, 4, 3, 1) for n in range(27, 36))
    record('finalZero', mag(36, 0, 4, 3, 1))
    record('dry', mag(36, 0, 4, 3, 2))
    expected.append([35, 36])
    record('stillDry', mag(36, 0, 4, 3, 2))
    assert [f[1:] for f in frames] == expected
    times = [f[0] for f in frames]
    assert times == sorted(times)
    for started, finished in (('firstStart', 'topUp'), ('emptyStart', 'recovered'), ('loading', 'after')):
        assert times[moments[finished]]-times[moments[started]] >= RELOAD-1
    assert times[moments['returned']]-times[moments['interrupted']] < RELOAD

    # Exactly two explicit empty presses, one with reserve and one without,
    # may emit empty cues. Holding past zero may not synthesize either one.
    pulse = ['pulse']
    complete = ['long-reload-complete']
    click = ['long-empty']
    assert row['sounds'] == pulse*4+complete+pulse*12+click+complete+pulse*10+complete+pulse*10+click
    swap = ['equip-35', 'equip-33']
    assert row['commands'] == (['equip-33']+pulse*4+['reload']+pulse*23+['reload']+
                               swap+['reload']+pulse*11+swap)
    keys = ['Space']*4+['KeyR']+['Space']*12+['KeyR', 'KeyK', 'KeyR', 'Space',
                                             'Space', 'KeyR', 'Space', 'KeyK', 'KeyR']
    edges = row['edges']
    assert [e[1:] for e in edges] == [[event, key] for key in keys for event in ('keydown', 'keyup')]
    assert [e[0] for e in edges] == sorted(e[0] for e in edges)
    # Bound both actual bursts, and the deliberately ignored press during
    # reload, by the authoritative states immediately around each key edge.
    for n, first, last in ((5, 'topUp', 'reserveZero'), (20, 'loading', 'after'),
                           (21, 'after', 'finalZero'), (23, 'finalZero', 'dry')):
        start, end = moments[first], moments[last]
        assert times[start] <= edges[2*n][0] <= times[start+1]
        assert times[end] <= edges[2*n+1][0] <= times[end+1]

    samples = row['samples']
    totals = dict(start=1, topUp=6, reserveZero=18, reserveHeld=18, recovered=19, before=29,
                  interrupted=30, returned=32, cancelled=32, loading=33, after=33, finalZero=43,
                  finalHeld=43, dry=44, stillDry=46)
    aliases = dict(reserveHeld='reserveZero', cancelled='returned', finalHeld='finalZero')
    held = dict(reserveZero=5, reserveHeld=5, loading=20, after=20, finalZero=21, finalHeld=21, dry=23)
    assert samples.keys() == totals.keys()
    previous = 0
    for tag, count in totals.items():
        obs = samples[tag]
        index = moments[aliases.get(tag, tag)]
        assert obs['ammo'] == expected[index] and obs['commands'] == count
        assert previous <= obs['time'] and times[index] <= obs['time']
        if index+1 < len(frames):
            assert obs['time'] <= times[index+1]
        previous = obs['time']
        assert obs['held'] == (tag in held)
        if tag in held:
            pos = 2*held[tag]
            assert edges[pos][0] <= previous <= edges[pos+1][0]
        _, _, loaded, reserve, _, _, _, loading = obs['ammo']
        action = 'Reloading' if loading else 'Reload'
        assert obs['hud'] == f'{action} · {loaded}/{CAPACITY} +{reserve} · Auto · steady'
        assert obs['disabled'] == (loading or loaded == CAPACITY or not reserve)
        assert obs['marked'] == (loaded == 0 and not loading)
    for stage in ('reserve', 'final'):
        assert samples[stage+'Held']['time']-samples[stage+'Zero']['time'] >= 3*CADENCE
    assert samples['cancelled']['time']-samples['interrupted']['time'] >= RELOAD+CADENCE
    assert samples['after']['time']-times[moments['after']] >= 2*CADENCE
    assert samples['stillDry']['time']-times[moments['stillDry']] >= RELOAD
    assert samples['reserveHeld']['status'] == 'Empty · R to reload'
    assert all(samples[key]['status'] == 'Empty' for key in ('finalHeld', 'dry', 'stillDry'))


def verify(data):
    """Offline validator, including every accepted use and intermediate reload state."""
    assert re.fullmatch('[0-9a-f]{40}', data['commit']) and re.fullmatch('[0-9a-f]{64}', data['archiveSha256'])
    assert data['world'] == harness.WORLD and data['sound'] == harness.DEFAULT
    assert sorted(r['team'] for r in data['rows']) == ['amber', 'cyan']
    for row in data['rows']:
        verify_row(row)


if __name__ == '__main__':
    harness.main(trial, verify, __doc__)
