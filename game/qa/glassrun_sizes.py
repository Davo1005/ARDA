"""Measure the controls during AWP, scope, knife and rifle changes."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import TEAMS, digest, focus, join, setup
from marchline_sizes import MEASURE, changes
from verify_web_package import environment, hashes, local_game

SIZES = ((1366,768),(1280,800),(1024,768),(900,700),(844,390),(640,320),(390,844),(320,700))
SAMPLE = MEASURE.replace("'knife-status'].filter", "'knife-status','touch-scope'].filter").replace(
    'return {view:', """const scope=document.getElementById('touch-scope');
    return {scope:box('touch-scope'),pressed:scope.getAttribute('aria-pressed'),
      scoped:document.getElementById('stage').hasAttribute('data-scoped'),view:""")


def record(p,folder,team,size,views):
    focus(p)
    # A resized page retains its old scroll offset. Start with the same
    # alignment as the game on entry, then let every switch run unaided.
    p.evaluate("document.getElementById('match').scrollIntoView({block:'start',behavior:'instant'})")
    def sample(tag):
        p.wait_for_timeout(115)
        view=p.evaluate(SAMPLE)
        if team=='amber' and size[0] in (1280,640,320) and tag in ('rifle','scope','knife'):
            image=folder/f'{team}-{size[0]}-{tag}.png'
            p.locator('#round-actions').screenshot(path=image)
            view['image']=digest(image)
        views.append(view)
    sample('rifle')
    p.locator('#loadout-toggle').press('Enter')
    p.locator('#loadout-options [data-slot="27"]').press('Enter')
    p.wait_for_function('audit.me.activeSlot===27')
    focus(p)
    sample('awp')
    if team=='amber':
        p.locator('#touch-scope').tap()
    else:
        p.locator('#arena-view').hover()
        p.mouse.down(button='right')
    p.wait_for_function("document.getElementById('stage').hasAttribute('data-scoped')")
    sample('scope')
    p.keyboard.press('k')
    p.wait_for_function('audit.me.activeSlot===35')
    if team=='cyan':
        p.mouse.up(button='right')
    sample('knife')
    p.keyboard.press('1')
    p.wait_for_function('audit.me.activeSlot===19')
    sample('back')


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    expected={s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    expected['SHA256SUMS']=digest(inventory)
    assert hashes(game)==expected
    errors=[]
    rows=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            class Pair:
                count=0
                def new_page(self,**options):
                    self.count+=1
                    p=browser.new_page(has_touch=self.count==2,**options)
                    return p
            pages=setup(Pair(),f'http://127.0.0.1:{server.port}',errors)
            join(pages,'casual','SA-'+token_hex(4))
            for p,team in zip(pages,TEAMS):
                focus(p)
                assert p.evaluate('audit.me.team')==team
                assert p.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
                p.locator('#round-start').wait_for(state='hidden')
                for w,h in SIZES:
                    p.set_viewport_size(dict(width=w,height=h))
                    p.wait_for_timeout(385)
                    views=[]
                    record(p,out,team,(w,h),views)
                    print(team,w,h,changes(views),[v['overflow'] for v in views],flush=True)
                    rows.append(dict(team=team,size=[w,h],views=views))
                assert p.evaluate(SETTINGS)==DEFAULT
            assert not errors
            version=browser.version
    assert hashes(game)==expected
    return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=version,
                revision=receipt['worlds']['depot'],rows=rows)



def verify(data,folder,receipt,reference=False):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['commit']==receipt['commit'] and data['archiveSha256']==receipt['sha256']
    assert data['revision']==receipt['worlds']['depot']
    assert [(r['team'],tuple(r['size'])) for r in data['rows']]==[(t,s) for t in TEAMS for s in SIZES]
    canvas=buttons=0
    for row in data['rows']:
        views=row['views']
        touch=row['team']=='amber'
        width=row['size'][0]
        assert [v['slot'] for v in views]==[19,27,27,35,19]
        assert [v['scoped'] for v in views]==[False,False,True,False,False]
        for v,tag in zip(views,['rifle','awp','scope','knife','back'],strict=True):
            assert v['touch']==touch and v['label']==('Strike' if tag=='knife' else 'Fire')
            assert (v['scope'] is not None)==(v['slot']==27 and touch)
            assert (v['reload'] is None)==(v['slot']==35)
            assert (v['knife'] is not None)==(v['slot']==35)
            assert v['pressed']==('true' if tag=='scope' else 'false')
            assert min(v['view'])>0
            for k in ('actions','fire','beacon','reload','knife','scope'):
                if v[k] is not None:
                    x,y,w,h=v[k]
                    assert x>=0 and x+w<=width*10+1 and min(w,h)>0
            if touch and width in (1280,640,320) and tag in ('rifle','scope','knife'):
                path=folder/f"amber-{width}-{tag}.png"
                assert digest(path)==v['image'] and path.read_bytes().startswith(b'\x89PNG')
            if not reference:
                assert not v['overflow'],(row['size'],v)
        changed=set(changes(views))
        canvas+=bool(changed & {'view','canvas'})
        buttons+=bool(changed & {'actions','fire','beacon'})
    if reference:
        assert buttons==8 and canvas==1
    else:
        assert not canvas and not buttons
    return dict(sizes=len(SIZES),teams=2,swaps=len(data['rows'])*3,canvas=canvas,buttons=buttons)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('game','receipt','out'):
        p.add_argument(k,type=Path)
    p.add_argument('--reference',action='store_true')
    args=p.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        p.error('Enable assertions and use a new directory outside the game.')
    args.out.mkdir(parents=True)
    receipt=json.loads(args.receipt.read_bytes())
    data=run(args.game.resolve(),receipt,args.out)
    (args.out/'summary.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    print(verify(data,args.out,receipt,args.reference))
