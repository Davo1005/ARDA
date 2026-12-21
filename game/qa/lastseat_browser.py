"""Check both real clients through a dropped connection and a paired page reload."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

QA = Path(__file__).resolve().parent
sys.path.insert(0, str(QA))
ROOT = QA.parent/'verification/arda-worlds'
OUT = ROOT/'lastseat/browser'
REFERENCE = ROOT/'dispatchcheck/package/verification.json'
DEFAULT = [65, False, False, False]
CUSTOM = [40, False, True, True]

# Receive state events without changing delivery. No player or room IDs are saved.
WATCH = """() => {
    window.cues=[];
    addEventListener('prism:audio-cue',({detail:d})=>cues.push([d.cue,d.actorId===d.listenerId,d.volume]));
    window.WebSocket=class extends WebSocket {
        constructor(...args) {
            super(...args);
            this.addEventListener('message',e=>{
                const f=JSON.parse(e.data);
                if(f.type==='welcome'){window.ws=this;window.seat=f.id}
                if(this!==window.ws||f.type!=='state')return;
                window.state=f;
                window.mine=f.players.find(a=>a.id===seat);
                window.rival=f.players.find(a=>a.id!==seat);
                if(window.coast && f.activeCount===2 && rival)
                    coast.push([f.inputTimeMs,rival.x,rival.z,rival.sprinting,rival.crouching,
                        rival.pulseSequence,rival.grounded]);
            });
        }
    };
}"""

# Capture the receiver on the first normal activation, then restore the method.
# The game creates its own context, applies its own settings and plays the cues.
ACTIVATION = """async () => {
    const {GameAudio}=await import('/game-audio.js');
    const activate=GameAudio.prototype.activate;
    GameAudio.prototype.activate=function(...args){
        GameAudio.prototype.activate=activate;
        window.qaAudio=this;
        return activate.apply(this,args);
    };
}"""

IDENTITY = """[state.matchId,state.roundId,mine.id,mine.team,rival.id,rival.team]"""
SETTINGS = """() => {
    const get=id=>document.getElementById(id);
    return [+get('lobby-volume').value,get('lobby-mute').checked,
            get('sector-bed').checked,get('sector-steps').checked];
}"""


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def exercise(browser, url, sink, output):
    import safestop_audio as sound
    from dispatch_mail import register
    from roundtrip_series import focus

    errors=[]
    def page(name, mode):
        p=browser.new_page(viewport=dict(width=1280,height=800))
        p.set_default_timeout(9000)
        p.on('pageerror',lambda _:errors.append('page error'))
        p.on('response',lambda r:errors.append('server error') if r.status>=500 else None)
        p.on('request',lambda r:errors.append('opening') if 'trailer' in r.url.lower() else None)
        p.add_init_script('('+WATCH+')()')
        register(p,url,sink,name,mode)
        assert p.evaluate(SETTINGS)==DEFAULT
        p.evaluate(ACTIVATION)
        return p

    host=page('Copper','link')
    guest=page('Willow','code')
    tabs=[host,guest]
    sound.settings(guest,True,True)
    for p,name in zip(tabs,['Copper','Willow']):
        sound.enter(p,'LASTSEAT',name)
        if p==host:
            p.locator('#inspect-waiting').wait_for(state='visible')
    checked={}
    presence=[]
    mixes={}
    pictures={}
    identities=[]

    def seats(step):
        for i,p in enumerate(tabs):
            p.wait_for_function("""window.state?.phase==='playing' && state.activeCount===2 &&
                state.heldCount===0 && mine && rival && mine.team!==rival.team &&
                !mine.isBot && !rival.isBot && state.roomConfig.world==='yerevan'""")
            sound.ready(p)
            p.wait_for_function('window.qaAudio?.context?.state==="running" && qaAudio.longEmitterCues')
            identity=p.evaluate(IDENTITY)
            if step=='start':
                identities.append(identity)
            else:
                assert identity==identities[i],step
        assert identities[0][:2]==identities[1][:2] and identities[0][2:4]==identities[1][4:]
        guest.wait_for_function('qaAudio.environment.sources.length===3')
        mixes[step]=[]
        for p,expected,count in zip(tabs,[DEFAULT,CUSTOM],[0,3]):
            r=p.evaluate(sound.READ)
            assert r['actual']==r['ui']==expected and r['manual']==expected[:2]
            assert r['gain']==expected[0] and r['bedSources']==count
            mixes[step].append([r['gain'],r['bedSources'],r['nodes']>0])
            if not count:
                assert r['nodes']==r['steps']==0
        presence.append(host.evaluate('[state.activeCount,state.heldCount]'))
        checked[step]=[p.evaluate(SETTINGS) for p in tabs]
        print(step,'two profiles checked',flush=True)

    def photo(key):
        guest.mouse.move(1,1)
        file=output/(key+'.jpg')
        guest.screenshot(path=file,type='jpeg',quality=90)
        pictures[key]=digest(file)

    def disconnect(p):
        p.evaluate('window.state=null;window.mine=null;window.rival=null;ws.close()')
        p.locator('#reconnect-game').wait_for(state='visible')
        p.wait_for_function('qaAudio.environment.nodes.length===0 && qaAudio.voices.size===0')

    def held(peer):
        peer.wait_for_function('state.activeCount===1 && state.heldCount===1')
        presence.append(peer.evaluate('[state.activeCount,state.heldCount]'))

    def reconnect(p):
        p.locator('#reconnect-game').click()
        sound.ready(p)

    def observe_shot(listener,shooter,volume):
        r=sound.shot(listener,shooter)
        pulses=[v for cue,self,v in r['cues'] if cue=='pulse' and not self]
        assert pulses==[volume/100],pulses
        return round(100*pulses[0])

    seats('start')
    focus(host)
    sound.walk(host,False)
    focus(guest)
    sound.walk(guest,True)
    assert sound.meter(guest)
    guest.keyboard.down('Shift')
    guest.keyboard.down('w')
    host.wait_for_function('rival.sprinting')
    photo('before')
    disconnect(guest)
    held(host)
    host.evaluate('window.coast=[]')
    reconnect(guest)
    seats('sameTab')
    host.wait_for_function('!rival.sprinting && !rival.crouching')
    assert sound.meter(guest)
    # Keep Shift + W physically down through the first full second after reconnect.
    # Ground braking from 8.4 at 60 units/s² allows 140 ms and 0.588 m before scaling.
    host.wait_for_function('coast.length>5 && coast.at(-1)[0]-coast[0][0]>=1000')
    samples=host.evaluate("""()=>{
        const rows=window.coast;
        delete window.coast;
        const [t0,x0,z0]=rows[0];
        return rows.map(([t,x,z,s,c,n,g])=>[t-t0,Math.round(1e6*Math.hypot(x-x0,z-z0)),s,c,n,g]);
    }""")
    assert all(row[2:]==[False,False,0,True] for row in samples)
    coast=[[t,d] for t,d,*_ in samples]
    check_braking(coast)
    print('Braking in micrometres over server ms',coast,flush=True)
    guest.keyboard.up('w')
    guest.keyboard.up('Shift')
    focus(guest)
    guest.keyboard.down('c')
    host.wait_for_function('rival.crouching')
    first=observe_shot(host,guest,65)
    guest.keyboard.up('c')
    guest.keyboard.press('r')
    host.wait_for_function('rival.longAmmo.reloading')
    guest.reload(wait_until='domcontentloaded')
    held(host)
    host.reload(wait_until='domcontentloaded')
    for p,expected in zip(tabs,[DEFAULT,CUSTOM]):
        p.locator('#reconnect-game').wait_for(state='visible')
        assert p.evaluate(SETTINGS)==expected
        p.evaluate(ACTIVATION)
    # Reclaim seats in reverse order after both contexts have left the match.
    guest.locator('#reconnect-game').press('Enter')
    guest.wait_for_function('window.state')
    held(guest)
    reconnect(host)
    seats('bothReloaded')
    assert sound.meter(guest)
    second=observe_shot(guest,host,40)
    focus(guest)
    guest.wait_for_timeout(1250)
    interrupted=guest.evaluate('[mine.longAmmo.loaded,mine.longAmmo.reserve]')
    assert interrupted==[11,24]
    assert guest.evaluate('mine.pulseSequence===1 && !mine.longAmmo.reloading && !mine.crouching && !mine.sprinting')
    guest.keyboard.press('r')
    host.wait_for_function('rival.longAmmo.reloading')
    host.wait_for_function('!rival.longAmmo.reloading && rival.longAmmo.loaded===12 && rival.longAmmo.reserve===23')
    guest.wait_for_function('mine.longAmmo.reserve===23')
    completed=guest.evaluate('[mine.longAmmo.loaded,mine.longAmmo.reserve]')
    guest.keyboard.press('k')
    guest.keyboard.down('Shift')
    guest.keyboard.down('w')
    host.wait_for_function('rival.sprinting && rival.activeSlot===35')
    guest.wait_for_function('qaAudio.environment.stride>0')
    stride=guest.evaluate('qaAudio.environment.stride')
    photo('after')
    guest.keyboard.up('w')
    guest.keyboard.up('Shift')
    host.wait_for_function('!rival.sprinting')
    assert host.evaluate('qaAudio.environment.nodes.length===0')
    assert sink.messages.empty() and not errors,errors
    return dict(chrome=browser.version,world='yerevan',sameSeats=True,sameRound=True,
                checks=checked,remoteShotsAtPercent=[first,second],signalAfterReturn=True,
                defaultWalkSilent=True,stepsAfterReturn=stride,braking=coast,
                activeAndHeld=presence,mixes=mixes,
                interruptedReload=interrupted,completedReload=completed,pictures=pictures)

def run(server, output):
    from dispatch_stage import reopen
    from dispatch_mail import mailbox
    from verify_web_package import local_game, environment, hashes
    from playwright.sync_api import sync_playwright

    reference=read(REFERENCE)
    assert read(server/'verification.json')['sha256']==reference['sha256']
    output.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as folder:
        root=Path(folder)
        record,_=reopen(server,root)
        game=root/'extracted'
        original=hashes(game)
        with mailbox() as sink, local_game(root,game,environment(root),
                local_smtp_port=sink.server_address[1]) as conn, sync_playwright() as pw:
            with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                result=exercise(browser,'http://127.0.0.1:'+str(conn.port),sink,output)
        assert hashes(game)==original
    result['archive']=record['sha256']
    (output/'result.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())


def check_braking(rows):
    assert rows[0]==[0,0] and rows[-1][0]>=1000
    assert all(b[0]>=a[0] for a,b in zip(rows,rows[1:]))
    assert all(0<=d<=588001 for t,d in rows)
    settled=[d for t,d in rows if t>=141]
    assert len(settled)>=5 and max(settled)-min(settled)<=1


def verify(folder):
    report=read(folder/'result.json')
    assert report['archive']==read(REFERENCE)['sha256'] and report['world']=='yerevan'
    assert report['checks']=={k:[DEFAULT,CUSTOM] for k in ('start','sameTab','bothReloaded')}
    assert report['remoteShotsAtPercent']==[65,40]
    assert report['interruptedReload']==[11,24] and report['completedReload']==[12,23]
    assert all(report[k] for k in ('sameSeats','sameRound','signalAfterReturn','defaultWalkSilent'))
    assert report['stepsAfterReturn']>0
    check_braking(report['braking'])
    assert report['activeAndHeld']==[[2,0],[1,1],[2,0],[1,1],[1,1],[2,0]]
    assert report['mixes']=={k:[[65,0,False],[40,3,True]] for k in report['checks']}
    assert report['pictures']=={k:digest(folder/(k+'.jpg')) for k in ('before','after')}
    print('Verified both Chrome seats, interrupted reload, fresh controls and audio choices.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--server',type=Path,help='Internal ZIP and its verification.json directory')
    parser.add_argument('--out',type=Path,help='New result directory for a live run')
    args=parser.parse_args()
    if not __debug__ or bool(args.server)!=bool(args.out):
        parser.error('Enable assertions and supply both --server and --out for a live run')
    if args.server:
        run(args.server.resolve(),args.out)
    verify(args.out or OUT)
