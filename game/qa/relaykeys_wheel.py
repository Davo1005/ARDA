"""Exercise scrolling, wheel selection and focus using a private two-player Chrome room."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, digest, focus, join, save, setup

WATCH = """()=>{
    const canvas=document.getElementById('arena-view');
    const group=document.getElementById('loadout-options');
    window.wheelLog=[];
    window.wheelFocus=()=>[document.activeElement===canvas,group.contains(document.activeElement),
       Number(document.activeElement.dataset.slot)||0,!group.hidden,document.getElementById('released').hidden];
    addEventListener('wheel',e=>{
        const target=e.target===canvas?'canvas':group.contains(e.target)?'group':'other';
        const events=wheelLog;
        events.push([target,e.isTrusted,e.ctrlKey,Math.sign(e.deltaY),e.defaultPrevented]);
        // Dispatch a second notch during the same input turn. Even on a busy
        // machine the second event must fall inside the debounce interval.
        if(target==='canvas'&&e.isTrusted&&!e.ctrlKey&&events.length===3){
            canvas.dispatchEvent(new WheelEvent('wheel',{bubbles:true,cancelable:true,deltaY:e.deltaY}));
        }
    });
}"""


def select(page, peer, team, delta, slot):
    page.mouse.wheel(0, delta)
    page.wait_for_function('s=>audit.me.activeSlot===s&&audit.me.weaponReady', arg=slot)
    peer.wait_for_function('([team,s])=>audit.state.players.some(p=>p.team===team&&!p.isBot&&p.activeSlot===s)',
                           arg=[team,slot])
    return page.evaluate('[audit.me.activeSlot,audit.me.equipSequence]')


def exercise(page, peer, out, reference):
    focus(page)
    page.wait_for_function('audit.me?.activeSlot===19&&audit.me.weaponReady')
    team=page.evaluate('audit.me.team')
    page.evaluate(WATCH)
    toggle=page.locator('#loadout-toggle')
    toggle.click()
    group=page.locator('#loadout-options')
    group.hover()
    top=group.evaluate('g=>g.scrollTop')
    page.mouse.wheel(0,120)
    page.wait_for_function("start=>document.querySelector('#loadout-options').scrollTop>start",arg=top)
    scroll=group.evaluate('g=>g.scrollTop')
    canvas=page.locator('#arena-view')
    rect=canvas.bounding_box()
    page.mouse.move(rect['x']+.84*rect['width'],rect['y']+.6*rect['height'])
    page.keyboard.down('Control')
    page.mouse.wheel(0,120)
    page.keyboard.up('Control')
    page.wait_for_function('wheelLog.length>=2')
    browsing=page.evaluate('wheelFocus()')
    assert page.evaluate('audit.me.activeSlot===19&&!audit.sent.length'),page.evaluate('wheelLog')
    selected=[select(page,peer,team,-120,18)]
    page.wait_for_timeout(230)
    state=page.evaluate('wheelFocus()')
    picture=out/f'{team}.png'
    page.locator('#loadout').screenshot(path=str(picture),animations='disabled')
    # The first post-wheel movement must work without an extra click.
    page.keyboard.down('d')
    page.wait_for_timeout(300)
    page.keyboard.up('d')
    moves=page.evaluate("audit.sent.filter(row=>row[1]==='input').length")
    print(team, state, moves, page.evaluate('wheelLog'),flush=True)
    if reference:
        canvas.focus()
    selected.append(select(page,peer,team,-120,38))
    page.wait_for_timeout(250)
    selected.append(select(page,peer,team,120,18))
    commands=page.evaluate("audit.sent.filter(row=>row[1]!=='input').map(row=>row.slice(1,3))")
    final=page.evaluate('wheelFocus()')
    wheel=page.evaluate('wheelLog')
    # The browser can still send wheel events to the canvas after Escape.
    # Scrolling the page must not equip a weapon or consume the next notch.
    page.wait_for_timeout(250)
    page.keyboard.press('Escape')
    page.wait_for_function("document.activeElement===document.getElementById('resume')")
    page.mouse.wheel(0,120)
    page.wait_for_function('wheelLog.length===7')
    page.wait_for_timeout(300)
    paused=page.evaluate('''()=>[wheelLog.at(-1),audit.me.activeSlot,audit.me.equipSequence,
        document.activeElement===document.getElementById('resume'),document.getElementById('released').hidden]''')
    peer.wait_for_function('([team,s])=>audit.state.players.some(p=>p.team===team&&p.activeSlot===s)',
                           arg=[team,paused[1]])
    if not reference:
        page.keyboard.press('Enter')
        page.wait_for_function('document.activeElement===document.getElementById("arena-view")')
        assert select(page,peer,team,120,19)==[19,4]
    return dict(team=team,scroll=[top,scroll],browsing=browsing,after=state,moves=moves,
                selected=selected,commands=commands,final=final,
                wheel=wheel,paused=paused,picture=picture.name,sha256=digest(picture))


def verify(report, folder=None):
    if not __debug__:
        raise AssertionError('Run with assertions enabled')
    assert report['loopbackOnly'] is True and type(report['reference']) is bool
    assert [r['team'] for r in report['rows']]==list(TEAMS)
    picker=[False,True,19,True,True]
    arena=[True,False,0,False,True]
    for r in report['rows']:
        assert r['scroll'][1]>r['scroll'][0]>=0
        assert r['browsing']==picker and r['final']==arena
        assert r['after']==(picker if report['reference'] else arena)
        assert r['moves']>=0 and (r['moves']==0)==report['reference']
        assert r['selected']==[[18,1],[38,2],[18,3]]
        assert r['commands']==[['equip',18],['equip',38],['equip',18]]
        assert r['wheel']==[
            ['group',True,False,1,False],
            ['canvas',True,True,1,False],
            ['canvas',True,False,-1,True],
            ['canvas',False,False,-1,True],
            ['canvas',True,False,-1,True],
            ['canvas',True,False,1,True],
        ],r['wheel']
        assert r['paused']==[['canvas',True,False,1,report['reference']],
                             19 if report['reference'] else 18,4 if report['reference'] else 3,True,False],r['paused']
        assert r['picture']==r['team']+'.png'
        if folder is not None:
            assert digest(folder/r['picture'])==r['sha256']
    return dict(teams=2,wraps=4,selections=6,resumed=0 if report['reference'] else 2)


def run(game, receipt, out, reference):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment, hashes, local_game
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert hashes(game)==dict({line[66:]:line[:64] for line in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    errors=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome') as browser:
            pages=setup(browser,f'http://127.0.0.1:{server.port}',errors)
            join(pages,'casual','RW-'+token_hex(4).upper())
            for page in pages:
                assert page.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
            rows=[exercise(page,pages[1-i],out,reference) for i,page in enumerate(pages)]
            assert not errors,errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        world=receipt['worlds']['depot'],chrome=browser.version,loopbackOnly=True,
                        reference=reference,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory outside the game.')
    report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve(),args.reference)
    print(verify(report,args.out))
    save(args.out/'summary.json',report)
