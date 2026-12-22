"""Compare first-shot reloads with one receiver deliberately behind its peer."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

TEAMS = ('cyan', 'amber')
STATUS = """() => {
    const b = document.getElementById('reload-device');
    const p = audit.me;
    const count = type => audit.sent.filter(t => t === type).length;
    return [p.longAmmo.loaded, p.longAmmo.reserve, p.pulseSequence,
            !b.hidden && b.getAttribute('aria-disabled')==='false', count('pulse'), count('reload')];
}"""


def exercise(tabs, index, out, fixed):
    from roundtrip_series import focus
    from changeover_tabs import picture
    from coldframe_respawn import PHOTO
    from lastseat_browser import SETTINGS
    actor, peer = tabs[index], tabs[1-index]
    focus(actor)
    actor.wait_for_function("audit.me?.weaponReady && audit.me.activeSlot===19")
    keys = actor.keyboard
    team = TEAMS[index]
    assert actor.evaluate('audit.me.team') == peer.evaluate('audit.other.team') == team
    row = {'team':team, 'audio':actor.evaluate(SETTINGS), 'images':{}}

    def photo(phase):
        name = f'{team}-{phase}.webp'
        row['images'][name] = picture(out, name, actor.evaluate(PHOTO))

    keys.press('r')
    row['full'] = actor.evaluate(STATUS)
    photo('ready')
    actor.evaluate('audit.pausedIn=true')
    keys.down('Space')
    peer.wait_for_function('audit.other.pulseSequence===1 && audit.other.longAmmo.loaded===11')
    row['peer'] = peer.evaluate('audit.other.longAmmo.loaded')
    row['early'] = actor.evaluate(STATUS)
    keys.down('r')
    keys.down('r')  # auto-repeat
    row['request'] = actor.evaluate(STATUS)
    keys.up('r')
    keys.press('r')  # even a second press cannot spend the same pending shot twice
    row['repeat'] = actor.evaluate(STATUS)
    if fixed:
        peer.wait_for_function('audit.other.longAmmo.reloading')
    photo('early')
    row['queued'] = actor.evaluate('audit.resumeIn()')
    if not fixed:
        actor.wait_for_function("""audit.me.longAmmo.loaded===11 &&
          document.querySelector('#reload-device[aria-disabled="false"]:not([hidden])')""")
        keys.press('r')
    peer.wait_for_function('audit.other.longAmmo.reloading')
    actor.wait_for_function('audit.me.longAmmo.reloading')
    keys.press('r')
    row['loading'] = actor.evaluate(STATUS)
    photo('reload')
    for page, seat in [(actor,'me'), (peer,'other')]:
        page.wait_for_function(f'audit.{seat}.longAmmo.reloadCompletedSequence===1 && audit.{seat}.weaponReady')
    actor.wait_for_timeout(330)
    row['held'] = actor.evaluate(STATUS)
    keys.up('Space')
    keys.press('Space')
    for page, seat in [(actor,'me'), (peer,'other')]:
        page.wait_for_function(f'audit.{seat}.pulseSequence===2 && audit.{seat}.longAmmo.loaded===11')
    row['fresh'] = actor.evaluate(STATUS)
    photo('fresh')
    actor.evaluate('audit.pausedIn=true')
    actor.wait_for_function("document.getElementById('control-hint').textContent.includes('Connection delayed')")
    keys.press('r')
    row['delayed'] = actor.evaluate(STATUS)
    row['restored'] = actor.evaluate('audit.resumeIn()')
    actor.wait_for_function("!document.getElementById('control-hint').textContent.includes('Connection delayed')")
    row['resumed'] = actor.evaluate(STATUS)
    for page, seat in [(actor,'me'), (peer,'other')]:
        row[seat] = page.evaluate("""seat=>{
            const a=audit[seat].longAmmo;
            return [a.loaded,a.reserve,a.reloadStartedSequence,a.reloadCompletedSequence];
        }""",seat)
    assert actor.evaluate(SETTINGS) == row['audio']
    return row


def verify(data, folder, fixed):
    assert data['fixed'] is fixed and data['world']=='depot' and data['errors']==0
    assert [r['team'] for r in data['rows']]==list(TEAMS)
    for r in data['rows']:
        assert r['audio']==[65,False,False,False] and r['queued']>0 and r['restored']>0
        assert r['full']==[12,24,0,False,0,0] and r['peer']==11
        assert r['early']==[12,24,0,fixed,1,0]
        assert r['request']==r['repeat']==[12,24,0,False,1,int(fixed)]
        assert r['loading']==[11,24,1,False,1,1]
        assert r['held']==[12,23,1,False,1,1]
        assert r['fresh']==r['resumed']==[11,23,2,True,2,1]
        assert r['delayed']==[11,23,2,not fixed,2,1]
        assert r['me']==r['other']==[11,23,1,1]
        assert set(r['images'])=={r['team']+'-'+step+'.webp' for step in ('ready','early','reload','fresh')}
        for name,digest in r['images'].items():
            raw=(folder/name).read_bytes()
            assert raw[8:12]==b'WEBP' and sha256(raw).hexdigest()==digest
    return sum(r['request'][-1] for r in data['rows'])


def click_test(tabs, index, out, fixed):
    from roundtrip_series import focus
    from lastseat_browser import SETTINGS
    actor, peer = tabs[index], tabs[1-index]
    focus(actor)
    actor.wait_for_function("audit.me?.weaponReady && audit.me.activeSlot===19")
    team = TEAMS[index]
    assert actor.evaluate('audit.me.team') == peer.evaluate('audit.other.team') == team
    row = {'team':team, 'audio':actor.evaluate(SETTINGS), 'images':{}}

    def click():
        box = actor.locator('#reload-device').bounding_box()
        actor.mouse.click(box['x']+box['width']/2,box['y']+box['height']/2)
        actor.mouse.move(0,0)

    def photo(phase):
        name = f'{team}-{phase}.png'
        region = actor.locator('#round-actions').bounding_box()
        raw = actor.screenshot(clip=region,path=out/name)
        row['images'][name] = sha256(raw).hexdigest()

    actor.evaluate("audit.pausedIn=true")
    actor.keyboard.press('Space')
    peer.wait_for_function('audit.other.longAmmo.loaded===11')
    click()
    row['early'] = actor.evaluate(STATUS)
    if fixed:
        peer.wait_for_function('audit.other.longAmmo.reloading')
    row['queued'] = actor.evaluate('audit.resumeIn()')
    actor.wait_for_function('f=>audit.me.longAmmo.loaded===11 && audit.me.longAmmo.reloading===f',arg=fixed)
    actor.wait_for_timeout(180)
    photo('receipt')
    row['first'] = actor.evaluate(STATUS)
    if not fixed:
        click()
    for page, seat in [(actor,'me'), (peer,'other')]:
        page.wait_for_function(f'audit.{seat}.longAmmo.reloadCompletedSequence===1 && audit.{seat}.weaponReady')
    row['complete'] = actor.evaluate(STATUS)
    actor.keyboard.press('Space')
    peer.wait_for_function('audit.other.pulseSequence===2 && audit.other.longAmmo.loaded===11')
    actor.wait_for_function('audit.me.pulseSequence===2 && audit.me.longAmmo.loaded===11')
    actor.evaluate('audit.pausedIn=true')
    actor.wait_for_function("document.getElementById('control-hint').textContent.includes('Connection delayed')")
    photo('stalled')
    click()
    row['stalled'] = actor.evaluate(STATUS)
    if not fixed:
        peer.wait_for_function('audit.other.longAmmo.reloading')
    row['resumed'] = actor.evaluate('audit.resumeIn()')
    if fixed:
        actor.wait_for_function("document.querySelector('#reload-device[aria-disabled=false]')")
        click()
    for page, seat in [(actor,'me'), (peer,'other')]:
        page.wait_for_function(f'audit.{seat}.longAmmo.reloadCompletedSequence===2 && audit.{seat}.weaponReady')
    row['end'] = actor.evaluate(STATUS)
    assert actor.evaluate(SETTINGS) == row['audio']
    return row


def verify_click(data, folder, fixed):
    assert data['fixed'] is fixed and data['world']=='depot' and data['errors']==0
    assert [r['team'] for r in data['rows']]==list(TEAMS)
    for r in data['rows']:
        assert r['audio']==[65,False,False,False] and r['queued']>0 and r['resumed']>0
        assert r['early']==[12,24,0,False,1,int(fixed)]
        assert r['first']==[11,24,1,not fixed,1,int(fixed)]
        assert r['complete']==[12,23,1,False,1,1]
        assert r['stalled']==[11,23,2,not fixed,2,2-int(fixed)]
        assert r['end']==[12,22,2,False,2,2]
        assert set(r['images'])=={r['team']+'-'+step+'.png' for step in ('receipt','stalled')}
        for name,digest in r['images'].items():
            raw=(folder/name).read_bytes()
            assert raw[1:4]==b'PNG' and sha256(raw).hexdigest()==digest
    return sum(r['early'][-1] for r in data['rows'])


def run(game, out, fixed, mouse=False):
    from playwright.sync_api import sync_playwright
    from verify_web_package import local_game, environment
    from frontline_load_check import register
    from roundtrip_series import join
    from safestop_browser import DRIVER
    errors, tabs = [], []
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp, sync_playwright() as pw, pw.chromium.launch(
            channel='chrome',args=['--mute-audio']) as browser:
        work = Path(tmp)
        with local_game(work,game.resolve(),environment(work)) as host:
            url='http://127.0.0.1:'+str(host.port)
            for name in ['Copper','Willow']:
                page=browser.new_page(viewport=dict(width=1280,height=800))
                page.set_default_timeout(9000)
                page.on('pageerror',lambda _:errors.append('page'))
                register(page,url)
                page.goto(url+'/?world=depot',wait_until='domcontentloaded')
                if page.locator('#arda-intro-skip').is_visible():
                    page.locator('#arda-intro-skip').click()
                page.locator('#player-name').fill(name)
                page.evaluate(DRIVER)
                tabs.append(page)
            join(tabs,'casual','RX-'+token_hex(4).upper())
            trial=click_test if mouse else exercise
            rows=[trial(tabs,i,out,fixed) for i in range(2)]
            data=dict(fixed=fixed,chrome=browser.version,world='depot',rows=rows,errors=len(errors),
                      inventory=sha256((game/'SHA256SUMS').read_bytes()).hexdigest(),
                      client=sha256((game/'wwwroot/client.js').read_bytes()).hexdigest())
    (out/'summary.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8',newline='\n')
    check=verify_click if mouse else verify
    print('Early reloads',check(data,out,fixed))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--fixed',action='store_true')
    parser.add_argument('--mouse',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.exists():
        parser.error('Enable assertions and use an unused output directory.')
    run(args.game,args.out,args.fixed,args.mouse)
