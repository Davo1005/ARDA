"""Verify the archived Armenian WebSocket comparison offline, or check a new replay."""
import argparse
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/relaybench/pairs'
ASSEMBLY = 'fbda5cf4cc826dcee759941ebc96b9902af6fd074fc5ab199a73c639f645e435'
RAW_SHA = 'c6ecb62c8cf79ed4a608c0584138ea677b76bcb5fb227a34a601f0067b46fff5'
TEMPLATE_SHA = '74639d6300acc0a2b85491fa578376d6886ae42c277c794058a8db7076682a83'
# Warm the server in both modes before each set. M = fifteen compressed, P = all plain.
PLAN = [(count, 'mixed' if mode == 'M' else 'plain', index >= 2)
        for count, order in ((1, 'PM' 'MPPM'), (2, 'MP' 'PMMP' 'MPPM'))
        for index, mode in enumerate(order)]


def p95(values):
    samples = sorted(values)
    assert samples and all(math.isfinite(x) and x >= 0 for x in samples)
    return round(samples[math.ceil(len(samples) * .95) - 1], 2)


def validate(room, mixed):
    assert room['sequences'] == [10] * 16 and room['privateRecipients'] == 8
    assert len(bytes.fromhex(room['shotFeedHash'])) == 32
    assert len(room['ownMs']) == len(room['allMs']) == 160
    assert all(0 <= own <= last for own, last in zip(room['ownMs'], room['allMs']))
    assert room['timedFrames'] == room['states'] and room['echoes'] == [61] * 16
    for key in ('states', 'stateGapsMs', 'decodedBytes', 'receivedBytes', 'commandJSONBytes',
                'progress', 'travel'):
        assert len(room[key]) == 16, key
    assert min(room['travel']) > .02 and min(room['commandJSONBytes']) > 0
    assert all(7 <= progress <= 9 for progress in room['progress'])
    for index, count in enumerate(room['states']):
        assert count >= 192 and len(room['stateGapsMs'][index]) == count - 1
        ratio = room['receivedBytes'][index] / room['decodedBytes'][index]
        if mixed and index < 15:
            assert 0 < ratio < .5
        else:
            assert .95 < ratio < 1.05


def summarize(windows):
    elapsed = sum(w['elapsedMs'] for w in windows) / 1000
    rooms = [r for w in windows for r in w['rooms']]

    def rate(key):
        return round(sum(sum(r[key]) for r in rooms) / elapsed / 2**20, 3)

    return dict(
        rooms=windows[0]['count'], mode=windows[0]['mode'],
        seconds=round(elapsed, 3), windows=len(windows),
        cores=round(sum(w['serverCpuMs'] for w in windows) / elapsed / 1000, 3),
        windowCores=[round(w['serverCpuMs'] / w['elapsedMs'], 3) for w in windows],
        inboundMiBps=rate('receivedBytes'), decodedMiBps=rate('decodedBytes'),
        peakResidentMiB=round(max(max(w['workingSetSamples']) for w in windows) / 2**20, 2),
        shots=sum(len(r['allMs']) for r in rooms),
        p95ShotMs=p95(t for r in rooms for t in r['allMs']),
        p95FeedGapMs=p95(t for r in rooms for gaps in r['stateGapsMs'] for t in gaps),
        p95DriftMs=p95(t for w in windows for t in w['sendDriftMs']))


def report(capture):
    assert capture['assembly'] == ASSEMBLY
    windows = capture['windows']
    assert len(windows) == len(PLAN) == 16
    feeds = set()
    for w, (count, mode, measured) in zip(windows, PLAN):
        assert w['count'] == len(w['rooms']) == count and w['mode'] == mode
        assert w['measured'] is measured
        assert 7950 <= w['elapsedMs'] <= 8500 and w['serverCpuMs'] > 0
        assert len(w['workingSetSamples']) > 40 and min(w['workingSetSamples']) > 0
        assert len(w['sendDriftMs']) == 212
        for room in w['rooms']:
            validate(room, mode == 'mixed')
            assert room['shotFeedHash'] not in feeds
            feeds.add(room['shotFeedHash'])
    summaries = [summarize([w for w in windows if w['measured'] and
                            w['mode'] == mode and w['count'] == count])
                 for count in (1, 2) for mode in ('mixed', 'plain')]
    assert [row['shots'] for row in summaries] == [320, 320, 1280, 1280]
    return dict(assembly=ASSEMBLY, summaries=summaries,
                trials=[dict(summarize([w]), measured=w['measured']) for w in windows])


