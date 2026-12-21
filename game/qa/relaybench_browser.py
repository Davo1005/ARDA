"""Replay a paused inbound feed and a mid-reload return in a browser with 15 peers."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright, expect
from frontline_load_check import register
from roundtrip_series import focus
from safestop_browser import DRIVER
from trigger_upgrade import extract
from verify_web_package import DLL, environment, hashes, local_game


OBSERVER = """index => new Promise((resolve,reject) => {
    const address = 'ws://'+location.host+'/ws/RB-LINK?size=8&world=tokyo&gameMode=casual&name=Guest'+index;
    const peer = window.stream = new WebSocket(address);
    peer.onerror=()=>reject(new Error('Observer socket failed'));
    window.marks={count:0,last:0,good:true,held:false};
    peer.onmessage=e=>{
        const state=JSON.parse(e.data);
        if(state.type==='welcome')resolve(peer.extensions);
        if(state.type!=='state'||state.phase!=='playing')return;
        marks.count++;
        if(state.heldCount===1)marks.held=true;
        const p=state.players.find(p=>p.name==='Willow');
        if(!p)return;
        if(p.pulseSequence!==marks.last){
            marks.good=marks.good&&p.pulseSequence===marks.last+1;
            marks.last=p.pulseSequence;
        }
        marks.team=p.team;
        marks.loaded=p.longAmmo.loaded;
        marks.reserve=p.longAmmo.reserve;
        marks.players=state.activeCount;
        marks.reloading=p.longAmmo.reloading;
    };
})"""


def launch(browser,url,name,errors):
    page=browser.new_page(viewport={'width':1280,'height':800})
    page.set_default_timeout(10000)
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.add_init_script('('+DRIVER+')()')
    page.add_init_script("""(()=>{
        window.WebSocket=class extends WebSocket {
            constructor(...args){
                super(...args);
                this.addEventListener('open',()=>window.encoding=this.extensions);
            }
        }
    })()""")
    register(page,url)
    page.goto(url+'/?world=tokyo',wait_until='domcontentloaded')
    if page.locator('#arda-intro-skip').is_visible():
        page.locator('#arda-intro-skip').click()
    page.locator('#player-name').fill(name)
    page.locator('#room-code').fill('RB-LINK')
    if name=='Copper':
        page.locator('#panorama-mode-menu summary').click()
        page.locator('[name=gameMode][value=casual]').check()
        page.locator('#team-size').select_option('8')
    page.locator('#join').click()
    page.wait_for_function("audit.state?.phase==='waiting' && audit.state.roomConfig.teamSize===8")
    return page


def trial(browser,url,out,improved):
    errors=[]
    readers=[]
    # Verify all profiles first so that the room starts only when its readers are ready.
    for _ in range(14):
        page=browser.new_page()
        register(page,url)
        page.goto(url+'/health')
        readers.append(page)
    peer=launch(browser,url,'Copper',errors)
    actor=launch(browser,url,'Willow',errors)
    for i,page in enumerate(readers):
        offer=page.evaluate(OBSERVER,i)
        assert 'permessage-deflate' in offer and 'server_no_context_takeover' in offer
    for page in (peer,actor):
        page.wait_for_function("audit.state?.phase==='playing' && audit.state.activeCount===16")
        assert page.evaluate("encoding.includes('permessage-deflate') && encoding.includes('server_no_context_takeover')")
    focus(actor)
    keys=actor.keyboard
    record=dict(compressed=16,photos={})
    def take(label):
        raw=actor.screenshot(quality=86,path=out/(label+'.jpg'))
        record['photos'][label]=sha256(raw).hexdigest()

    def view():
        return peer.evaluate("""()=>{
            const p=audit.state.players.find(p=>p.name==='Willow');
            const {pulseSequence,sprinting,crouching,team}=p;
            const {loaded,reserve,reloading}=p.longAmmo;
            return {pulseSequence,sprinting,crouching,team,loaded,reserve,reloading};
        }""")

    def wait(test):
        peer.wait_for_function("()=>audit.state.players.some(p=>p.name==='Willow' && ("+test+"))",polling=16)

    wait('p.longAmmo.loaded===12')
    keys.down('Shift')
    keys.down('a')
    keys.down('Space')
    wait('p.sprinting && p.pulseSequence>=2')
    actor.evaluate('audit.pausedIn=true')
    actor.wait_for_timeout(1150)
    record['paused']=view()
    take('pause')
    record['queued']=actor.evaluate('audit.resumeIn()')
    actor.wait_for_timeout(750)
    record['resumed']=view()
    take('resumed')
    for key in ('Space','a','Shift'):
        keys.up(key)
    wait('!p.sprinting && p.weaponReady')
    assert record['queued']>=10
    assert record['paused']['sprinting']!=improved
    growth=record['resumed']['pulseSequence']-record['paused']['pulseSequence']
    assert growth==0 if improved else growth>0
    keys.press('r')
    wait('p.longAmmo.reloading')
    record['reloading']=view()
    actor.reload(wait_until='domcontentloaded')
    if actor.locator('#arda-intro-skip').is_visible():
        actor.locator('#arda-intro-skip').click()
    expect(actor.locator('#reconnect-game')).to_be_visible()
    actor.locator('#reconnect-game').click()
    actor.wait_for_function("audit.state?.phase==='playing' && audit.me && audit.state.activeCount===16")
    focus(actor)
    wait('p.weaponReady && !p.longAmmo.reloading')
    record['returned']=view()
    assert record['returned']==dict(record['reloading'],reloading=False)
    assert actor.evaluate("encoding.includes('permessage-deflate')")
    keys.press('r')
    wait('p.longAmmo.reloading')
    wait('!p.longAmmo.reloading && p.longAmmo.loaded===12')
    record['restored']=view()
    actor.wait_for_timeout(250)
    take('restored')
    values=record['restored']
    assert values['reserve']==24-values['pulseSequence']
    readings=[p.evaluate('marks') for p in readers]
    assert all(r['players']==16 and r['held'] and r['good'] and r['last']==values['pulseSequence']
               and r['team']==values['team'] and r['loaded']==12 and r['reserve']==values['reserve']
               and not r['reloading'] for r in readings)
    record.update(orderedObservers=len(readings),heldObservers=sum(r['held'] for r in readings),
                  minimumObserverStates=min(r['count'] for r in readings))
    assert not errors,errors
    return record


def run(manifest, destination, improved):
    destination.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as folder:
        work=Path(folder).resolve()
        app=work/'app'
        package,inventory=extract(manifest.resolve(),app)
        assert package['checkpoint']==('safestop' if improved else 'continuity')
        with local_game(work,app,environment(work)) as connection, sync_playwright() as pw:
            with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                record=trial(browser,'http://127.0.0.1:'+str(connection.port),destination,improved)
                record.update(browser=browser.version,assembly=inventory[DLL],archive=package['sha256'])
        assert hashes(app)==inventory
    (destination/'record.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
    print(package['checkpoint'],'paused',record['paused']['pulseSequence'],
          'resumed',record['resumed']['pulseSequence'],'return verified',flush=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('before',type=Path)
    parser.add_argument('after',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    run(args.before,args.out/'before',False)
    run(args.after,args.out/'after',True)
