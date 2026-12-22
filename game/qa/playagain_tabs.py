"""Resolve competing same-account returns in both admission orders on loopback."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory
from time import monotonic

# Log only whether a return protocol was requested and the normalized result.
# Never save the protocol itself, account details, socket URL or room code.
EVENTS="""()=>{
  qa.admission=[];
  window.WebSocket=class extends WebSocket{
    constructor(url,protocol){
      super(...arguments);
      const row=[!!protocol,'pending'];
      qa.admission.push(row);
      this.addEventListener('message',e=>{
        const m=JSON.parse(e.data);
        if(m.type==='welcome')row[1]=m.returned?'back':'new';
      });
      this.addEventListener('close',e=>{
        if(row[1]!=='pending')return;
        row[1]=e.code!==1008?'transport':
          /return is no longer available/i.test(e.reason)?'taken':
          /already has an active or reserved seat/i.test(e.reason)?'active':'other';
      });
    }
  };
}"""

TEAMS=('cyan','amber')


def trial(browser,url,side,revision,out,errors):
    from changeover_retry import (drop,wait_pair,seat,ui,PROOF,OBSERVE,restored,HELD,PAIR,
                                  DEFAULT,SETTINGS)
    from changeover_tabs import picture
    from foyer_room import WATCH,skip,focus
    from runningfire_pace import PHOTO
    from switchyard_pending import prepare

    class Pages:
        # Keep the opener context alive for its popup even if the opener loses.
        def new_page(self,**kwargs):
            return browser.new_context(**kwargs).new_page()

    team=TEAMS[side]
    room='PA-'+token_hex(4).upper()
    pages=[]
    images={}
    for alias in ('Cloud','Copper'):
        p=prepare(Pages(),url,alias,room,errors)
        p.set_default_timeout(9000)
        p.evaluate(EVENTS)
        p.locator('#join').click()
        if not pages:
            p.locator('#inspect-waiting').wait_for(state='visible')
        pages.append(p)
    first,peer=pages[side],pages[1-side]
    wait_pair(first,peer)
    first.locator('#round-start').wait_for(state='hidden')
    assert all(p.evaluate('qa.first.revision')==revision for p in pages)
    peer.evaluate("""()=>{
      let state=qa.state;
      qa.occupancy=[[state.activeCount,state.heldCount]];
      Object.defineProperty(qa,'state',{get:()=>state,set:s=>{
        const count=[s.activeCount,s.heldCount];
        if(String(count)!==String(qa.occupancy.at(-1)))qa.occupancy.push(count);
        state=s;
      }});
    }""")
    current,other=seat(first),seat(peer)
    assert current[3]==team and current[-1]
    drop(first,peer)
    with first.expect_popup() as opened:
        first.evaluate('()=>{window.open("about:blank","_blank")}')
    twin=opened.value
    twin.set_default_timeout(9000)
    twin.on('pageerror',lambda _:errors.append('page'))
    twin.add_init_script(f'({WATCH})(false);({OBSERVE})()')
    twin.goto(first.url,wait_until='domcontentloaded')
    skip(twin)
    twin.evaluate(EVENTS)
    twin.wait_for_function('qa.read().enabled')
    assert first.evaluate(PROOF)==twin.evaluate(PROOF)==current[-1]

    # Both real identity requests begin before either can open its socket.
    # Release the original first for cyan, the copy first for amber.
    contenders=(first,twin)
    routes={}
    def hold(index):
        def pending(route):
            routes[index]=route
        return pending
    for i,tab in enumerate(contenders):
        tab.route('**/api/identity/me',hold(i),times=1)
        tab.locator('#reconnect-game').click()
        tab.wait_for_function("qa.read().status==='pending'&&!qa.read().enabled")
        assert tab.evaluate('qa.clicks.at(-1)')==['reconnect-game',True,1]
    deadline=monotonic()+8
    while len(routes)<2 and monotonic()<deadline:
        first.wait_for_timeout(15)
    assert len(routes)==2 and peer.evaluate(HELD)
    responses=[routes[i].fetch() for i in (0,1)]
    assert all(r.status==200 and r.json()['verified'] for r in responses)
    win,lose=contenders[side],contenders[1-side]
    routes[side].fulfill(response=responses[side])
    entry=restored(win,peer,current,other)
    assert ui(lose)['status']=='pending' and lose.evaluate(PROOF)==current[-1]
    routes[1-side].fulfill(response=responses[1-side])
    lose.wait_for_function("qa.read().joinReady&&qa.admission.at(-1)?.[1]==='taken'")
    assert lose.evaluate(PROOF) is None and lose.locator('#reconnect-game').is_hidden()
    assert win.evaluate(PROOF)==entry[-1] and peer.evaluate(PAIR)
    status=lose.locator('#reconnect-status')
    button=lose.locator('#join')
    status.wait_for(state='visible')
    button.wait_for(state='visible')
    message=' '.join(status.inner_text().split())
    label=button.locator('span').first.inner_text().strip()
    assert label=='Play' and button.is_enabled() and ui(lose)['joinReady']
    assert all(v not in (message+button.inner_text()).upper() for v in (room,'COPPER','CLOUD'))
    assert re.fullmatch(r"[A-Za-z .,'\u2019-]{1,240}",message)
    for tag,locator in [('message',status),('button',button)]:
        name=f'{team}-{tag}.png'
        raw=locator.screenshot(path=out/name)
        images[name]=sha256(raw).hexdigest()
    print(team,'status and button captured',flush=True)

    # Ordinary Play cannot evict the winning connection. Leave that seat
    # explicitly later, and exercise the very same button once it is open.
    assert lose.locator('#room-code').input_value()==room
    button.click()
    lose.wait_for_function("qa.read().joinReady&&qa.admission.at(-1)?.[1]==='active'")
    assert lose.evaluate(PROOF) is None and lose.evaluate('qa.clicks.at(-1)')==['join',True,1]
    assert seat(win)==entry and seat(peer)==other and peer.evaluate(PAIR)
    assert win.evaluate('qa.actions')==lose.evaluate('qa.actions')==[]

    def fire(actor,n,tag):
        focus(actor)
        actor.wait_for_function('qa.me.weaponReady&&qa.me.activeSlot===19')
        if not tag:
            actor.keyboard.down('Shift')
            actor.keyboard.down('d')
            peer.wait_for_function('qa.peer.sprinting')
        actor.keyboard.press('Space')
        if not tag:
            actor.keyboard.up('d')
            actor.keyboard.up('Shift')
        for p,who in ((actor,'me'),(peer,'peer')):
            p.wait_for_function(f"qa.{who}.pulseSequence==={n}&&qa.{who}.weaponReady")
        local=actor.evaluate('qa.ammo(qa.me)')
        assert local==peer.evaluate('qa.ammo(qa.peer)')
        if tag:
            name=f'{team}-{tag}.webp'
            images[name]=picture(out,name,actor.evaluate(PHOTO))
        return local

    firstShot=fire(win,1,None)
    drop(win,peer)
    assert win.evaluate(PROOF)==entry[-1] and lose.evaluate(PROOF) is None
    win.locator('#reconnect-game').click()
    win.wait_for_function("qa.admission.at(-1)?.[1]==='back'&&qa.socket.readyState===1")
    again=restored(win,peer,entry,other)
    assert again[-1]!=current[-1] and lose.evaluate(PROOF) is None
    carried=win.evaluate('qa.ammo(qa.me)')
    assert carried==peer.evaluate('qa.ammo(qa.peer)')
    winnerShot=fire(win,2,'winner')
    win.locator('#leave').click()
    peer.wait_for_function('qa.state.activeCount===1&&qa.state.heldCount===0')
    assert win.evaluate(PROOF) is None
    button.click()
    lose.wait_for_function("qa.admission.at(-1)?.[1]==='new'&&qa.socket.readyState===1")
    wait_pair(lose,peer)
    fresh=seat(lose)
    assert fresh[2]!=again[2] and fresh[3]==team and fresh[4]==other[2]
    assert fresh[-1] and fresh[-1] not in (current[-1],entry[-1],again[-1])
    assert lose.evaluate(PROOF)==fresh[-1] and not lose.evaluate('qa.welcome.returned')
    assert ui(lose)['status']==ui(lose)['error']=='clear'
    assert lose.evaluate('qa.first.revision')==revision
    lose.locator('#round-start').wait_for(state='hidden')
    freshShot=fire(lose,1,'fresh')
    assert all(p.evaluate(SETTINGS)==DEFAULT for p in (first,twin,peer))
    logs=[p.evaluate('()=>({admission:qa.admission,commands:qa.actions,cues:qa.cues})') for p in (win,lose,peer)]
    lose.locator('#leave').click()
    peer.wait_for_function('qa.state.activeCount===1&&qa.state.heldCount===0')
    occupancy=peer.evaluate('qa.occupancy')
    peer.locator('#leave').click()
    assert all(p.evaluate(PROOF) is None for p in (first,twin,peer))
    for p in pages:
        p.context.close()
    return dict(team=team,winner='copy' if side else 'initial',message=message,button=label,
                returnCleared=True,secondReturn=True,rotated=True,freshSeat=True,
                occupancy=occupancy,ammo=[firstShot,carried,winnerShot,freshShot],logs=logs,images=images)


def verify(data,folder):
    """Verify the UI evidence, seat admissions and both shots without a browser."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|PA-[0-9a-f]{8}',json.dumps(data),re.I)
    assert data['errors']==0 and data['world']=='harbor' and data['sound']==[65,False,False,False]
    assert type(data['reference']) is bool
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    for key in ('serverSha256','archiveSha256','inventorySha256','revision','client'):
        assert re.fullmatch('[0-9a-f]{64}',data[key])
    assert [row['team'] for row in data['rows']]==list(TEAMS)
    assert data['rows'][0]['message']==data['rows'][1]['message']
    new=[[False,'new']]
    for i,row in enumerate(data['rows']):
        assert row['winner']==('copy' if i else 'initial')
        assert row['button']=='Play' and row['returnCleared'] and row['secondReturn']
        assert row['rotated'] and row['freshSeat']
        # Check the actual instruction independent of curly apostrophes,
        # capitalization or line breaks introduced by the browser.
        text=' '.join(row['message'].lower().split())
        assert 'return is no longer available' in text and 'open seat' in text
        if data['reference']:
            assert 'use join room' in text and 'select play' not in text
        else:
            assert 'join room' not in text and 'another tab' in text
            assert 'continue there' in text and 'select play' in text
        assert row['occupancy']==[[2,0],[1,1],[2,0],[1,1],[2,0],[1,0],[2,0],[1,0]]
        assert row['ammo']==[[11,24,1],[11,24,1],[10,24,2],[11,24,1]]
        winner,loser,peer=row['logs']
        assert winner['admission']==([] if i else new)+[[True,'back'],[True,'back']]
        assert loser['admission']==(new if i else [])+[[True,'taken'],[False,'active']]+new
        assert peer['admission']==new and not peer['commands']
        assert winner['commands']==winner['cues']==['pulse']*2
        assert loser['commands']==loser['cues']==['pulse'] and peer['cues']==['pulse']*3
        names=('message.png','button.png','winner.webp','fresh.webp')
        assert set(row['images'])=={row['team']+'-'+tag for tag in names}
        for name,expected in row['images'].items():
            raw=(Path(folder)/name).read_bytes()
            assert sha256(raw).hexdigest()==expected
            if name.endswith('.png'):
                assert raw[:8]==b'\x89PNG\r\n\x1a\n' and all(int.from_bytes(raw[j:j+4],'big')>0 for j in (16,20))
            else:
                assert raw[:4]==b'RIFF' and raw[8:12]==b'WEBP'
    return dict(teams=2,returns=4,duplicateReturnsDenied=2,occupiedAttemptsDenied=2,
                freshSeats=2,shots=6,images=8)


