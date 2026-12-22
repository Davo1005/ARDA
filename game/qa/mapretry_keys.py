"""Use trusted Enter presses to recover from two failed map loads in the same round."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from changeover_retry import DEFAULT, HELD, PROOF, SETTINGS, drop, restored, seat, stamp, wait_pair
from respite_expiry import page, join

PREVIOUS='728fa6ade1466f3ce489aefe028107776e3a9daa'
# Start with the real map from the installed game. Intercept one response at a
# time after transfer. The connected socket and the other player are independent.
FAULT="""kind=>{
  const get=window.fetch;
  window.fetch=async(...args)=>{
    const response=await get(...args);
    if(new URL(response.url).pathname!=='/api/arena')return response;
    window.fetch=get;
    const data=await response.json();
    if(!response.ok||data.mapRevision!==qa.welcome.mapRevision)throw Error('Unexpected source');
    qa.failures.push(kind);
    if(kind==='unavailable')return new Response('',{status:503});
    data.mapRevision='0'.repeat(64);
    return Response.json(data);
  };
}"""


def trial(browser,url,side,baseline,out):
    from shoulder_room import focus
    errors=[]
    room='MR-'+token_hex(4)
    tabs=[page(browser,url,alias,errors) for alias in ('Ocean','Desert')]
    join(tabs[0],room)
    tabs[0].locator('#inspect-waiting').wait_for(state='visible')
    join(tabs[1],room)
    actor,peer=tabs[side],tabs[1-side]
    wait_pair(actor,peer)
    focus(actor)
    actor.locator('#round-start').wait_for(state='hidden')
    actor.keyboard.press('Space')
    peer.wait_for_function('qa.peer.pulseSequence===1')
    actor.wait_for_function('qa.me.pulseSequence===1&&qa.me.weaponReady')
    actor.evaluate("qa.failures=[]")
    old,other=seat(actor),seat(peer)
    team=old[3]
    cues=peer.evaluate('qa.cues.length')
    drop(actor,peer)
    presses=[]
    previous=old[-1]
    for n,kind in enumerate(('revision','unavailable')):
        actor.evaluate(FAULT,kind)
        if not n or baseline:
            actor.locator('#reconnect-game').click()
        else:
            actor.keyboard.press('Enter')
        actor.wait_for_function("""n=>qa.failures.length===n&&qa.socket.readyState===3&&
            qa.read().enabled&&qa.read().joinReady&&qa.read().error==='other'""",arg=n+1)
        peer.wait_for_function(HELD)
        assert actor.evaluate('qa.welcome.returned')
        saved=actor.evaluate(PROOF)
        assert saved and saved!=previous
        previous=saved
        target=actor.evaluate("document.activeElement.id")
        assert target==('join' if baseline else 'reconnect-game'),target
        assert actor.locator('#join-error').inner_text().startswith('Could not load ')
        assert actor.locator('#match').is_hidden()
        presses.append(target)
        if not n:
            # Only the focused action, without identifiers or the rest of the form.
            actor.locator('#'+target).screenshot(path=out/(team+'.png'))
        if baseline:
            opens=actor.evaluate('qa.opens')
            actor.keyboard.press('Enter')
            actor.wait_for_function('n=>qa.opens===n+1&&qa.socket.readyState===3&&qa.read().enabled',arg=opens)
            assert actor.evaluate(PROOF)==saved and peer.evaluate(HELD)
            assert actor.evaluate("qa.clicks.at(-1)")==['join',True,0]
    if baseline:
        actor.locator('#reconnect-game').click()
    else:
        actor.keyboard.press('Enter')
    actor.wait_for_function("qa.socket.readyState===1&&qa.read().error==='clear'")
    current=restored(actor,peer,old,other)
    assert current[-1]!=previous
    assert actor.evaluate("document.activeElement.id==='arena-view'")
    assert actor.evaluate("qa.ammo(qa.me)")==peer.evaluate("qa.ammo(qa.peer)")==[11,24,1]
    assert actor.evaluate('qa.actions')==['pulse']
    assert peer.evaluate('n=>qa.cues.slice(n)',cues)==[]
    actor.keyboard.press('Space')
    peer.wait_for_function('qa.peer.pulseSequence===2')
    actor.wait_for_function('qa.me.pulseSequence===2&&qa.me.weaponReady')
    assert actor.evaluate("qa.ammo(qa.me)")==peer.evaluate("qa.ammo(qa.peer)")==[10,24,2]
    assert not errors
    row=dict(team=team,loads=actor.evaluate('qa.failures'),focus=presses,opens=actor.evaluate('qa.opens'),
             keys=actor.evaluate('qa.clicks.filter(c=>c[2]===0)'),actions=actor.evaluate('qa.actions'),
             cues=peer.evaluate('n=>qa.cues.slice(n)',cues),sameSeat=True,rotated=True,
             button=stamp(out/(team+'.png')))
    for p in tabs:
        assert p.evaluate(SETTINGS)==DEFAULT
        p.context.close()
    print(team,presses,row['opens'],row['actions'],flush=True)
    return row


def verify(data,folder):
    baseline=data['commit']==PREVIOUS
    assert data['sound']==DEFAULT and data['world']=='harbor'
    assert [r['team'] for r in data['rows']]==['cyan','amber']
    for row in data['rows']:
        target='join' if baseline else 'reconnect-game'
        assert row['loads']==['revision','unavailable']
        assert row['focus']==[target,target] and row['opens']==(6 if baseline else 4)
        assert row['keys']==[[target,True,0]]*2
        assert row['actions']==['pulse','pulse'] and row['cues']==['pulse']
        assert row['sameSeat'] and row['rotated']
        assert row['button']==stamp(folder/(row['team']+'.png'))
    return dict(faults=4,misdirected=4 if baseline else 0,shots=4,recovered=2)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment,hashes,local_game
    manifest=game/'SHA256SUMS'
    assert hashes(game)==dict({s[66:]:s[:64] for s in manifest.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    assert stamp(game/'PrismYard.Server.dll')==receipt['serverSha256']
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            rows=[trial(browser,url,side,receipt['commit']==PREVIOUS,out) for side in (0,1)]
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'],chrome=browser.version,
                        sound=DEFAULT,world='harbor',worldRevision=receipt['worlds']['harbor'],rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('game','receipt','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use an unused output directory outside the package and enable assertions.')
    data=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(data,args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
