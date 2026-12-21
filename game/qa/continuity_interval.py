"""Interrupt a real two-player series between rounds on a loopback publication."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright, expect
from frontline_load_check import local_build, register
from roundtrip_series import TAP, join


def run(package, output, trial):
    folder = output/trial
    folder.mkdir(exist_ok=True, parents=True)
    errors, tabs = [], []
    with local_build(package) as url, sync_playwright() as pw, pw.chromium.launch(
            channel='chrome', args=['--mute-audio']) as browser:
        for name in ('Copper', 'Willow'):
            page = browser.new_page(viewport=dict(width=1280, height=800))
            page.set_default_timeout(10000)
            page.on('pageerror', lambda err: errors.append(str(err)))
            page.add_init_script('('+TAP+')()')
            register(page, url)
            page.goto(url+'/?world=opal-viaduct', wait_until='domcontentloaded')
            if page.locator('#arda-intro-skip').is_visible():
                page.locator('#arda-intro-skip').click()
            expect(page.locator('#world')).to_have_value('opal-viaduct')
            page.locator('#player-name').fill(name)
            tabs.append(page)
        join(tabs, 'zone-control', 'OPAL-CUP')
        print('Zone Control 1v1 running', trial, flush=True)
        tabs[0].wait_for_function("audit.state.phase==='finished'", timeout=101000)
        from continuity_interval_result import finish
        result = finish(tabs, folder, trial)
        assert not errors, errors
        result['server'] = sha256((package/'PrismYard.Server.dll').read_bytes()).hexdigest()
        (folder/'report.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('trial', choices=['before','after','timeout'])
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    run(args.package, args.output, args.trial)
