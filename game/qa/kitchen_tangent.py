"""Measure the two kitchen tangencies and a visible control on the published scene."""
import argparse
import gzip
import json
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

import brassline_edges as b
import pinwing_motion as motion

SIZES = [(480, 270), (800, 450), (360, 204)]


def matrix(room):
    rows = {}
    for stance in ('SC', 'CC'):
        for tick, sign in ((0, 1), (16, -1)):
            key = f'lane/0/amber/{stance}/{sign}/{tick}/107'
            base = motion.configure(key, room['rows'][key])
            for outfit in ('wayfinder', 'fitter', 'signal'):
                for phase in ([-1] if tick else range(-1, 8)):
                    # Only the rig moves through a stride. Keep the target at the
                    # same coordinates so that the native tangent is unchanged.
                    rows[f'{key}/{outfit}/{phase}'] = dict(
                        base, model=outfit, amount=int(phase >= 0), phase=max(0, phase)*math.pi/4)
    return rows


def probe(browser, url, width, height, revision, rows):
    def resized(script):
        assert script.count('width=480') == script.count('height=270') == script.count('337.5') == 1
        return (script.replace('width=480', 'width='+str(width)).replace('height=270', 'height='+str(height))
                .replace('337.5', str(1.25*height)))

    page = browser.new_page()
    page.route('**/loadout-model.js*', lambda route: b.hook(route, 'body'))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(b.OPEN)
    assert page.evaluate(b.SETUP.replace('montreal', b.COIL), [])['revision'] == revision
    page.evaluate(resized(b.SOFTWARE.replace('montreal', b.COIL)))
    gl = b.ACTOR.replace('[1,.5,0]', '[1]').replace('[false,true]', '[false]')
    page.evaluate('()=>{window.glProbe='+resized(gl)+'}')
    masks = page.evaluate("""async cases=>{
      const rows=[];
      for(const cfg of cases){
        const [gl]=(await glProbe(cfg)).samples, [sw]=await frostActor(cfg);
        rows.push([gl.visible,sw.visible]);
      }
      return rows;
    }""", list(rows.values()))
    page.close()
    counts = dict(zip(rows, masks, strict=True))
    control = [v for k, v in counts.items() if '/-1/16/' in k]
    assert len(control) == 6 and all(min(v)>0 for v in control)
    return counts


def run(url, output):
    room = json.loads(gzip.decompress((motion.OUT/'room.json.gz').read_bytes()))
    revision = room['maps'][b.COIL]
    cases = matrix(room)
    assert len(cases) == 60
    counts = {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        for w, h in SIZES:
            name = f'{w}x{h}'
            samples = counts[name] = probe(browser, url, w, h, revision, cases)
            initial = [v for k, v in samples.items() if '/1/0/' in k]
            print(name, 'visible at start', [sum(v[i]>0 for v in initial) for i in (0, 1)], flush=True)
        version = browser.version
    output.parent.mkdir(parents=True, exist_ok=True)
    b.write(output, dict(browser=version, mapRevision=revision, columns=['WebGL', 'Canvas'], counts=counts))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    run(args.url, args.output)