def run(game,receipt,out,reference):
    from playwright.sync_api import sync_playwright,expect
    from verify_web_package import local_game,environment,hashes
    from lastseat_browser import DEFAULT
    inventory=game/'SHA256SUMS'
    stamp=sha256(inventory.read_bytes()).hexdigest()
    expected={s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    assert stamp==receipt['inventorySha256'] and expected['PrismYard.Server.dll']==receipt['serverSha256']
    assert hashes(game)==dict(expected,SHA256SUMS=stamp)
    out.mkdir(parents=True)
    revision=receipt['worlds']['harbor']
    errors=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw,pw.chromium.launch(
            channel='chrome',args=['--mute-audio','--disable-background-networking',
            '--disable-background-timer-throttling','--disable-renderer-backgrounding',
            '--disable-backgrounding-occluded-windows']) as browser:
        expect.set_options(timeout=9000)
        work=Path(tmp)
        with local_game(work,game.resolve(),environment(work)) as host:
            url=f'http://127.0.0.1:{host.port}'
            rows=[trial(browser,url,i,revision,out,errors) for i in range(2)]
            return dict(chrome=browser.version,inventorySha256=stamp,serverSha256=receipt['serverSha256'],
                        commit=receipt['commit'],archiveSha256=receipt['sha256'],world='harbor',
                        revision=revision,client=expected['wwwroot/game-reconnect.js'],reference=reference,
                        errors=len(errors),sound=DEFAULT,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('receipt',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory outside the game.')
    data=run(args.game,json.loads(args.receipt.read_bytes()),args.out,args.reference)
    (args.out/'summary.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    print(verify(data,args.out))
