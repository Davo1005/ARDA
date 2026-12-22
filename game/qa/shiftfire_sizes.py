"""Measure the arena and action buttons through a real incoming state pause."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import TEAMS, digest, focus, join, setup
from stillaim_hold import GATE
from verify_web_package import environment, hashes, local_game

SIZES = ((1366, 768), (1280, 800), (1024, 768), (844, 390), (640, 320), (390, 844), (320, 700))
MEASURE = """()=>{
  const rect=id=>{
    const box=document.getElementById(id).getBoundingClientRect();
    return [box.x,box.y,box.width,box.height].map(v=>Math.round(v*10));
  };
  const el=document.getElementById('arena-view');
  return {view:[el.width,el.height],canvas:rect('arena-view'),fire:rect('use-device'),
          reload:rect('reload-device'),marker:rect('team-beacon'),label:rect('control-hint'),
          delayed:late(),touch:navigator.maxTouchPoints>0};
}"""


def run(game, receipt):
    from playwright.sync_api import sync_playwright
    from frontline_load_check import register

    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    files={s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    files['SHA256SUMS']=digest(inventory)
    assert hashes(game)==files
    rows=[]
    errors=[]
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server, pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            class Pair:
                count=0

                def new_page(self,**options):
                    self.count+=1
                    p=browser.new_page(has_touch=self.count==2,**options)
                    p.add_init_script('('+GATE+')()')
                    return p

            pages=setup(Pair(),f'http://127.0.0.1:{server.port}',errors,register)
            join(pages,'gun-game','SA-'+token_hex(4))
            for p,team in zip(pages,TEAMS):
                assert p.evaluate('audit.me.team')==team
                assert p.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
                focus(p)
                p.locator('#round-start').wait_for(state='hidden')
                for w,h in SIZES:
                    p.set_viewport_size(dict(width=w,height=h))
                    p.wait_for_function('!late()&&audit.me.activeSlot===19')
                    p.wait_for_timeout(450)
                    before=p.evaluate(MEASURE)
                    p.evaluate('stopFrames()')
                    p.wait_for_function('late()')
                    p.wait_for_timeout(160)
                    paused=p.evaluate(MEASURE)
                    packets=p.evaluate('continueFrames()')
                    p.wait_for_function('!late()')
                    p.wait_for_timeout(180)
                    after=p.evaluate(MEASURE)
                    print(team,w,h,packets,[s['view'] for s in (before,paused,after)],flush=True)
                    rows.append(dict(team=team,size=[w,h],packets=packets,views=[before,paused,after]))
                assert p.evaluate(SETTINGS)==DEFAULT
            assert not errors
            version=browser.version
    assert hashes(game)==files
    return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=version,
                revision=receipt['worlds']['depot'],rows=rows)


def verify(data, receipt):
    assert data['commit']==receipt['commit'] and data['archiveSha256']==receipt['sha256']
    assert data['revision']==receipt['worlds']['depot']
    assert [(r['team'],tuple(r['size'])) for r in data['rows']]==[(t,s) for t in TEAMS for s in SIZES]
    totals=dict(canvas=0,buttons=0)
    for r in data['rows']:
        assert r['packets']>=2
        a,b,c=r['views']
        assert not a['delayed'] and b['delayed'] and not c['delayed']
        assert all(x['touch']==(r['team']=='amber') for x in (a,b,c))
        assert min(a['view'])>0 and a==c
        totals['canvas']+=any(a[k]!=b[k] for k in ('view','canvas'))
        totals['buttons']+=any(a[k]!=b[k] for k in ('fire','reload','marker'))
    return totals


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and select a new file outside the game.')
    receipt=json.loads(args.receipt.read_bytes())
    data=run(args.game.resolve(),receipt)
    args.out.write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    print(verify(data,receipt))
