"""Check every atlas landing and return to a magnified origin."""
import argparse
import json
from pathlib import Path

from glint_atlas_check import VIEWS, enter, near, expect, sync_playwright, write


def inspect(url, manifest, output):
    sectors = json.loads(manifest.read_bytes())['sectors']
    assert len(sectors) == 24
    errors, requests, landings = [], [], {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=1120, height=800), reduced_motion='reduce')
        page.on('pageerror', lambda exc: errors.append(str(exc)))
        page.on('request', lambda r: requests.append(r.url.split('/')[-1])
                if '/assets/sector-atlas/' in r.url and r.url.endswith('.webp') else None)
        activate = enter(page, url, False)
        activate('inspect-magnify')
        page.wait_for_function('()=>shot.magnified')
        origin = page.evaluate('shot')
        assert not requests, requests
        expected = {v['file'] for v in sectors['yerevan']['poses'][0]['photos'].values()}
        for key, sector in sectors.items():
            results = landings[key] = {}
            for angle, target in zip(VIEWS, sector['poses'], strict=True):
                activate('journal-toggle')
                activate('journal-atlas-open')
                if len(landings) == 1 and angle == VIEWS[0]:
                    page.wait_for_function("()=>document.querySelector('#atlas-status').hidden")
                    assert set(requests) == expected, requests
                page.locator('#atlas-world').select_option(key)
                activate('atlas-'+angle)
                activate('atlas-visit')
                results[angle] = near(page, key, target)
                expect(page.locator('#inspect-arrival-text')).to_have_text(target['arrivalClue'])
                activate('inspect-scenic-return' if key == 'yerevan' else 'journal-city-return')
                near(page, 'yerevan', origin)
                expect(page.locator('#world')).to_have_value('yerevan')
                assert not errors, errors
            print(key, flush=True)
        write(output, dict(origin=origin, landings=landings, returns=sum(map(len, landings.values())),
                           requestedBeforeAtlas=0, firstPair=sorted(expected), errors=errors))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('manifest', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    inspect(args.url, args.manifest, args.output)
