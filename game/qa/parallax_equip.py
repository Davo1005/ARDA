"""Locate cold weapon selection costs in a new isolated Chrome page."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
from parallax_latency import CASES, SETUP
import verify_web_package as package


def sample(browser, origin, order):
    page = browser.new_page(reduced_motion='no-preference')
    page.goto(origin+'/health')
    page.evaluate(SETUP)
    profiler = page.context.new_cdp_session(page)
    profiler.send('Profiler.enable')
    profiler.send('Profiler.setSamplingInterval', {'interval': 250})
    profiler.send('Profiler.start')
    page.evaluate('''async cases=>{
      for(const c of cases){
        await measure.select(c);
        await measure.sample(-1);
      }
    }''', order)
    profile = profiler.send('Profiler.stop')['profile']
    page.close()
    # Keep only sample counts for game functions. No traces or source URLs.
    known = {'finish','photograph','raster','gloveLighting','faceLight','noise','saturate'}
    counts = Counter()
    for node in profile['nodes']:
        frame = node['callFrame']
        name = frame['functionName']
        if name in ('(idle)', '(root)'):
            continue
        if frame['url'].endswith('/studio.js') and name in known:
            category = name
        elif '/finishes/' in frame['url']:
            category = 'paint'
        elif name == '(garbage collector)':
            category = 'gc'
        else:
            category = 'other'
        counts[category] += node.get('hitCount',0)
    assert counts['finish'] and counts['raster']
    return counts


def run(game, out):
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        with package.local_game(work,game,package.environment(work)) as server:
            with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
                origin = f'http://127.0.0.1:{server.port}'
                trials = [sample(browser, origin, order) for order in [CASES, CASES[::-1], CASES]]
                report = dict(chrome=browser.version, intervalUs=250, equipCount=3*len(CASES),
                              server=package.sha((game/package.DLL).read_bytes()),
                              trials=trials, total=sum(trials,Counter()))
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x',encoding='utf8',newline='\n') as f:
        json.dump(report,f,indent=2)
        f.write('\n')
    print(report['total'])


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    package.require(__debug__ and not args.out.exists(),'Enable assertions and use a new output file')
    run(args.game.resolve(),args.out.resolve())
