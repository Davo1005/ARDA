"""Replay the kitchen tangent matrix across both observer postures and rendering paths."""
import argparse
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

from kitchen_tangent import SIZES, b, matrix, motion, probe


def measure(browser, url, cases):
    with urlopen(url.rstrip('/') + '/api/arena?world=' + b.COIL, timeout=8) as response:
        revision = json.load(response)['mapRevision']
    counts = {}
    for width, height in SIZES:
        name = f'{width}x{height}'
        counts[name] = probe(browser, url, width, height, revision, cases)
    return dict(mapRevision=revision, counts=counts)


def compare(before, after, output):
    room = json.loads(gzip.decompress((motion.OUT/'room.json.gz').read_bytes()))
    cases = matrix(room)
    prior = json.loads((motion.OUT.parents[1]/'kitchen-tangent/matrix.json').read_bytes())
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
        a = measure(chrome, before, cases)
        assert a['mapRevision'] == prior['mapRevision'] and a['counts'] == prior['counts']
        print('Reproduced the original 360 readings', flush=True)
        z = measure(chrome, after, cases)
        assert a['mapRevision'] != z['mapRevision']
        version = chrome.version
    result = {}
    for size, rows in z['counts'].items():
        result[size] = {}
        for stance in ('SC', 'CC'):
            selected = [v for k, v in rows.items() if f'/{stance}/1/0/' in k]
            assert len(selected) == 27
            result[size][stance] = [
                dict(visible=sum(x>0 for x in values), minimum=min(values), maximum=max(values))
                for values in zip(*selected)
            ]
            print(size, stance, result[size][stance])
        controls = [key for key in rows if '/-1/16/' in key]
        assert len(controls)==6 and all(min(rows[key])>0 for key in controls)
    b.write(output,dict(browser=version, before=a['mapRevision'],after=z['mapRevision'],
                        columns=prior['columns'],initial=result,counts=z['counts']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    compare(args.before,args.after,args.output)
