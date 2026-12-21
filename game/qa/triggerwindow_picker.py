"""Reproduce a desktop picker closing after release of the sprint keys."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, digest, focus, join, save, setup

WATCH="""()=>{
  const rack=document.querySelector('#loadout'),group=document.querySelector('#loadout-options');
  const state=()=>[qa.me.activeSlot,Math.round(qa.me.x*1000),Math.round(qa.me.z*1000),
                   qa.me.sprinting,group.contains(document.activeElement),rack.dataset.open==='true'];
  window.begin=()=>{
    const start=performance.now();
    window.sample={events:[],positions:[]};
    const record=()=>{
      if(!window.sample)return;
      const r=[Math.round(performance.now()-start),...state()];
      const a=sample.positions.at(-1);
      if(!a||a.slice(1).some((v,i)=>v!==r[i+1]))sample.positions.push(r);
      requestAnimationFrame(record);
    };
    record();
  };
  new MutationObserver(()=>{
    if(window.sample)sample.events.push(state());
  }).observe(rack,{attributes:true,attributeFilter:['data-open']});
  window.finish=()=>{const data=sample;window.sample=null;return data};
}"""


def exercise(p,team,delay,out,reference):
    focus(p)
    p.wait_for_timeout(1250)
    p.keyboard.press('2')
    p.wait_for_function('qa.me.activeSlot===18&&qa.me.weaponReady')
    p.keyboard.press('Space')
    p.wait_for_function('qa.me.longAmmo.loaded===9&&qa.me.weaponReady')
    toggle=p.locator('#loadout-toggle')
    p.keyboard.down('Shift')
    p.keyboard.down('d')
    p.wait_for_function('qa.me.sprinting')
    p.keyboard.press('r')
    p.wait_for_function('qa.me.sprinting&&qa.me.longAmmo.reloading')
    if delay==0:
        p.wait_for_timeout(170)
    if delay==160:
        # Keep the first knife state and delay all later messages equally.
        # This lets residual travel arrive while the menu holds focus.
        p.evaluate("""()=>{
          qa.extraDelay=data=>{
            if(qa.knifeSeen)return 160;
            const s=JSON.parse(data);
            if(s.type==='state'&&s.players.some(x=>x.id===qa.me.id&&x.activeSlot===35))qa.knifeSeen=true;
            return 0;
          };
        }""")
    p.keyboard.press('k')
    p.wait_for_timeout(85)
    p.keyboard.up('d')
    p.keyboard.up('Shift')
    p.wait_for_function('qa.me.activeSlot===35',polling=4)
    p.evaluate('begin()')
    bounds=toggle.bounding_box()
    p.mouse.click(bounds['x']+.7*bounds['width'],bounds['y']+.6*bounds['height'])
    p.wait_for_function('sample.events.length')
    p.wait_for_function('qa.me.activeSlot===35&&!qa.me.sprinting')
    p.wait_for_timeout(500)
    data=p.evaluate('finish()')
    assert data['events'][0][-2:]==[True,True],data
    opened=p.locator('#loadout-options').is_visible()
    name=f'{team}-{delay}.png'
    panel=p.locator('#loadout')
    panel.screenshot(path=str(out/name),animations='disabled')
    if not opened:
        toggle.click()
    p.locator('#loadout-options [data-slot="18"]').click()
    p.wait_for_function('qa.me.activeSlot===18&&qa.me.weaponReady')
    assert p.evaluate('qa.me.longAmmo.loaded===9&&!qa.me.longAmmo.reloading')
    p.locator('#arena-view').focus()
    p.keyboard.press('Space')
    p.wait_for_function('qa.me.longAmmo.loaded===8&&qa.me.weaponReady')
    data.update(team=team,delay=delay,open=opened,picture=name,sha256=digest(out/name),
                loaded=p.evaluate('qa.me.longAmmo.loaded'),lag=min(p.evaluate('qa.lag')),peak=max(p.evaluate('qa.lag')))
    print(team,delay,opened,data['events'],flush=True)
    return data


def run(game,out,receipt,reference):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment,local_game,hashes
    from shoulder_room import WATCH as LAG
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    rows=[]
    errors=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome') as browser:
            for delay in (0,160):
                tabs=setup(browser,f'http://127.0.0.1:{server.port}',errors)
                for page in tabs:
                    page.evaluate(LAG,delay)
                    page.evaluate(WATCH)
                join(tabs,'casual','TW-'+token_hex(4).upper())
                for page in tabs:
                    page.wait_for_function('qa.me&&qa.peer')
                    assert page.evaluate('qa.revision')==receipt['worlds']['depot']
                for page in tabs:
                    team=page.evaluate('qa.me.team')
                    rows.append(exercise(page,team,delay,out,reference))
                for page in tabs:
                    page.close()
                assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],world=receipt['worlds']['depot'],
                        chrome=browser.version,reference=reference,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    report=run(args.game.resolve(),args.out.resolve(),json.loads(args.receipt.read_bytes()),args.reference)
    save(args.out/'summary.json',report)
