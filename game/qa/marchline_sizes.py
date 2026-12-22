"""Compare a live weapon, knife and pistol across both inputs and seven sizes."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import TEAMS, digest, focus, join, setup
from shiftfire_sizes import SIZES
from verify_web_package import environment, hashes, local_game

MEASURE = """()=>{
  const box=id=>{
    const e=document.getElementById(id);
    if(!e||!e.getClientRects().length)return null;
    const r=e.getBoundingClientRect();
    return [r.x,r.y,r.width,r.height].map(v=>Math.round(v*10));
  };
  const canvas=document.getElementById('arena-view');
  const overflow=['use-device','team-beacon','reload-device','knife-status'].filter(id=>{
    const e=document.getElementById(id);
    return box(id)&&(e.scrollHeight>e.clientHeight+1||e.scrollWidth>e.clientWidth+1);
  });
  return {view:[canvas.width,canvas.height],canvas:box('arena-view'),fire:box('use-device'),
    actions:box('round-actions'),reload:box('reload-device'),beacon:box('team-beacon'),
    knife:box('knife-status'),slot:audit.me.activeSlot,touch:navigator.maxTouchPoints>0,
    label:document.getElementById('use-device').textContent,overflow};
}"""

def run(game,receipt):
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
                    views=[p.evaluate(MEASURE)]
                    for key,slot in [('k',35),('2',18),('1',19)]:
                        p.keyboard.press(key)
                        p.wait_for_function('s=>audit.me.activeSlot===s',arg=slot)
                        p.wait_for_timeout(175)
                        views.append(p.evaluate(MEASURE))
                    print(team,w,h,changes(views),[v['overflow'] for v in views],flush=True)
                    rows.append(dict(team=team,size=[w,h],views=views))
                assert p.evaluate(SETTINGS)==DEFAULT
            assert not errors
            version=browser.version
    assert hashes(game)==expected
    return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=version,
                revision=receipt['worlds']['depot'],rows=rows)


def changes(views):
    return [k for k in ('view','canvas','actions','fire','beacon') if any(v[k]!=views[0][k] for v in views)]


def verify(data,receipt,reference=False):
    assert data['commit']==receipt['commit'] and data['archiveSha256']==receipt['sha256']
    assert data['revision']==receipt['worlds']['depot']
    assert [(r['team'],tuple(r['size'])) for r in data['rows']]==[(t,s) for t in TEAMS for s in SIZES]
    canvas=buttons=0
    for row in data['rows']:
        views=row['views']
        assert [v['slot'] for v in views]==[19,35,18,19]
        assert [v['label'] for v in views]==['Fire','Strike','Fire','Fire']
        for v in views:
            assert v['touch']==(row['team']=='amber')
            assert (v['reload'] is None)==(v['slot']==35)
            assert min(v['view'])>0 and all(min(v[k][2:])>0 for k in ('fire','canvas','actions','beacon'))
            if not reference:
                assert not v['overflow']
                assert (v['knife'] is not None)==(v['slot']==35)
                assert (v['knife'] or v['reload'])==views[0]['reload']
        changed=set(changes(views))
        canvas+=bool(changed & {'view','canvas'})
        buttons+=bool(changed & {'actions','fire','beacon'})
    if reference:
        assert canvas and buttons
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
        p.error('Enable assertions and use a new file outside the game.')
    receipt=json.loads(args.receipt.read_bytes())
    data=run(args.game.resolve(),receipt)
    args.out.write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    print(verify(data,receipt,args.reference))
