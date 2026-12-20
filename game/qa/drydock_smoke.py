"""Exercise Drydock on a single running game. Requires Chrome, Playwright and Pillow."""
import argparse

from playwright.sync_api import sync_playwright

from drydock_rain import LOAD, OPEN, SCRIPT, WORLD, people_in_front, poses


def smoke(url):
    dry = {'a2-rail', 'a2-rail-match', 'open-low', 'open-scope', 'open-zoom', 'open-reduce'}
    wet = {'upper-stand', 'lower-stand', 'open-high', 'open-balanced'}
    batch = [q for q in poses() if q['key'] in dry | wet] + people_in_front()
    assert {q['key'] for q in batch} >= dry | wet
    script = SCRIPT.read_text(encoding='utf8')
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=800, height=450))
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(url.rstrip('/') + '/health')
        page.evaluate(OPEN)
        revision = page.evaluate(LOAD.replace('view.art.skyline', 'view.art?.skyline'), WORLD)
        for software in (False, True):
            results = {}
            for reduce_motion in (False, True):
                page.emulate_media(reduced_motion='reduce' if reduce_motion else 'no-preference')
                args = dict(width=800, height=450, software=software,
                            batch=[q for q in batch if q['reduced'] == reduce_motion])
                for row in page.evaluate(script, args):
                    key, rain = row['key'], row['rain']
                    results[key] = rain
                    assert rain['centre'] == 0, key
                    assert (rain['pixels'] == 0) == (key in dry), (key, rain)
                    if key.startswith(('bridge/', 'kitchen/')):
                        assert row['actor']['strong'] > 20, key
                        assert rain['pixels'] == rain['through'], (key, rain)
                    if key.startswith('kitchen/'):
                        assert rain['overlap'] == 0, (key, rain)
            assert len(results) == len(batch)
            assert results['open-high']['pixels'] > results['open-balanced']['pixels']
            print(revision[:12], 'Canvas' if software else 'WebGL', len(results), 'views passed')
        assert not errors, errors


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so the checks are active.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url', nargs='?', default='http://127.0.0.1:5081')
    smoke(parser.parse_args().url)
