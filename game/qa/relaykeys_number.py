"""Check focus and real movement after each bank of quick-select keys."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, digest, focus, join, save, setup

SLOTS=(19,18,20,21,22,23,24,25,26)
WATCH="""()=>{
  const el=id=>document.getElementById(id);
  qa.readFocus=()=>[el('loadout').dataset.open==='true',
    el('loadout-options').contains(document.activeElement),document.activeElement===el('arena-view'),
    el('released').hidden];
  qa.position=()=>[Math.round(qa.me.x*1000),Math.round(qa.me.z*1000)];
  document.addEventListener('keydown',e=>{
    if(/^(Digit|Numpad)[1-9]$/.test(e.code))
      qa.lastKey=[e.code,e.defaultPrevented,e.repeat];
  });
}"""


def exercise(p,peer,team,delay,out,reference):
    focus(p)
    p.wait_for_function('qa.me.weaponReady')
    outcomes=[]
    for bank in ('Digit','Numpad'):
        # Choose the pistol first and return to the rifle at the end of each bank.
        for index in (2,3,4,5,6,7,8,9,1):
            key=bank+str(index)
            slot=SLOTS[index-1]
            p.locator('#loadout-toggle').click()
            assert p.evaluate('qa.readFocus()')==[True,True,False,True]
            p.evaluate('audit.sent=[]')
            composing=None
            if not reference and index==2:
                # An IME may consume digits while choosing a character.
                composing=p.evaluate("""()=>{
                  const e=new KeyboardEvent('keydown',{code:'Digit3',key:'3',
                    bubbles:true,cancelable:true,isComposing:true});
                  document.activeElement.dispatchEvent(e);
                  return [e.defaultPrevented,audit.sent.length,...qa.readFocus()];
                }""")
            p.keyboard.down(key)
            instant=p.evaluate('qa.readFocus()')
            # Late key-up and OS auto-repeat must never send an additional equip.
            p.keyboard.down(key)
            p.keyboard.up(key)
            p.wait_for_function('slot=>qa.me.activeSlot===slot',arg=slot)
            peer.wait_for_function('slot=>qa.peer.activeSlot===slot',arg=slot)
            state=p.evaluate('qa.readFocus()')
            row=dict(key=key,slot=slot,instant=instant,settled=state,lastKey=p.evaluate('qa.lastKey'))
            if composing is not None:
                row['composition']=composing
            if index==2:
                name=f'{team}-{delay}-{bank}.png'
                p.locator('#loadout').screenshot(path=str(out/name),animations='disabled')
                row.update(image=name,sha256=digest(out/name))
                start=p.evaluate('qa.position()')
                p.keyboard.down('d' if bank=='Digit' else 'a')
                p.wait_for_timeout(225)
                p.keyboard.up('d' if bank=='Digit' else 'a')
                p.wait_for_timeout(520+delay)
                row.update(start=start,end=p.evaluate('qa.position()'))
                print(team,delay,key,instant,state,row['start'],row['end'],flush=True)
            row['commands']=p.evaluate('audit.sent.map(c=>c.slice(1,3))')
            outcomes.append(row)
            if reference:
                focus(p)
    return dict(team=team,delay=delay,minimum=min(p.evaluate('qa.lag')),
                peak=max(p.evaluate('qa.lag')),rows=outcomes)


def verify(data,out,reference):
    assert data['reference'] is reference
    assert [(r['team'],r['delay']) for r in data['rows']]==[(t,d) for d in (0,160) for t in TEAMS]
    expected=[(bank+str(n),SLOTS[n-1]) for bank in ('Digit','Numpad') for n in (2,3,4,5,6,7,8,9,1)]
    for group in data['rows']:
        if group['delay']:
            assert 158<=group['minimum']<=group['peak']
        else:
            assert group['minimum']==group['peak']==0
        assert [(r['key'],r['slot']) for r in group['rows']]==expected
        for row in group['rows']:
            assert row['instant']==row['settled']==[reference,reference,not reference,True],row
            assert row['lastKey']==[row['key'],True,True],row
            first,*rest=row['commands']
            assert first==['equip',row['slot']]
            assert all(command==['input',None] for command in rest)
            assert bool(rest)==(row['slot']==18 and not reference)
            if row['slot']==18:
                if not reference:
                    assert row['composition']==[False,0,True,True,False,True]
                name=f"{group['team']}-{group['delay']}-{row['key'][:-1]}.png"
                assert row['image']==name and digest(out/name)==row['sha256']
                distance=sum(abs(a-b) for a,b in zip(row['end'],row['start'],strict=True))
                assert (distance==0 if reference else distance>100)
    return dict(selections=72,movementAttempts=8,images=8)


def run(game,out,receipt,reference):
    from playwright.sync_api import sync_playwright
    from shoulder_room import WATCH as LAG
    from verify_web_package import environment,local_game,hashes
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    rows=[]
    errors=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome') as browser:
            for delay in (0,160):
                tabs=setup(browser,f'http://127.0.0.1:{server.port}',errors)
                for page in tabs:
                    page.evaluate(LAG,delay)
                    page.evaluate(WATCH)
                join(tabs,'casual','RK-'+token_hex(4).upper())
                for page in tabs:
                    page.wait_for_function('qa.me&&qa.peer')
                    assert page.evaluate('qa.revision')==receipt['worlds']['depot']
                for page,peer in zip(tabs,reversed(tabs)):
                    team=page.evaluate('qa.me.team')
                    rows.append(exercise(page,peer,team,delay,out,reference))
                for page in tabs:
                    page.close()
                assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],world=receipt['worlds']['depot'],
                        chrome=browser.version,reference=reference,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    report=run(args.game.resolve(),args.out.resolve(),json.loads(args.receipt.read_bytes()),args.reference)
    print(verify(report,args.out,args.reference))
    save(args.out/'summary.json',report)
