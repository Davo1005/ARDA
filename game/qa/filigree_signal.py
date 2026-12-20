"""Verify the night signal through a full light cycle in private and published views."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
import json

from playwright.sync_api import sync_playwright

from bluewire_views import pictures, capture, write
from filigree_trial import ASSET, upright


class Trial:
    def __init__(self, browser, source):
        self.browser = browser
        self.source = source

    def new_page(self, **kwargs):
        page = self.browser.new_page(**kwargs)
        page.route('**/fanlight.js*', lambda r: r.fulfill(body=self.source, content_type='text/javascript'))
        return page


def inspect(before, target, output, width):
    lamp = pictures()['signal']
    poses = {'signal' + str(t): dict(lamp, wick=dict(stage='spark', elapsed=t, still=t==4000))
             for t in (0, 175, 350, 525, 675, 875, 1050, 1250, 1500, 2000, 4000)}
    code = upright(urlopen(before.rstrip('/') + ASSET).read(), width)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        baseline, mesh = capture(browser, before, output/'before', poses)
        pilot, variant = capture(Trial(browser, code), before, output/'trial', poses)
        assert mesh['faces'] == 298 and variant['faces'] == 304
        assert baseline == pilot
        unique = {mode: len({baseline['files'][k+'-'+mode+'.webp'] for k in poses}) for mode in ('canvas','webgl')}
        assert min(unique.values()) >= 2
        info = dict(width=width, unique=unique, hashes=baseline['files'], poses=poses, source=sha256(code).hexdigest())
        if target:
            final, actual = capture(browser, target, output/'after', poses)
            assert final['files'] == baseline['files'] and actual == variant
            assert code == urlopen(target.rstrip('/') + ASSET).read()
            info.update(before=baseline['mapRevision'], after=final['mapRevision'])
    write(output/'comparison.json', info)
    print(len(poses), 'instants, unchanged signal frames per renderer', unique)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('output', type=Path)
    parser.add_argument('--after')
    parser.add_argument('--width', type=int, default=14)
    args = parser.parse_args()
    inspect(args.before, args.after, args.output, args.width)
