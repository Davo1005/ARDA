"""Replay a quick swap during a delayed opening shot, then reload across cooldown."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

# Run after the socket delivery recorder. Only inspect ordinary client traffic.
WATCH = """() => {
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw) {
    const m=JSON.parse(raw);
    if(audit.log && ['pulse','equip','reload'].includes(m.type))
      audit.log.commands.push([m.type,m.slot??m.seenSlot,m.seenEquip??null,audit.me.weaponReady]);
    return send.call(this,raw);
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(audit.log && ['pulse','long-reload-complete','long-empty'].includes(d.cue))
      audit.log.cues.push([d.cue,d.slot,d.pulseSequence,d.actorId===audit.me.id]);
  });
  document.getElementById('arena-view').addEventListener('keydown',e=>{
    if(audit.log && e.isTrusted && !e.repeat && e.code==='KeyR')
      audit.log.requests.push([audit.me.activeSlot,audit.me.weaponReady,audit.me.longAmmo.reloading]);
  },true);
}"""
RECEIPT = """role=>{
  const p=audit[role],a=p.longAmmo;
  return [p.activeSlot,p.equipSequence,p.pulseSequence,a.loaded,a.reserve,
          a.reloadStartedSequence,a.reloadCompletedSequence,a.emptySequence,a.reloading,p.weaponReady];
}"""


def exercise(actor, peer, team):
    from lastseat_browser import SETTINGS
    from roundtrip_series import focus
    from volleydelay_keys import STATUS

    focus(actor)
    actor.wait_for_function("audit.me?.weaponReady && audit.me.activeSlot===19")
    assert actor.evaluate('audit.me.team') == peer.evaluate('audit.other.team') == team
    pair = [(actor, 'me'), (peer, 'other')]
    row = dict(team=team, audio=actor.evaluate(SETTINGS), states={})
    for page, role in pair:
        page.evaluate('audit.log={commands:[],cues:[],requests:[]}')

    def both(stage, condition):
        for page, role in pair:
            page.wait_for_function(condition.replace('@', 'audit.'+role), polling=8)
        row['states'][stage] = [page.evaluate(RECEIPT, role) for page, role in pair]

    # Keep the real server and peer running while the shooter still sees 12/24.
    keys = actor.keyboard
    actor.evaluate('audit.pausedIn=true; audit.start=performance.now(); audit.first=audit.received')
    keys.down('Space')
    peer.wait_for_function('audit.other.pulseSequence===1 && audit.other.longAmmo.loaded===11', polling=8)
    row['offer'] = actor.evaluate(STATUS)
    keys.press('k')
    row['away'] = actor.evaluate(STATUS)
    keys.press('1')
    row['back'] = actor.evaluate(STATUS)
    keys.press('r')
    row['cancel'] = actor.evaluate(STATUS)
    row['gap'] = actor.evaluate('[Math.ceil(performance.now()-audit.start),audit.received-audit.first]')
    peer.wait_for_function('audit.other.equipSequence===2 && audit.other.activeSlot===19', polling=8)
    row['pending'] = peer.evaluate(RECEIPT, 'other')
    actor.wait_for_timeout(65)  # Allow a server tick to arrive at the held socket.
    row['queued'] = actor.evaluate('audit.resumeIn()')
    both('returned', '@.equipSequence===2 && @.weaponReady')
    actor.wait_for_timeout(300)
    keys.up('Space')
    row['restored'] = actor.evaluate(STATUS)

    # A real non-full receipt permits R even before another shot is legal.
    actor.locator('#loadout-toggle').click()
    actor.locator('#loadout-options [data-slot="27"]').click()
    both('ready', '@.activeSlot===27 && @.weaponReady')
    keys.press('Space')
    actor.wait_for_function('audit.me.pulseSequence===2 && audit.me.longAmmo.loaded===4', polling=8)
    row['ordinary'] = actor.evaluate(STATUS)
    keys.press('r')
    both('reloading', '@.longAmmo.reloading')
    keys.press('r')
    both('complete', '@.longAmmo.reloadCompletedSequence===1 && @.weaponReady')

    # Carry the same cooldown into a full weapon. A premature trigger may
    # reach the server, but cannot spend ammo or arm the opening-shot reload.
    keys.press('Space')
    actor.wait_for_function('audit.me.pulseSequence===3', polling=8)
    keys.press('2')
    both('cooldown', '@.activeSlot===18')
    keys.press('Space')
    keys.press('r')
    row['blocked'] = actor.evaluate(STATUS)
    both('recovered', '@.weaponReady')
    keys.press('Space')
    both('fresh', '@.pulseSequence===4 && @.weaponReady')
    for page, role in pair:
        row[role] = page.evaluate('audit.log')
        assert page.evaluate(SETTINGS) == row['audio']
    return row


def verify(data, folder):
    """Check the two browser streams offline. The summary contains all evidence."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert set(data) == {'chrome','world','rows','errors','inventory','client'}
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    for key in ('inventory','client'):
        assert re.fullmatch('[0-9a-f]{64}',data[key])
    assert data['world']=='depot' and data['errors']==0
    assert [row['team'] for row in data['rows']]==['cyan','amber']
    # Slot, equip number, accepted shots, loaded, reserve, reloads started and
    # completed, empty clicks, reload active, allowed to shoot.
    states = dict(returned=[19,2,1,11,24,0,0,0,False,True],
                  ready=[27,3,1,5,10,0,0,0,False,True],
                  reloading=[27,3,2,4,10,1,0,0,True,False],
                  complete=[27,3,2,5,9,1,1,0,False,True],
                  cooldown=[18,4,3,10,20,0,0,0,False,False],
                  recovered=[18,4,3,10,20,0,0,0,False,True],
                  fresh=[18,4,4,9,20,0,0,0,False,True])
    for row in data['rows']:
        assert row['audio']==[65,False,False,False]
        elapsed, delivered = row['gap']
        assert 0<elapsed<500 and delivered==0 and row['queued']>0
        assert row['offer']==[12,24,0,True,1,0]
        assert row['away']==row['back']==row['cancel']==[12,24,0,False,1,0]
        assert row['pending'][:-1]==states['returned'][:-1]
        assert row['restored']==[11,24,1,True,1,0]
        assert row['ordinary']==[4,10,2,True,2,0]
        assert row['blocked']==[10,20,3,False,4,1]
        assert row['states']=={stage:[mag,mag] for stage,mag in states.items()}
        assert row['me']['requests']==[[19,True,False],[27,False,False],
                                       [27,False,True],[18,False,False]]
        assert row['me']['commands']==[
            ['pulse',19,0,True],['equip',35,None,True],['equip',19,None,True],
            ['equip',27,None,True],['pulse',27,3,True],['reload',27,3,False],
            ['pulse',27,3,True],['equip',18,None,False],['pulse',18,4,False],
            ['pulse',18,4,True]]
        assert row['other']['commands']==row['other']['requests']==[]
        for role, local in [('me',True),('other',False)]:
            assert row[role]['cues']==[['pulse',19,1,local],['pulse',27,2,local],
                                       ['long-reload-complete',27,2,local],
                                       ['pulse',27,3,local],['pulse',18,4,local]]
    return len(data['rows'])


