"""Validate a timed round break, reservation and the following start in both clients."""
from hashlib import sha256


def finish(tabs, folder, trial):
    host, guest = tabs
    for t in tabs:
        t.wait_for_function('audit.state?.phase==="finished"')
    original = host.evaluate('[audit.state.matchId,audit.state.roundId]')
    checks = {}

    def capture(name):
        row = host.evaluate("""([match, round])=>{
            const s=audit.state, button=document.querySelector('#restart');
            const text=id=>document.getElementById(id).textContent;
            return {phase:s.phase,round:s.series.round,history:s.series.history.length,
                held:s.heldCount,active:s.activeCount,sameMatch:s.matchId===match,
                sameRound:s.roundId===round,button:button.hidden?null:text('restart-label'),
                disabled:button.getAttribute('aria-disabled')==='true',hint:text('control-hint'),
                sent:audit.sent.filter(item=>item[1]==='restart').length};
        }""", original)
        path = folder/(name+'.jpg')
        host.screenshot(path=path, quality=86)
        row['photo'] = sha256(path.read_bytes()).hexdigest()
        checks[name] = row
        print(name, row['phase'], row['round'], row['history'], row['button'], row['sent'], flush=True)
        return row

    host.bring_to_front()
    guest.reload(wait_until='domcontentloaded')
    if guest.locator('#arda-intro-skip').is_visible():
        guest.locator('#arda-intro-skip').click()
    host.wait_for_function('audit.state.heldCount===1')
    held = capture('reserved')
    host.locator('#restart').focus()
    host.keyboard.press('Enter')
    host.wait_for_timeout(450)
    attempted = capture('attempt')
    if trial == 'timeout':
        host.wait_for_function('audit.state.heldCount===0', timeout=36000)
        expired = capture('expired')
        assert not expired['disabled'] and expired['phase']=='finished'
        host.locator('#restart').click()
        host.wait_for_function('audit.state.phase==="waiting"')
        capture('waiting')
    else:
        guest.locator('#reconnect-game').click()
        for p in tabs:
            p.wait_for_function('audit.state?.activeCount===2 && audit.state.heldCount===0')
        if trial == 'after':
            ready = capture('restored')
            assert ready['button']=='Next round' and not ready['disabled']
            host.locator('#restart').click()
        for p in tabs:
            p.wait_for_function('audit.state?.phase==="playing"')
        last = capture('continued')
        assert host.evaluate('audit.state.roundId') == guest.evaluate('audit.state.roundId')
        assert host.evaluate('audit.state.matchId') == guest.evaluate('audit.state.matchId')
        assert last['sameMatch'] == (trial=='after')
        assert last['round'] == (2 if trial=='after' else 1)
        assert last['history'] == (1 if trial=='after' else 0)
    assert held['held']==1 and held['history']==1 and held['phase']=='finished'
    if trial=='before':
        assert attempted['phase']=='waiting' and attempted['sent']==1
    else:
        assert held['disabled'] and attempted['sent']==0 and attempted['sameRound']
    return dict(trial=trial, checks=checks)
