"""Compare van render times in interleaved six-frame blocks on matched cameras."""
from argparse import ArgumentParser
from json import loads
from pathlib import Path
from playwright.sync_api import sync_playwright

from wellmark_film import LOAD, OPEN, write
from wellmark_timings import TIME, paired

ROOT = Path(__file__).resolve().parents[1] / 'verification' / 'arda-worlds' / 'clasp'
CASES = ('south-west', 'south-east', 'north-west', 'north-east')


def compare(browser, urls, proof):
    pages = []
    load = LOAD.replace('width:640px;height:360px', 'width:800px;height:450px')
    load = load.replace('view.art.skyline', 'view.art?.skyline')
    revisions = []
    for key, url in zip(('before', 'after'), urls, strict=True):
        page = browser.new_page()
        page.goto(url.rstrip('/') + '/health')
        page.evaluate(OPEN)
        rev = page.evaluate(load, 'gyumri')
        assert rev == proof[key]['mapRevision']
        revisions.append(rev)
        pages.append(page)

    readings = []
    for cycle in range(4):
        for idx, tag in enumerate(CASES):
            for tier, label in [(1, 'high'), (.5, 'balanced'), (0, 'low')]:
                for zoom, posture in [(1, 's'), (2, 'c')]:
                    name = f'{tag}-{posture}-{zoom}x'
                    cams = [dict((f, run['shots'][name][f]) for f in ('x', 'y', 'z', 'yaw'))
                            for run in (proof['before'],proof['after'])]
                    assert cams[0] == cams[1]
                    args = dict(pose=cams[0], zoom=zoom, tier=tier, swing=False)
                    for page in pages:
                        page.evaluate(TIME, dict(args, first=-4, count=4))
                    for block in range(4):
                        lead = (block+cycle+idx+zoom) % 2
                        row = dict(pose=name, first=6*block, cycle=cycle, tier=label, lead=lead)
                        for i in (lead, 1-lead):
                            row[('before','after')[i]] = pages[i].evaluate(
                                TIME, dict(args, first=6*block, count=6))
                        readings.append(row)
    groups = {label: paired([row for row in readings if row['tier']==label])
              for label in ('high','balanced','low')}
    for item in groups.values():
        assert item['blocks']==128 and item['before']['finish']['n']==item['after']['finish']['n']==768
    return dict(browser=browser.version, size=[800,450], revisions=revisions, groups=groups,
                summary=paired(readings), samples=readings)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    proof = loads((ROOT/'views/visibility.json').read_bytes())['editions']
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        result = compare(browser, [args.before,args.after], proof)
    write(args.output, result)
    print(result['summary'])
