"""Rehearse a film-free lobby in an isolated, temporary publication. No distribution."""
import argparse
import json
from pathlib import Path
import re
import secrets
import tempfile

from playwright.sync_api import sync_playwright, expect
import verify_web_package as package


def remove_opening(web):
    original = package.hashes(web)
    removed = {p for p in original if p.startswith('assets/arda/trailer')}
    expected = {'assets/arda/trailer.js', 'assets/arda/trailer.css'}
    expected.update('assets/arda/trailer/' + name + '.mp4' for name in
                    ('arda-last-hope', 'arda-intro-v2', 'arda-yerevan-opening-v1'))
    assert removed == expected, 'Review changes to the trailer inventory'
    assert all(p in removed for p in original if p.lower().endswith('.mp4'))
    for name in removed:
        (web/name).unlink()
    index = web/'index.html'
    markup = index.read_bytes().decode()
    for rule in [
        r'(?m)^ +<link [^>\n]*href="assets/arda/trailer\.css">\r?\n',
        r'(?m)^ +<script [^>\n]*src="assets/arda/trailer\.js[^"]*"></script>\r?\n',
        r'(?ms)^ +<dialog id="arda-intro" [^>]*>.*?</dialog>\r?\n',
        r'(?m)^ +<button id="arda-intro-replay" [^>]*>[^<]*</button>\r?\n'
    ]:
        markup, count = re.subn(rule, '', markup)
        assert count == 1, rule
    assert not re.search(r'arda-intro|trailer|\.mp4', markup, re.I)
    index.write_bytes(markup.encode())
    return original, sorted(removed)


def lobby(url):
    errors, requests = [], []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        page = browser.new_page()
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: requests.append(r.url))
        page.on('response', lambda r: errors.append(r.url) if r.status >= 500 else None)
        page.goto(url, wait_until='domcontentloaded')
        pick = page.locator
        assert pick('#arda-intro, #arda-intro-replay, #arda-intro-film').count() == 0
        pick('#player-name').fill('Courier')
        pick('#lobby-register').click()
        pick('#account-email').fill('arda.preview.' + secrets.token_hex(9) + '@gmail.com')
        pick('#account-password').fill(secrets.token_urlsafe(24))
        pick('#access-submit').click()
        pick('#local-mail').click()
        pick('#mail-link').click()
        pick('#confirm-proof button').click()
        expect(pick('#join')).to_be_visible()
        page.reload(wait_until='domcontentloaded')
        expect(pick('#join')).to_be_visible()
        assert not errors, errors
        assert not any('trailer' in r.lower() or '.mp4' in r.lower() for r in requests)
        return browser.version


def run(commit, work):
    revision = package.git('rev-parse', '--verify', '--end-of-options',
                           commit + '^{commit}').decode().strip()
    assert re.fullmatch('[0-9a-f]{40,64}', revision)
    source = package.export(revision, work)
    original, removed = remove_opening(source/'wwwroot')
    env = package.environment(work)
    config = work/'NuGet.Config'
    config.write_text('<configuration><packageSources><clear /></packageSources></configuration>')
    publication = work/'test'
    package.compile_project(source, publication, config, env, revision)
    assets = package.inventory(source, publication)
    assert original.keys() - assets.keys() == set(removed)
    assert [p for p in assets if assets[p] != original[p]] == ['index.html']
    outputs = package.hashes(publication)
    assert not set(outputs.values()).intersection(original[p] for p in removed)
    assert not any('trailer' in p.lower() or '.mp4' in p.lower() for p in outputs)
    for file in publication.glob('*.staticwebassets*.json'):
        assert b'trailer' not in file.read_bytes().lower()
    with package.local_game(work, publication, env) as game:
        result = package.smoke(game, assets, None)
        checked = []
        for name in removed:
            for suffix in ('', '?v=f700b6d02da7', '.br', '.gz'):
                path = '/' + name + suffix
                game.request('GET', path)
                response = game.getresponse()
                response.read()
                assert response.status == 404, (path, response.status)
                checked.append(path)
        browser = lobby('http://127.0.0.1:' + str(game.port))
    assert outputs == package.hashes(publication)
    result.update(commit=revision, excluded={p: original[p] for p in removed},
                  lobbySha256=assets['index.html'], missing404=checked, chrome=browser,
                  registrationAndReload=True, trailerRequests=0)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('commit')
    parser.add_argument('report', type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    with tempfile.TemporaryDirectory() as temp:
        record = run(args.commit, Path(temp).resolve())
    args.report.write_bytes((json.dumps(record, indent=2) + '\n').encode())
    print('Isolated preview passed.', record['servedAssets'], 'served files,',
          len(record['missing404']), 'removed paths checked. Test publication discarded.')
