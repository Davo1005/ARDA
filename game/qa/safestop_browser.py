"""Reproduce late control delivery on two verified local game clients."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from frontline_load_check import local_build, register
from playwright.sync_api import sync_playwright
from roundtrip_series import join

# Hold messages in order at exactly one end of the browser. The other player
# always reads the normal server feed. Keep identities and session data out of reports.
DRIVER = """() => {
    const a=window.audit={received:0, pausedIn:false, pausedOut:false, sent:[], delay:0};
    const outgoing=[], incoming=[];
    window.WebSocket=class extends WebSocket {
        constructor(...args){
            super(...args);
            const deliver=data=>this.dispatchEvent(new MessageEvent('message',{data}));
            a.resumeIn=()=>{
                a.pausedIn=false;
                const count=incoming.length;
                for(const data of incoming.splice(0))deliver(data);
                return count;
            };
            a.resumeOut=()=>{
                a.pausedOut=false;
                const count=outgoing.length;
                for(const data of outgoing.splice(0))super.send(data);
                return count;
            };
            this.addEventListener('message',e=>{
                const f=JSON.parse(e.data);
                if(f.type==='welcome')a.id=f.id;
                if(f.type!=='state')return;
                if(e.isTrusted && (a.pausedIn||a.delay)){
                    e.stopImmediatePropagation();
                    if(a.pausedIn)incoming.push(e.data);
                    else setTimeout(()=>deliver(e.data),a.delay);
                    return;
                }
                a.state=f;
                a.me=f.players.find(p=>p.id===a.id);
                a.other=f.players.find(p=>p.id!==a.id);
                a.received++;
            });
        }
        send(data){
            const c=JSON.parse(data);
            a.sent.push(c.type);
            if(a.pausedOut)outgoing.push(data);
            else super.send(data);
        }
    };
}"""


def observe(peer):
    return peer.evaluate("""()=>{
        const {sprinting,crouching,grounded,pulseSequence,activeSlot,x,z}=audit.other;
        return {sprinting,crouching,grounded,pulseSequence,activeSlot,x,z};
    }""")


def exercise(browser, url, directory, mode):
    errors, tabs, checks = [], [], {}
    directory.mkdir(parents=True, exist_ok=True)
    for name in ['Copper','Willow']:
        p = browser.new_page(viewport={'width':1280,'height':800})
        p.set_default_timeout(8000)
        p.add_init_script('('+DRIVER+')()')
        p.on('pageerror', lambda e:errors.append(str(e)))
        register(p, url)
        p.goto(url+'/?world=depot', wait_until='domcontentloaded')
        if p.locator('#arda-intro-skip').is_visible():
            p.locator('#arda-intro-skip').click()
        p.locator('#player-name').fill(name)
        tabs.append(p)
    join(tabs, 'casual', 'SWITCH-TEST')
    peer, actor = tabs
    actor.bring_to_front()
    if actor.locator('#resume').is_visible():
        actor.locator('#resume').click()
    actor.locator('#arena-view').focus()
    keys = actor.keyboard

    def photo(label):
        data = actor.screenshot(path=directory/(label+'.jpg'), quality=85)
        checks.setdefault('photos',{})[label] = sha256(data).hexdigest()

    def wait(test):
        peer.wait_for_function('()=>audit.other && '+test, polling=16)

    wait('audit.other.longAmmo?.loaded===12')
    actor.wait_for_timeout(250)
    start = observe(peer)
    keys.down('Shift')
    keys.down('w')
    wait('audit.other.sprinting')
    actor.wait_for_timeout(1050)
    moving = observe(peer)
    assert moving['sprinting'] and (start['x'], start['z']) != (moving['x'], moving['z'])
    checks['heldInputs'] = actor.evaluate("audit.sent.filter(s=>s==='input').length")
    actor.evaluate('audit.pausedOut=true')
    keys.up('w')
    keys.up('Shift')
    keys.press('j')
    keys.press('Space')
    actor.wait_for_timeout(1190)
    checks['waitingOut'] = observe(peer)
    photo('late')
    checks['queuedCommands'] = actor.evaluate('audit.resumeOut()')
    actor.wait_for_timeout(145)
    checks['afterFlush'] = observe(peer)
    print('Outbound',mode,checks['waitingOut'],checks['afterFlush'],flush=True)
    actor.wait_for_timeout(860)
    wait('audit.other.grounded && !audit.other.sprinting && audit.other.weaponReady')
    base = observe(peer)['pulseSequence']
    keys.down('Shift')
    keys.down('a')
    keys.down('Space')
    wait('audit.other.sprinting && audit.other.pulseSequence>='+str(base+2))
    actor.evaluate('audit.pausedIn=true')
    actor.wait_for_timeout(1130)
    checks['waitingIn'] = observe(peer)
    checks['hint'] = actor.locator('#control-hint').inner_text()
    photo('pause')
    checks['queuedStates'] = actor.evaluate('audit.resumeIn()')
    actor.wait_for_timeout(760)
    checks['recovered'] = observe(peer)
    photo('return')
    for key in ('Space','a','Shift'):
        keys.up(key)
    print('Inbound',mode,checks['waitingIn'],checks['recovered'],flush=True)
    wait('!audit.other.sprinting && audit.other.weaponReady')
    keys.press('r')
    wait('audit.other.longAmmo?.reloading')
    wait('audit.other.longAmmo?.loaded===12')
    actor.evaluate('audit.delay=100')
    actor.wait_for_timeout(200)
    keys.down('c')
    keys.down('Space')
    wait('audit.other.crouching')
    actor.wait_for_timeout(1270)
    checks['delayed'] = observe(peer)
    keys.up('Space')
    keys.up('c')
    wait('!audit.other.crouching')
    actor.wait_for_timeout(520)
    checks['released'] = observe(peer)
    actor.wait_for_timeout(520)
    end = observe(peer)
    assert end['pulseSequence']==checks['released']['pulseSequence']
    assert not end['sprinting'] and not end['crouching']
    assert checks['delayed']['crouching']
    assert checks['delayed']['pulseSequence'] >= checks['recovered']['pulseSequence']+2
    assert checks['queuedStates']>=10 and checks['queuedCommands']>=3
    checks['received'] = actor.evaluate('audit.received')
    checks['errors'] = errors
    assert not errors, errors
    for p in tabs:
        p.close()
    return checks


def verify(data, improved):
    assert data['waitingOut']['sprinting']!=improved
    assert data['waitingIn']['sprinting']!=improved
    assert data['afterFlush']['grounded']==improved
    assert data['afterFlush']['pulseSequence']==(0 if improved else 1)
    repeats = data['recovered']['pulseSequence']-data['waitingIn']['pulseSequence']
    if improved:
        assert repeats==0 and not data['recovered']['sprinting']
        assert data['heldInputs']>=5 and 'delayed' in data['hint']
    else:
        assert repeats>0 and data['recovered']['sprinting']


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('mode',choices=('before','after'))
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    out = args.output/args.mode
    with local_build(args.package) as url, sync_playwright() as pw, pw.chromium.launch(
            channel='chrome', args=['--mute-audio']) as browser:
        data = exercise(browser, url, out, args.mode)
        data['browser'] = browser.version
    data['assembly'] = sha256((args.package/'PrismYard.Server.dll').read_bytes()).hexdigest()
    data['client'] = sha256((args.package/'wwwroot/client.js').read_bytes()).hexdigest()
    (out/'record.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
    verify(data, args.mode=='after')
    print('Verified two peers, each gap, held controls and 100 ms delay.')
