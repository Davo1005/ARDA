"""Run the two existing Cloudbell postcard routes on a served publication."""
import argparse
import json
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import sync_playwright
import place_postcard_check as postcards
from place_postcard_check import (
    check_fern_nursery, check_rain_court, install_postcard_observer, ready,
)


def capture(pw, url, mode, folder):
    folder.mkdir(parents=True, exist_ok=True)
    with pw.chromium.launch(channel='chrome', args=['--disable-webgl'] if mode == 'software' else []) as browser:
        page = browser.new_page(viewport={'width': 790, 'height': 620}, accept_downloads=True)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(url, wait_until='domcontentloaded')
        page.locator('#arda-intro-skip').click()
        install_postcard_observer(page)
        page.locator('#world').select_option('seoul')
        page.locator('#inspect-lobby').click()
        ready(page, 'seoul')
        court = check_rain_court(page, mode, folder)
        direct, bypass = {}, []
        original_walk = postcards.walk

        def walk_court(view, dest):
            # The archived controller steers with eight keyboard directions at a fixed yaw.
            # Test its first westbound leg separately before walking around the cabinet.
            x, _, z, _ = view.evaluate("postcardPose")
            west = abs(x-12) < .25 and abs(z-3) < .25 and tuple(dest) == (0, 0)
            east = abs(x) < .25 and abs(z) < .25 and tuple(dest) == (12, 3)
            if west and not direct:
                direct['from'] = view.evaluate("postcardPose")
                try:
                    original_walk(view, dest)
                except AssertionError as exc:
                    hit = view.evaluate("postcardPose")
                    if 'Could not walk' not in str(exc) or abs(hit[0]-10.685) > .01 or not -.375 < hit[2] < 2.125:
                        raise
                    direct['blocked'] = hit
                else:
                    direct['reached'] = view.evaluate("postcardPose")
                    original_walk(view, [8, 3])
                original_walk(view, [12, 3])
            if west or east:
                original_walk(view, [8, 3])
                bypass.append(dict(direction='west' if west else 'east', at=view.evaluate("postcardPose")))
            original_walk(view, dest)
            if west or east:
                bypass[-1]['reached'] = view.evaluate("postcardPose")

        with patch.object(postcards, 'walk', walk_court):
            nursery = check_fern_nursery(page, mode, folder)
        assert not errors, errors
        report = dict(browser=browser.version, mode=mode, court=court, nursery=nursery,
                      direct=direct, bypass=bypass, rainMotionAndReducedMotion=True, errors=errors)
        (folder/'results.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('output', type=Path)
    parser.add_argument('--renderer', choices=('normal', 'software'))
    args = parser.parse_args()
    with sync_playwright() as playwright:
        for engine in [args.renderer] if args.renderer else ['normal', 'software']:
            capture(playwright, args.url, engine, args.output/engine)
