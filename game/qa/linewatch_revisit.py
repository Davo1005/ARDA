"""Alternate two packaged WebGL views to check the cost of returning to small maps."""
from argparse import ArgumentParser
from contextlib import ExitStack
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from linewatch_heap import ROOT, SETUP, read

WORLDS = ('observatory','rain-gardens','reedline-conservatory','yerevan')
ORDER = ((0,1),(1,0),(1,0),(0,1))


def capture(games,receipts):
    from playwright.sync_api import sync_playwright
    from verify_web_package import hashes, environment, local_game
    from roundtrip_series import digest

    with ExitStack() as stack:
        pw=stack.enter_context(sync_playwright())
        pages=[]
        for game,receipt in zip(games,receipts,strict=True):
            inv=game/'SHA256SUMS'
            assert digest(inv)==receipt['inventorySha256']
            files={s[66:]:s[:64] for s in inv.read_text('utf8').splitlines()}
            assert hashes(game)==dict(files,SHA256SUMS=receipt['inventorySha256'])
            temp=Path(stack.enter_context(TemporaryDirectory()))
            host=stack.enter_context(local_game(temp,game,environment(temp)))
            browser=stack.enter_context(pw.chromium.launch(channel='chrome',args=['--mute-audio']))
            page=browser.new_page()
            page.goto(f'http://127.0.0.1:{host.port}/health')
            page.evaluate(SETUP)
            pages.append((page,page.context.new_cdp_session(page)))
        rows=[]
        for lap,order in enumerate(((0,1),*ORDER)):
            for world in WORLDS:
                for index in order:
                    page,cdp=pages[index]
                    cdp.send('HeapProfiler.collectGarbage')
                    row=page.evaluate('key=>visit(key)',world)
                    rows.append(dict(row,lap=lap,index=index))
        print('Captured',len(rows),'visits in two independent Chrome sessions')
        return dict(chrome=browser.version,archives=[r['sha256'] for r in receipts],rows=rows)


def verify(data,receipts):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['archives']==[r['sha256'] for r in receipts]
    expected=[(lap,w,index) for lap,pair in enumerate(((0,1),*ORDER)) for w in WORLDS for index in pair]
    rows=data['rows']
    assert [(r['lap'],r['world'],r['index']) for r in rows]==expected
    base={r['world']:r['models'][1]['mesh'] for r in read(ROOT/'lightpass/mesh.json')['rows']}
    for r in rows:
        world=r['world']
        assert r['revision']==receipts[r['index']]['worlds'][world] and r['same']
        assert r['hashes']==[base[world][k] for k in ('data','normal')]
        assert [u[0] for u in r['uploads']]==[base[world]['vertices']*k for k in (32,12)]
        assert 0 < r['duration'] <= r['elapsed'] and all(u[1]>=0 for u in r['uploads'])
    # Exclude the first visit. The duration field starts at setScene, so
    # use elapsed to include the lighting index built earlier in setArena.
    def sample(w,i):
        return median(r['elapsed'] for r in rows if r['lap'] and r['world']==w and r['index']==i)/1000
    return {w:[sample(w,0),sample(w,1)] for w in WORLDS}


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for key in ('prior','current','out'):
        parser.add_argument(key,type=Path)
    args=parser.parse_args()
    games=[args.prior.resolve(),args.current.resolve()]
    if not __debug__ or args.out.exists() or any(args.out.resolve().is_relative_to(p) for p in games):
        parser.error('Use a new path outside both installations with assertions enabled.')
    receipts=[read(ROOT/k/'player.json') for k in ('lightpass','linewatch')]
    result=capture(games,receipts)
    print(verify(result,receipts))
    args.out.write_bytes((json.dumps(result,indent=2)+'\n').encode())
