"""Inspect live Ranked 5v5 standings and the weapon rack at narrow touch viewports."""
from argparse import ArgumentParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
import verify_web_package as package
from frontdoor_lobby import choose, lobby, menu
from frontline_load_check import register
from roundtrip_series import TAP, center, focus


SIZES = ((390, 844), (844, 390), (320, 568), (568, 320), (667, 375), (740, 360))
LAYOUT = """()=>{
  const read=s=>document.querySelector(s);
  const box=s=>{
    const element=read(s);
    if(!element?.getClientRects().length)return null;
    const {left,top,width,height}=element.getBoundingClientRect();
    return [left,top,width,height].map(x=>+x.toFixed(2));
  };
  const ids={stage:'#stage',score:'.scoreboard',series:'#series-score',mode:'#match-game-mode',
    room:'.hud-room',leave:'#leave',loadout:'#loadout',toggle:'#loadout-toggle',options:'#loadout-options',
    aim:'#aim',actions:'#round-actions',identity:'.player-tag',pulse:'#pulse-status',released:'#released'};
  const boxes=Object.fromEntries(Object.entries(ids).map(([k,v])=>[k,box(v)]));
  const overlap=(a,b)=>Math.max(0,Math.min(a[0]+a[2],b[0]+b[2])-Math.max(a[0],b[0]))*
    Math.max(0,Math.min(a[1]+a[3],b[1]+b[3])-Math.max(a[1],b[1]));
  const collisions={},outside=[];
  const names=['score','series','room','leave','loadout','actions','pulse','identity'];
  if(read('#loadout').dataset.open==='false')names.push('aim');
  for(const [i,key] of names.entries()){
    const a=boxes[key];
    if(!a)continue;
    if(a[0]<-.5||a[1]<-.5||a[0]+a[2]>innerWidth+.5||a[1]+a[3]>innerHeight+.5)outside.push(key);
    for(const other of names.slice(i+1)){
      const b=boxes[other];
      if(b&&overlap(a,b)>.5)collisions[key+'-'+other]=+overlap(a,b).toFixed(1);
    }
  }
  const {roomConfig,scores,activeCount,series,phase,players}=audit.state;
  const teams=['cyan','amber'].map(t=>players.filter(p=>p.team===t&&!p.isBot).length);
  const text=s=>read(s).innerText.trim().replace(/\\s+/g,' ');
  const rack=read('#loadout');
  return {size:[innerWidth,innerHeight],phase,activeCount,teams,mode:roomConfig.mode,modeLabel:text('#match-game-mode'),
    score:[scores.cyan,scores.amber],shown:[+text('#cyan-score'),+text('#amber-score')],
    round:series.round,seriesLabel:text('#series-score'),clock:text('#clock'),
    standings:[series.round,series.wins.cyan,series.wins.amber],
    displayed:[+text('#series-round'),+text('#series-cyan'),+text('#series-amber')],
    open:rack.dataset.open==='true',boxes,collisions,outside,
    horizontal:document.documentElement.scrollWidth-innerWidth,
    rackScroll:[rack.scrollWidth-rack.clientWidth,rack.scrollHeight-rack.clientHeight],
    options:document.querySelectorAll('#loadout-options [data-slot]').length};
}"""


# Centre each option using the rack's own scrollport, leaving the page
# scroll position alone. A partial sliver cannot count as a reachable button.
ACCESS = """()=>{
  const list=document.querySelector('#loadout-options'),start=list.scrollTop;
  const bounds=list.getBoundingClientRect(),blocked=[],sizes=[];
  const buttons=[...list.querySelectorAll('[data-slot]')];
  for(const button of buttons){
    const previous=button.getBoundingClientRect();
    list.scrollTop+=(previous.top+previous.bottom-bounds.top-bounds.bottom)/2;
    const rect=button.getBoundingClientRect();
    const hit=document.elementFromPoint(rect.x+rect.width/2,rect.y+rect.height/2);
    if(!button.contains(hit)||button.disabled||rect.top<bounds.top-1||rect.bottom>bounds.bottom+1||
       rect.left<bounds.left-1||rect.right>bounds.right+1)blocked.push(+button.dataset.slot);
    sizes.push([rect.width,rect.height]);
  }
  list.scrollTop=start;
  const minimum=[0,1].map(i=>+Math.min(...sizes.map(r=>r[i])).toFixed(2));
  return {blocked,minimum,count:buttons.length,scroll:list.scrollHeight-list.clientHeight};
}"""