def verify(folder=ROOT, *, replay=False):
    if replay:
        raw = (folder / 'timing.json').read_bytes()
    else:
        raw = gzip.decompress((folder / 'timing.json.gz').read_bytes())
        assert sha256(raw).hexdigest() == RAW_SHA
    result = report(json.loads(raw))
    assert result == json.loads((folder / 'summary.json').read_bytes())
    if not replay:
        html = (folder / 'index.html').read_text(encoding='utf8')
        pattern = r'(?<=<script type="application/json" id="report">).*?(?=</script>)'
        embedded, = re.findall(pattern, html, flags=re.S)
        assert json.loads(embedded) == result
        template = re.sub(pattern, 'REPORT_JSON', html, flags=re.S)
        assert sha256(template.encode()).hexdigest() == TEMPLATE_SHA
    print('Verified 4 warmups, 12 measurements, 3,200 accepted shots and all summaries.')
    return result


def check_view(page, result, count, width):
    rows = [s for s in result['summaries'] if s['rooms'] == count]
    trials = [s for s in result['trials'] if s['measured'] and s['rooms'] == count]
    labels = {'mixed': 'Սեղմումով', 'plain': 'Առանց սեղմման'}
    assert page.locator('button[aria-pressed=true]').get_attribute('data-n') == str(count)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert page.locator('html').get_attribute('lang') == 'hy'
    reduction = 100 - 100 * rows[0]['inboundMiBps'] / rows[1]['inboundMiBps']
    assert f'{reduction:.1f}%' in page.locator('#lead').inner_text()
    assert f"{sum(r['shots'] for r in rows):,}" in page.locator('#counts').inner_text()
    cards = page.locator('#charts article')
    assert cards.count() == 4 and all(cards.nth(i).is_visible() for i in range(4))
    assert (cards.nth(0).bounding_box()['y'] == cards.nth(1).bounding_box()['y']) == (width > 650)
    for i, (key, digits) in enumerate([('inboundMiBps', 2), ('cores', 2),
                                       ('p95ShotMs', 2), ('peakResidentMiB', 1)]):
        maximum = max(r[key] for r in result['summaries'])
        bars = cards.nth(i).locator('.row')
        assert bars.count() == 2
        for j, row in enumerate(rows):
            bar = bars.nth(j)
            assert bar.locator('span').inner_text() == labels[row['mode']]
            value = float(bar.locator('strong').inner_text().split()[0])
            assert abs(value - row[key]) <= .500001 * 10**-digits
            percent = bar.locator('i').evaluate("e => parseFloat(e.style.getPropertyValue('--w'))")
            assert abs(percent - 100 * row[key] / maximum) < .001
    table = page.locator('tbody tr')
    assert table.count() == len(trials)
    for i, trial in enumerate(trials):
        cells = table.nth(i).locator('td').all_text_contents()
        assert len(cells) == 6 and cells[0] == labels[trial['mode']]
        assert int(cells[5]) == trial['shots']
        for cell, key in zip(cells[1:5], ('cores', 'inboundMiBps', 'p95ShotMs', 'p95DriftMs')):
            assert abs(float(cell) - trial[key]) <= .005001


def browser_check(folder, result):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        for width in (380, 1040):
            page = browser.new_page(viewport={'width': width, 'height': 800}, offline=True)
            errors = []
            page.on('pageerror', errors.append)
            page.on('request', lambda r: errors.append(r.url) if not r.url.startswith('file:') else None)
            page.goto((folder / 'index.html').resolve().as_uri())
            check_view(page, result, 2, width)
            page.locator('button[data-n="1"]').click()
            check_view(page, result, 1, width)
            page.keyboard.press('Tab')
            page.keyboard.press('Enter')
            check_view(page, result, 2, width)
            assert not errors, errors
            page.close()
    print('Verified the offline Armenian chart at 380 and 1040 pixels with pointer and keyboard.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay', type=Path, help='Verify fresh timing.json and summary.json')
    parser.add_argument('--browser', action='store_true', help='Also test the archived chart in offline Chrome')
    args = parser.parse_args()
    if args.replay and args.browser:
        parser.error('The chart describes the recorded sample. Use --browser without --replay.')
    data = verify(args.replay or ROOT, replay=args.replay is not None)
    if args.browser:
        browser_check(ROOT, data)