def run(game, out):
    from playwright.sync_api import sync_playwright
    from verify_web_package import local_game, environment, hashes
    from frontline_load_check import register
    from roundtrip_series import join
    from safestop_browser import DRIVER
    from volleydelay_keys import TEAMS

    inventory = game/'SHA256SUMS'
    digest = sha256(inventory.read_bytes()).hexdigest()
    expected = {s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    assert hashes(game) == dict(expected, SHA256SUMS=digest)
    errors, tabs = [], []
    with TemporaryDirectory() as tmp, sync_playwright() as pw, pw.chromium.launch(
            channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
        work = Path(tmp)
        with local_game(work,game.resolve(),environment(work)) as host:
            url = 'http://127.0.0.1:'+str(host.port)
            for name in ['Copper','Willow']:
                page = browser.new_page(viewport=dict(width=1280,height=800))
                page.set_default_timeout(9000)
                page.on('pageerror',lambda _:errors.append('page'))
                register(page,url)
                page.goto(url+'/?world=depot',wait_until='domcontentloaded')
                if page.locator('#arda-intro-skip').is_visible():
                    page.locator('#arda-intro-skip').click()
                page.locator('#player-name').fill(name)
                page.evaluate(DRIVER)
                page.evaluate(WATCH)
                tabs.append(page)
            join(tabs,'casual','CS-'+token_hex(4).upper())
            rows = [exercise(tabs[i],tabs[1-i],team) for i,team in enumerate(TEAMS)]
            data = dict(chrome=browser.version, world='depot', rows=rows, errors=len(errors),
                        inventory=digest, client=expected['wwwroot/client.js'])
    out.mkdir(parents=True)
    (out/'summary.json').write_text(json.dumps(data, separators=(',',':'))+'\n',encoding='utf8',newline='\n')
    print('Teams checked',verify(data,out))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists():
        parser.error('Enable assertions and use an unused output directory.')
    run(args.game,args.out)
