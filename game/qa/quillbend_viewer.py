"""Validate the offline Ink Junction photos and play back the fixed-step traces."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]/'verification'/'arda-worlds'/'quillbend'


def read(name):
    return json.loads((ROOT / (name+'.json')).read_bytes())


def build_trace(refresh):
    proof = read('views/visibility')
    data = {'offscreen': [name for name, r in proof['changes'].items()
                          if not r['pixels'] and name.endswith('-s-2x') and
                          proof['changes'][name.replace('-s-', '-c-')]['pixels']]}
    for phase in ('before','after'):
        shots = proof['editions'][phase]['shots']
        assert len(shots) == 52
        for name, photo in shots.items():
            path = ROOT/'views'/phase/(name+'.webp')
            assert hashlib.sha256(path.read_bytes()).hexdigest() == photo['sha256'], path
        turn = read('routes/'+phase+'-turn')
        assert (turn['rail']['x'],turn['rail']['z']) == (-14.5,17.25)
        for test, line in zip(turn['trials'],turn['samples'],strict=True):
            hz = test['hz']
            assert line['hz'] == hz and line['start'] == -14.045
            points = [[f['x'],f['z']] for f in line['frames'] if f['tick'] <= hz]
            starts = [t['reached'] for t in test.get('original',test['released'])]
            assert len(starts) == 55 and sum(starts) == (45 if phase == 'before' else 55)
            data.setdefault(hz,{})[phase.title()] = dict(path=points,starts=starts)
    trace = 'const traces = '+json.dumps(data,separators=(',',':'))+';\n'
    if refresh:
        (ROOT/'trace.js').write_bytes(trace.encode())
    assert (ROOT/'trace.js').read_text() == trace
    return proof


def review(browser, width, out, photos):
    page = browser.new_page(viewport={'width':width,'height':840},has_touch=width==320)
    errors = []
    page.on('pageerror',lambda exc: errors.append(str(exc)))
    page.on('requestfailed',lambda req: errors.append(req.url))
    page.goto((ROOT/'index.html').as_uri())
    click = page.tap if width==320 else page.click
    page.locator('#new').evaluate('i=>i.decode()')
    page.screenshot(path=out/f'{width}.png',full_page=True)
    click('#prev')
    assert page.input_value('#view') == 'signal'
    click('#next')
    click('#past')
    assert page.input_value('#split') == '100'
    click('#both')
    page.locator('#split').press('ArrowLeft')
    assert page.input_value('#split') == '49'
    click('#now')
    click('#strip button:nth-child(2)')
    assert page.input_value('#view') == 'return'
    all_shots = page.evaluate("""async()=>{
        const pairs=[];
        for (const entry of document.querySelectorAll('#strip button')){
            entry.click();
            for(let i=0;i<2;i++){
                for(let j=0;j<2;j++){
                    const pair=[document.querySelector('#old'),document.querySelector('#new')];
                    await Promise.all(pair.map(im=>im.decode()));
                    if(document.documentElement.scrollWidth>innerWidth)throw Error('Window overflow');
                    if(pair.some(im=>im.naturalWidth!==640||im.naturalHeight!==360))throw Error('Photo size');
                    pairs.push(pair.map(im=>im.src.split('/views/')[1]));
                    document.querySelector('#lens').click();
                }
                document.querySelector('#stance').click();
            }
        }
        return pairs;
    }""")
    assert len(all_shots) == len(photos)
    for idx, phase in enumerate(('before','after')):
        assert {pair[idx] for pair in all_shots} == {phase+'/'+name+'.webp' for name in photos}
    for rate, last in [(60,51),(30,26)]:
        page.select_option('#rate',str(rate))
        assert page.input_value('#clock') == str(last)
        assert page.inner_text('#scoreBefore') == '45/55' and page.inner_text('#scoreAfter') == '55/55'
        page.locator('#clock').press('Home')
        assert page.locator('#clear').get_attribute('cx') == page.locator('#hit').get_attribute('cx')
        page.locator('#clock').press('ArrowRight')
        assert float(page.locator('#clear').get_attribute('cx')) > 163.68
        click('#play')
        page.wait_for_function("document.querySelector('#play').textContent==='Դիտել'", timeout=10000)
        assert page.input_value('#clock') == str(last)
        assert float(page.locator('#hit').get_attribute('cy')) < 80
        assert float(page.locator('#clear').get_attribute('cy')) > 248
    page.close()
    assert not errors, errors
    return dict(width=width,pairs=len(all_shots),rates=[30,60],touchEmulation=width==320,errors=errors)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    cli.add_argument('--refresh',action='store_true',help='Rebuild trace.js from the two route archives')
    args=cli.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    proof=build_trace(args.refresh)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as chrome:
        report = [review(chrome,width,args.out,proof['views']) for width in (1120,320)]
    (args.out/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report)
