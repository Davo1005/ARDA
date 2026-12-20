"""Check the south lamp upright on both approaches in an isolated browser."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

from bluewake_trial import capture, compare, paths

ASSET = '/assets/worlds/lisbon/fanlight.js'
COMMENT = '  // A short enamel upright joins the south rails below the signal.\n'


def upright(source, mm):
    anchor = b'  return frame;'
    if source.count(anchor) != 1 or b'x-.163,1.891' in source:
        raise ValueError('Start with the three original ties')
    bar = f'  box(frame,blue,x-.163,1.891,z-.21,.{mm:03d},.168,.006);\n'
    return source.replace(anchor, (COMMENT + bar).encode() + anchor)


def trial(url, output, widths):
    source = urlopen(url.rstrip('/') + ASSET).read()
    output.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        rev, original = capture(browser, url, 298)
        result = dict(revision=rev, original=sha256(source).hexdigest(), cameras=paths, variants={})
        for mm in widths:
            print('Width', mm, flush=True)
            code = upright(source, mm)
            revision, frames = capture(browser, url, 304, code)
            if rev != revision:
                raise ValueError('Unstable baseline')
            result['variants'][mm] = dict(source=sha256(code).hexdigest(), paths=compare(original, frames))
            output.write_bytes((json.dumps(result, separators=(',', ':')) + '\n').encode())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('output', type=Path)
    parser.add_argument('--widths', nargs='+', type=int, default=[8, 10, 12, 14, 16, 18, 20])
    args = parser.parse_args()
    trial(args.before, args.output, args.widths)
