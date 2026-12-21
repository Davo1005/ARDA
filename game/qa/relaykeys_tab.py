"""Exercise native Chrome keyboard navigation of the weapon selector in a private match."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import TEAMS, digest, focus, join, save, setup

WATCH="""()=>{
  const group=document.querySelector('#loadout-options');
  const menu=document.querySelector('#loadout-toggle');
  const log=audit.rack={start:audit.sent.length,shortcuts:[],steps:[]};
  group.addEventListener('keydown',event=>{
    if(event.code==='Digit3')
      log.shortcuts.push([event.ctrlKey,event.altKey,event.metaKey,event.repeat,event.isTrusted]);
  },true);
  window.recordChoice=label=>{
    const focus=document.activeElement;
    const open=!group.hidden;
    if(open!==!group.inert || open!==(menu.getAttribute('aria-expanded')==='true') ||
       open!==!!group.getClientRects().length || !document.querySelector('#released').hidden ||
       audit.state.phase!=='playing')throw Error('Unexpected selector visibility or pause at '+label);
    const selected=[...group.querySelectorAll('[aria-pressed=true]')];
    if(selected.length!==1 || Number(selected[0].dataset.slot)!==audit.me.activeSlot)
      throw Error('Missing selected slot at '+label);
    log.steps.push([label,Number(focus.dataset.slot)||focus.id,open,audit.me.activeSlot,
      audit.me.equipSequence,audit.me.pulseSequence]);
  };
}"""

# Each selection should return control to the canvas without a second input.
STEPS=[
    ('open',19,True,19,0),
    ('next',20,True,19,0),
    ('back',19,True,19,0),
    ('ignored',19,True,19,0),
    ('escape','loadout-toggle',False,19,0),
    ('reopen',19,True,19,0),
    ('enter-target',20,True,19,0),
    ('enter','arena-view',False,20,1),
    ('space-open',20,True,20,1),
    ('space-target',19,True,20,1),
    ('space','arena-view',False,19,2),
]


def verify(report,folder):
    assert report['world']=='depot' and report['loopbackOnly'] and report['sound']==DEFAULT
    assert [row['team'] for row in report['rows']]==list(TEAMS)
    for row in report['rows']:
        assert row['shortcuts']==[[True,False,False,False,True],[False,True,False,False,True],
                                  [False,False,True,False,True],[False,False,False,True,True]]
        assert row['commands']==[['equip',20],['equip',19]]
        assert [step[-1] for step in row['steps']]==[0]*len(STEPS)
        initial=row['steps'][0][4]
        assert row['steps']==[[key,focus,opened,slot,initial+offset,0]
                              for key,focus,opened,slot,offset in STEPS]
        assert row['peer']==[[19,initial,0],[20,initial+1,0],[19,initial+2,0]]
        assert set(row['images'])=={row['team']+'-'+stage+'.png' for stage in ('browse','escape')}
        for name,expected in row['images'].items():
            assert digest(folder/name)==expected
    return dict(teams=2,steps=2*len(STEPS),ignored=8,choices=4,images=4)


def exercise(page,peer,out):
    focus(page)
    page.wait_for_function('audit.me.activeSlot===19 && audit.me.weaponReady')
    page.locator('#round-start').wait_for(state='hidden')
    team=page.evaluate('audit.me.team')
    page.evaluate(WATCH)
    images={}
    seen=[]

    def photograph(stage):
        photo=out/f'{team}-{stage}.png'
        page.locator('#loadout').screenshot(path=str(photo),animations='disabled')
        images[photo.name]=digest(photo)

    def confirm(slot):
        page.wait_for_function('s=>audit.me.activeSlot===s&&audit.me.weaponReady',arg=slot)
        peer.wait_for_function("""([team,slot])=>audit.state.players.some(
           p=>p.team===team&&p.activeSlot===slot&&p.weaponReady&&!p.isBot)""",arg=[team,slot])
        seen.append(peer.evaluate("""team=>{
          const p=audit.state.players.find(x=>x.team===team);
          return [p.activeSlot,p.equipSequence,p.pulseSequence];
        }""",team))

    def press(key,label,slot=None):
        page.keyboard.press(key)
        if slot is not None:
            confirm(slot)
        page.evaluate('key=>recordChoice(key)',label)

    confirm(19)
    toggle=page.locator('#loadout-toggle')
    toggle.focus()
    press('Enter','open')
    press('Tab','next')
    photograph('browse')
    press('Shift+Tab','back')
    keys=page.keyboard
    keys.press('Control+3')
    keys.press('Alt+3')
    # Keeping Digit3 down through Meta release makes the next Digit3 a
    # genuine repeat without modifiers, which must also be ignored.
    keys.down('Meta')
    keys.down('3')
    keys.up('Meta')
    keys.down('3')
    keys.up('3')
    page.evaluate("recordChoice('ignored')")
    press('Escape','escape')
    photograph('escape')
    press('Enter','reopen')
    press('Tab','enter-target')
    press('Enter','enter',20)
    toggle.focus()
    press('Space','space-open')
    press('Shift+Tab','space-target')
    press('Space','space',19)
    row=page.evaluate("""()=>{
        const {start,steps,shortcuts}=audit.rack;
        return {steps,shortcuts,commands:audit.sent.slice(start).map(c=>[c[1],c[2]])};
    }""")
    row.update(team=team,images=images,peer=seen)
    print(team,row['steps'],row['shortcuts'],row['commands'],flush=True)
    return row


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment, hashes, local_game
    inv=game/'SHA256SUMS'
    assert digest(inv)==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inv.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    errors=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            pages=setup(browser,f'http://127.0.0.1:{server.port}',errors)
            join(pages,'casual','RK-'+token_hex(4).upper())
            rows=[]
            for page,peer in (pages,pages[::-1]):
                assert page.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
                rows.append(exercise(page,peer,out))
                assert page.evaluate(SETTINGS)==DEFAULT
            for page in pages:
                page.close()
            assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'],world='depot',
                        worldRevision=receipt['worlds']['depot'],chrome=browser.version,
                        loopbackOnly=True,sound=DEFAULT,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('game','receipt','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use a separate output folder.')
    report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(report,args.out))
    save(args.out/'summary.json',report)
