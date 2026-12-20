"""Measure matched frames at the turn, the two entrances and the deck."""
from argparse import ArgumentParser
from pathlib import Path

from playwright.sync_api import sync_playwright

from wellmark_film import LOAD, OPEN, write
from wellmark_timings import TIME, paired

from quillbend_views import POSES

VIEWS = {key: POSES[key] for key in ('approach', 'return', 'tram', 'door', 'deck')}


def measure(browser, urls, views=VIEWS, world='melbourne'):
    pages, revisions = [], []
    load = LOAD.replace('width:640px;height:360px', 'width:800px;height:450px')
    load = load.replace('view.art.skyline', 'view.art?.skyline')
    for url in urls:
        page = browser.new_page()
        page.goto(url.rstrip('/') + '/health')
        page.evaluate(OPEN)
        revisions.append(page.evaluate(load, world))
        pages.append(page)
    assert revisions[0] != revisions[1]

    samples = []
    for cycle in range(2):
        for i, (key, (x, z, yaw)) in enumerate(views.items()):
            for tier, label in [(1, 'high'), (.5, 'balanced'), (0, 'low')]:
                for zoom in (1, 2):
                    # TIME uses a standing camera at 1x and a crouched one at 2x.
                    args = dict(pose=dict(x=x, z=z, y=0, yaw=yaw), tier=tier, zoom=zoom, swing=False)
                    for page in pages:
                        page.evaluate(TIME, dict(args, first=-4, count=4))
                    for block in range(4):
                        lead = (i + zoom + cycle + block) % 2
                        row = dict(view=key, zoom=zoom, cycle=cycle, first=6*block, tier=label, lead=lead)
                        for n in (lead, 1-lead):
                            row[('before', 'after')[n]] = pages[n].evaluate(
                                TIME, dict(args, first=row['first'], count=6))
                        samples.append(row)
    groups = {tier: paired([row for row in samples if row['tier'] == tier])
              for tier in ('high', 'balanced', 'low')}
    for group in groups.values():
        assert group['blocks'] == 16 * len(views)
        assert group['before']['finish']['n'] == group['after']['finish']['n'] == 96 * len(views)
    return dict(browser=browser.version, size=[800,450], revisions=revisions, views=views,
                groups=groups, summary=paired(samples), samples=samples)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        result = measure(browser, [args.before, args.after])
    write(args.output, result)
    print(result['summary'])
