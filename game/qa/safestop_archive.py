"""Exercise the exact private ZIP with two browsers and a controlled room clock."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
from safestop_browser import exercise, verify
from trigger_upgrade import extract
from verify_web_package import DLL, environment, hashes, local_game


def rehearse(manifest, work):
    app = work/'game'
    pkg, expected = extract(manifest.resolve(), app)
    assert expected[DLL] == pkg['serverSha256']
    assert pkg['checkpoint'] == 'safestop'
    project = Path(__file__).resolve().parent/'SafestopChecks/SafestopChecks.csproj'
    checked = work/'bin'
    subprocess.run(['dotnet','build',str(project),'-c','Release','--artifacts-path',
                    str(work/'artifacts'),'-o',str(checked),'-p:GameDir='+str(app)], check=True)
    clock = work/'clock.json'
    subprocess.run(['dotnet',str(checked/'BotNavigationChecks.dll'),str(app),str(clock)], check=True)
    timing = json.loads(clock.read_bytes())
    assert timing['assembly'] == expected[DLL]
    with local_game(work, app, environment(work)) as connection, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
            controls = exercise(browser, 'http://127.0.0.1:'+str(connection.port),
                                work/'photos', 'after')
            verify(controls, True)
            controls['browser'] = browser.version
    # Images here are temporary. The paired before and after set lives in controls/.
    controls.pop('photos')
    assert hashes(app) == expected
    return dict(commit=pkg['commit'], archiveSha256=pkg['sha256'], clock=timing,
                client=sha256((app/'wwwroot/client.js').read_bytes()).hexdigest(),
                controls=controls, installationUnchanged=True)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    with TemporaryDirectory() as temp:
        result = rehearse(args.manifest, Path(temp).resolve())
    args.output.write_bytes((json.dumps(result, indent=2)+'\n').encode())
    print('Verified input deadlines and delayed controls against the extracted server.')
