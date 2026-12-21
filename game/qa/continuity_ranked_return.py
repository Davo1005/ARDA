"""A 5v5 leader returns between two wins. Preserve the ranked roster and result."""
from argparse import ArgumentParser
from pathlib import Path

from continuity_ranked import private_build,roster,score,SCRATCH
from playwright.sync_api import sync_playwright
from roundtrip_series import save,digest
from roundtrip_ranked_result import STATE


def run(package,folder):
    errors=[]
    data=dict(server=digest(package/'PrismYard.Server.dll'),client=digest(package/'wwwroot/client.js'),steps={})
    with private_build(package,folder) as origin,sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            tabs=roster(browser,origin,errors)
            host,guest,witness=tabs[:3]
            host.wait_for_function("audit.state.phase==='playing'")
            original=guest.evaluate('[audit.state.matchId,audit.state.roundId,audit.me.id]')

            def capture(name):
                # Identity comparison is local. No account, match, player or room token is saved.
                views=[p.evaluate("""([match,round,leader])=>{
                    const s=audit.state;
                    return {sameMatch:s.matchId===match,sameRound:s.roundId===round,phase:s.phase,
                            leader:s.players.some(p=>p.team==='amber'&&p.id===leader),
                            active:s.activeCount,held:s.heldCount,number:s.series.round,
                            wins:s.series.wins,history:s.series.history.length,score:s.scores,
                            completed:s.matchCompleted,restarts:audit.sent.filter(x=>x[1]==='restart').length};
                }""",original) for p in (host,witness)]
                hud=host.evaluate("""()=>{
                    const button=document.querySelector('#restart');
                    return {blocked:button.getAttribute('aria-disabled')==='true',
                            action:button.hidden?null:document.querySelector('#restart-label').textContent,
                            hint:document.querySelector('#control-hint').textContent};
                }""")
                data['steps'][name]=dict(host=views[0],witness=views[1],hud=hud)
                print(name,views[0]['number'],views[0]['active'],views[0]['held'],views[1]['restarts'],hud['action'],flush=True)
                save(folder/'return-live.json',data)

            score(tabs,'amber')
            host.wait_for_function("audit.state.phase==='finished'")
            capture('point')
            guest.reload(wait_until='domcontentloaded')
            if guest.locator('#arda-intro-skip').is_visible():
                guest.locator('#arda-intro-skip').click()
            for p in (host,witness):
                p.wait_for_function('audit.state.heldCount===1')
            capture('held')
            host.bring_to_front()
            host.locator('#restart').focus()
            host.keyboard.press('Enter')
            host.wait_for_timeout(220)
            capture('keyboard')
            # Valid restart from a different, still-active seat, with the first
            # command sequence on that connection. Reuse that connection after return.
            witness.evaluate("seat.send(JSON.stringify({type:'restart',sequence:1}))")
            host.wait_for_timeout(650)
            capture('early')
            guest.locator('#reconnect-game').click()
            for p in tabs:
                p.wait_for_function("audit.state?.activeCount===10 && audit.state.heldCount===0")
            capture('returned')
            data['leaderRestored']=guest.evaluate('id=>id===audit.me.id',original[2])
            witness.evaluate("seat.send(JSON.stringify({type:'restart',sequence:2}))")
            for p in tabs:
                p.wait_for_function("audit.state.phase==='playing'&&audit.state.series.round===2",timeout=4500)
            capture('continued')
            score(tabs,'amber')
            for p in tabs:
                p.wait_for_function("audit.state.phase==='finished'&&audit.state.matchCompleted",timeout=4000)
            capture('won')
            data['seats']=[p.evaluate(STATE) for p in tabs]
            data['rating']=guest.locator('#ranked-match').inner_text()
            data['result']=guest.locator('#series-result').inner_text()
            assert not errors,errors
    save(folder/'return.json',data)
    from continuity_ranked_verify import check_return
    check_return(data)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('package',type=Path)
    parser.add_argument('--out',type=Path,default=SCRATCH)
    args=parser.parse_args()
    run(args.package,args.out.resolve())
