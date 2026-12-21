"""Play decisive Ranked 5v5 series using isolated Chrome profiles on a private local package."""
from argparse import ArgumentParser
from contextlib import contextmanager
from pathlib import Path
import os
import tempfile

from frontline_load_check import local_build,register
from playwright.sync_api import sync_playwright
from roundtrip_series import TAP,READ,center,digest,focus,save
from roundtrip_ranked_result import STATE

SCRATCH=Path('.local-check/continuity-final/ranked').resolve()
TEAMS=('cyan','amber')
# Consecutive matches on the same roster, including a match won on a drawn last round.
MATCHES={'split':('cyan','amber','cyan'),'margin':('amber',None,None),'sweep':('amber','amber')}


@contextmanager
def private_build(package,folder):
    # local_build isolates economy and social data. Also isolate ranked and moderation
    # paths even when an operator's environment already defines them.
    folder.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as directory:
        old=tempfile.tempdir
        saved={key:os.environ.get(key) for key in ('Ranked__StorePath','Moderation__StorePath')}
        try:
            tempfile.tempdir=directory
            os.environ.update(Ranked__StorePath=str(Path(directory)/'ranked.sqlite3'),
                              Moderation__StorePath=str(Path(directory)/'moderation.sqlite3'))
            with local_build(package) as url:
                yield url
        finally:
            tempfile.tempdir=old
            for key,value in saved.items():
                if value is None:
                    os.environ.pop(key,None)
                else:
                    os.environ[key]=value


def roster(browser,url,errors,prepare=register):
    from roundtrip_series import setup
    tabs=setup(browser,url,errors,prepare=prepare)
    for index,p in enumerate(tabs):
        p.locator('#room-code').fill('DEMO-RANK')
        if not index:
            p.locator('#panorama-mode-menu summary').click()
            p.locator('[name="gameMode"][value="ranked"]').check()
        p.locator('#join').click()
        p.wait_for_function("audit.state?.roomConfig.mode==='ranked'")
    for i in range(2,10):
        p=browser.new_page()
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.add_init_script('('+TAP+')()')
        prepare(p,url)
        p.evaluate("""async i=>{
            const {ensurePlayerProfile}=await import('./player-profile.js');
            await ensurePlayerProfile();
            window.seat=new WebSocket('ws://'+location.host+'/ws/DEMO-RANK?name=Reserve'+i+
                '&world=depot&gameMode=ranked&size=5&modelId=fitter&accessMode=open');
        }""",i)
        p.wait_for_function("audit.state?.roomConfig.mode==='ranked'",timeout=7000)
        tabs.append(p)
    return tabs


def score(tabs,winner):
    shooter=tabs[TEAMS.index(winner)]
    target=tabs[1-TEAMS.index(winner)]
    center(shooter)
    for point in range(1,4):
        center(target)
        focus(shooter)
        shooter.keyboard.down('c')
        shooter.wait_for_function('audit.me.crouching')
        for _ in range(3):
            shooter.wait_for_function('audit.me.weaponReady')
            shooter.keyboard.press('Space')
            shooter.wait_for_timeout(360)
        shooter.keyboard.up('c')
        shooter.wait_for_function('n=>audit.state.scores[audit.me.team]===n',arg=point,timeout=2500)


def capture(tabs,folder,data,key,picture=False):
    seats=[p.evaluate(STATE) for p in tabs]
    views=[]
    for p in tabs[:2]:
        view=p.evaluate(READ)
        hud=view['hud']
        hud['rating']=p.locator('#ranked-match').inner_text()
        hud['geometry']=p.evaluate("""()=>{
            const box=id=>{const {left,top,right,bottom}=document.querySelector(id).getBoundingClientRect();
                return [left,top,right,bottom].map(Math.round)};
            return {card:box('#phase-card'),play:box('#restart'),arena:box('#arena-view'),
                    score:box('.scoreboard'),rating:box('#ranked-match')};
        }""")
        views.append(hud)
    data['steps'][key]=dict(seats=seats,views=views)
    if picture:
        for team,p in zip(TEAMS,tabs[:2]):
            name=f'{key}-{team}.jpg'
            path=folder/name
            p.screenshot(path=path,type='jpeg',quality=85)
            data['pictures'][name]=digest(path)
    host=seats[0]
    print(key,host['scores'],host['wins'],host['matchCompleted'],host['matchWinner'],
          views[0]['series-result'],[v['rating'] for v in views],host['passXP'],flush=True)
    save(folder/'live.json',data)


def refresh(tabs):
    # Explicitly leave before refreshing so online rating and pass reads exercise
    # persisted results separately from automatic seat recovery.
    for p in tabs[:2]:
        p.locator('#leave').click()
        p.locator('#join').wait_for(state='visible')
    for p in tabs[2:]:
        p.evaluate('seat.close(1000)')
    rows=[]
    for p in tabs:
        p.reload(wait_until='domcontentloaded')
        rows.append(p.evaluate("""async()=>{
            const [rank,pass]=await Promise.all(['/api/ranked/me','/api/pass'].map(async url=>{
                const r=await fetch(url,{cache:'no-store'});if(!r.ok)throw Error('Read failed');return r.json();
            }));
            const {before,after,outcome,delta}=rank.lastResult;
            return {before,after,outcome,delta,rating:rank.rating,xp:pass.xp};
        }"""))
    return rows


def run(package,folder):
    errors=[]
    data=dict(steps={},pictures={},server=digest(package/'PrismYard.Server.dll'),
              client=digest(package/'wwwroot/client.js'))
    with private_build(package,folder) as url,sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            tabs=roster(browser,url,errors)
            for name,rounds in MATCHES.items():
                for number,winner in enumerate(rounds,1):
                    key=name+str(number)
                    for p in tabs:
                        p.wait_for_function("n=>audit.state.phase==='playing'&&audit.state.series.round===n",arg=number)
                    tabs[0].wait_for_timeout(300)
                    capture(tabs,folder,data,key+'start')
                    if winner:
                        score(tabs,winner)
                    for p in tabs:
                        p.wait_for_function("audit.state.phase==='finished'",timeout=100000)
                    final=number==len(rounds)
                    if final:
                        for p in tabs[:2]:
                            p.wait_for_function("document.querySelector('#ranked-match').innerText.includes('→')",timeout=5000)
                    capture(tabs,folder,data,key,final or key=='split2')
                    # Use the leading player from alternate teams to continue the match.
                    tabs[number%2].locator('#restart').press('Enter')
            for p in tabs:
                p.wait_for_function("audit.state.phase==='playing'&&audit.state.series.round===1")
            tabs[0].wait_for_timeout(550)
            capture(tabs,folder,data,'replay')
            transitions=[p.evaluate("audit.edges.filter(e=>e.phase!=='waiting')") for p in tabs]
            # Compare IDs in memory and persist ordinals only.
            for field in ('id','match'):
                labels={}
                for edges in transitions:
                    for e in edges:
                        e[field]=labels.setdefault(e[field],len(labels)+1)
            data['edges']=transitions
            data['reloaded']=refresh(tabs)
            assert not errors,errors
    save(folder/'capture.json',data)
    from continuity_ranked_verify import inspect
    inspect(data)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('package',type=Path)
    parser.add_argument('--out',type=Path,default=SCRATCH/'after')
    args=parser.parse_args()
    run(args.package,args.out.resolve())