def players(browser, url, errors):
    tabs = []
    for index in range(10):
        host = index == 0
        p = browser.new_page(viewport=dict(width=1280, height=800), is_mobile=host, has_touch=host)
        p.set_default_timeout(12000)
        p.on('pageerror', lambda _: errors.append('script error'))
        p.on('response', lambda r: errors.append('server error') if r.status >= 500 else None)
        p.add_init_script('('+TAP+')()')
        register(p, url)
        if index < 2:
            p.goto(url+'/?world=depot', wait_until='domcontentloaded')
            lobby(p)
            p.locator('#player-name').fill('Copper' if host else 'Willow')
            if host:
                choose(p, True, 'ranked')
                menu(p, True, False)
            p.locator('#room-code').fill('DEMO-RANK')
            p.locator('#join').click()
        else:
            # Eight isolated, verified accounts use the normal profile and socket.
            p.goto(url+'/health')
            p.evaluate("""async n=>{
              const {ensurePlayerProfile}=await import('/player-profile.js');
              await ensurePlayerProfile();
              window.seat=new WebSocket('ws://'+location.host+'/ws/DEMO-RANK?name=Bench'+n+
                '&world=depot&gameMode=ranked&size=5&modelId=fitter&accessMode=open');
            }""", index)
        p.wait_for_function("audit.state?.roomConfig.mode==='ranked'")
        tabs.append(p)
        print('Joined', index+1, flush=True)
    for tab in tabs:
        tab.wait_for_function("audit.state.phase==='playing'&&audit.state.activeCount===10")
    return tabs


def score(tabs):
    shooter, target = tabs[:2]
    center(shooter)
    center(target)
    focus(shooter)
    shooter.keyboard.down('c')
    shooter.wait_for_function('audit.me.crouching')
    try:
        for _ in range(3):
            shooter.wait_for_function('audit.me.weaponReady')
            shooter.keyboard.press('Space')
            shooter.wait_for_timeout(360)
    finally:
        shooter.keyboard.up('c')
    for p in tabs:
        p.wait_for_function('audit.state.scores.cyan===1')


def change(p, slot):
    p.locator(f'#loadout-options [data-slot="{slot}"]').tap()
    p.wait_for_function("n=>audit.me.activeSlot===n&&audit.me.weaponReady", arg=slot)
    p.wait_for_function("document.querySelector('#loadout').dataset.open==='false'")
    return p.evaluate('audit.me.activeSlot')


def record(p, out):
    samples = []
    for w, h in SIZES:
        p.set_viewport_size(dict(width=w, height=h))
        p.wait_for_timeout(240)
        p.evaluate("document.querySelector('#stage').scrollIntoView({block:'start',behavior:'instant'})")
        for opened in (False, True):
            if (p.locator('#loadout').get_attribute('data-open') == 'true') != opened:
                p.locator('#loadout-toggle').tap()
            p.wait_for_timeout(220)
            row = p.evaluate(LAYOUT)
            assert row['size'] == [w, h] and row['open'] == opened
            print(w, h, opened, row['collisions'], row['outside'], row['modeLabel'], row['seriesLabel'], flush=True)
            picture = out/f'{w}x{h}-{"open" if opened else "closed"}.jpg'
            mask = [p.locator(s) for s in ('#room-display', '#name-display')]
            p.screenshot(path=picture, quality=90, mask=mask, mask_color='#252836')
            row['image'] = picture.name
            row['sha256'] = package.sha(picture.read_bytes())
            if opened:
                row['access'] = p.evaluate(ACCESS)
                print('Rack', row['access'], flush=True)
                if not row['access']['blocked']:
                    row['swaps'] = [change(p, 33)]
                    p.locator('#loadout-toggle').tap()
                    row['swaps'].append(change(p, 19))
                else:
                    p.locator('#loadout-toggle').tap()
            samples.append(row)
    return samples


def run(game, out, receipt, reference):
    out.mkdir(exist_ok=False, parents=True)
    info = json.loads(receipt.read_bytes())
    assert package.sha((game/package.DLL).read_bytes()) == info['serverSha256']
    assert package.sha((game/'SHA256SUMS').read_bytes()) == info['inventorySha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        checksum, name = line.split('  ', 1)
        assert (game/name).resolve().is_relative_to(game) and package.sha((game/name).read_bytes()) == checksum
    errors = []
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        with package.local_game(root, game, package.environment(root)) as server:
            with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
                tabs = players(browser, f'http://127.0.0.1:{server.port}', errors)
                score(tabs)
                rows = record(tabs[0], out)
                report = dict(reference=reference, chrome=browser.version, commit=info['commit'],
                              archive=info['sha256'], server=info['serverSha256'], samples=rows)
    (out/'results.json').write_bytes((json.dumps(report, indent=2)+'\n').encode())
    assert not errors
    for row in rows:
        assert row['phase'] == 'playing' and row['mode'] == 'ranked'
        assert row['teams'] == [5, 5] and row['activeCount'] == 10
        assert row['round'] == 1 and row['score'] == row['shown'] == [1, 0]
        assert row['standings'] == row['displayed'] == [1, 0, 0]
        assert row['modeLabel'] == 'Ranked 5v5' and row['clock']
        shown = ('score', 'series', 'mode', 'loadout', 'toggle', 'actions')
        assert all(row['boxes'][key] for key in shown) and not row['boxes']['released']
        if not reference:
            assert not row['horizontal'] and not row['outside'] and not row['collisions'], row
            if row['open']:
                assert row['access']['count'] == 21 and not row['access']['blocked'], row
                assert row['swaps'] == [33, 19]


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--reference', action='store_true')
    args = parser.parse_args()
    package.require(__debug__, 'Use Python assertions')
    run(args.game.resolve(), args.out.resolve(), args.receipt, args.reference)
