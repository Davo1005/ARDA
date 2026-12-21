"""Replay native Amberfold steps in the published Rosevault WebGL renderer."""
from argparse import ArgumentParser
import base64
import importlib.util
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'
SOURCE = ROOT / 'lastpost/source'
REPORT = ROOT / 'amberfold/opening'
SPEC = importlib.util.spec_from_file_location('capture', SOURCE / 'capture.py')
capture = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(capture)


def measure(browser, folder, phase, url, mode):
    data = json.loads((folder / phase / 'frames.json').read_bytes())
    w, h, smooth = capture.MODES[mode]
    page = browser.new_page(viewport=dict(width=w, height=h))
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(url.rstrip('/')+'/health')
    version = page.evaluate(capture.LOAD)
    if version != data['revision']:
        raise ValueError('Live and native revisions differ')
    probe = (SOURCE / 'probe.js').read_text(encoding='utf-8-sig')
    probe = probe.replace("toDataURL('image/png')", "toDataURL('image/webp',.95)")
    page.evaluate(probe, dict(width=w, height=h, smooth=smooth))
    rows = {}
    cache = {}
    for frame in data['frames']:
        target = 'a3'
        if frame['camera']['id'] != 'c5' or frame['shot']['yaw'] != frame['camera']['yaw']:
            raise ValueError('Shot and view differ')
        for policy, poses in capture.POLICIES.items():
            actors = [capture.actor(a) for a in frame[poses] if a['id'] != 'c5']
            request = dict(camera=capture.actor(frame['camera']), actors=actors,
                           target=target, timeMs=frame['timeMs'])
            key = json.dumps(request, separators=(',', ':'))
            if key not in cache:
                photo = mode == '800-off' and (frame['side'], frame['posture'], policy, frame['tick']) == ('right','SS','ideal',12)
                sample = page.evaluate('([q,photo])=>stepSample(q,photo)', [request, photo])
                if len(actors) != 15 or not sample['c']:
                    raise ValueError('Incomplete occupied control')
                if photo:
                    (folder / (phase+'.webp')).write_bytes(base64.b64decode(sample['image']))
                cache[key] = [len(sample['v']), sample['onBody']]
            name = '/'.join([frame['side'],frame['posture'],policy])
            rows.setdefault(name, []).append(cache[key])
    page.close()
    if errors:
        raise ValueError(errors)
    if len(rows) != 24 or any(len(series) != 31 for series in rows.values()):
        raise ValueError('Incomplete movement trace')
    print(mode, phase, len(cache), 'unique draws', flush=True)
    return dict(revision=version, uniqueInputs=len(cache), traces=rows)


def summarise(folder):
    report = {}
    for mode in capture.MODES:
        pair = {}
        masks = []
        for phase in ('before','after'):
            data = json.loads((folder / (phase+'-'+mode+'.json')).read_bytes())
            traces = data['traces']
            labels = [tuple(row) for key in sorted(traces) for row in traces[key]]
            mask = [(body>0, colour>0) for body,colour in labels]
            masks.append(mask)
            visible = sum(c for _,c in mask)
            if any(a != b for a,b in mask):
                raise ValueError('A3 depth mask and natural colour disagree')
            first = {key: next(i for i, v in enumerate(series) if v[1]) for key,series in traces.items()}
            pair[phase] = dict(revision=data['revision'], uniqueInputs=data['uniqueInputs'], labels=len(labels),
                               visibleA3=visible, hiddenA3=len(labels)-visible,
                               minVisibleColourPixels=min(v for _,v in labels if v),
                               maxVisibleColourPixels=max(v for _,v in labels),
                               rightSSIdealTick12BodyAndColour=traces['right/SS/ideal'][12],
                               firstVisibleTick=first)
        pair['changedVisibilityLabels'] = sum(a!=b for a,b in zip(*masks,strict=True))
        if pair['changedVisibilityLabels'] or pair['before']['visibleA3'] != 478:
            raise ValueError('A3 exposure changed. Inspect per-tick labels in the output folder.')
        # First visible ticks are identical for the two builds.
        pair['firstVisibleTick'] = pair['before'].pop('firstVisibleTick')
        del pair['after']['firstVisibleTick']
        report[mode] = pair
    (folder / 'visibility.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    return report


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('before')
    parser.add_argument('after')
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--enable-unsafe-swiftshader',
            '--mute-audio', '--disable-renderer-backgrounding']) as browser:
        for mode in ('800-off','360-on'):
            for phase in ('before','after'):
                report = measure(browser, args.scratch, phase, getattr(args,phase), mode)
                (args.scratch / (phase+'-'+mode+'.json')).write_text(json.dumps(report)+'\n', encoding='utf8')
    summary = summarise(args.scratch)
    for mode, pair in json.loads((REPORT / 'visibility.json').read_bytes()).items():
        for phase in ('before','after'):
            if summary[mode][phase]['revision'] != pair[phase]['revision']:
                raise ValueError('Arena revision changed')


if __name__ == '__main__':
    main()
