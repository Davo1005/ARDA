"""Check both gun handling runs, all four seats and the two packaged builds."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gapreset_drive
import gapreset_fire
import gapreset_scope
import playagain_check as prior
import stillaim_gap
import stillaim_hold
import stillaim_tabs
import stillaim_touch

ROOT = prior.ROOT.parent / 'stillaim'
REV = '5be4d56632c1b0b0b23d94050a014db7efc31d13'
BASE = 'f5c791b7ba948ef34fee465ad445f4688ec47a87'
MODULES = ('client.js', 'loadout-hud.js')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def capture(folder, test, receipt, *, read=read, root=ROOT):
    data = read(folder + '/summary')
    assert data['commit'] == receipt['commit'] and data['archiveSha256'] == receipt['sha256']
    if test is not gapreset_fire:
        assert data['revision'] == receipt['worlds'][data['world']]
    for key in ('server', 'inventory'):
        field = key + 'Sha256'
        if test is stillaim_touch:
            assert data[key] == receipt[field]
        elif test is not gapreset_fire and (test is not gapreset_drive or key == 'server'):
            assert data[field] == receipt[field]
    result = test.verify(data, root / folder)
    print(folder, result)
    return data


def stage(name, receipt, pins, reference, *, read=read, root=ROOT):
    count = stillaim_hold.verify(read(name + '-hold'), receipt, reference)
    assert count == (4 if reference else 0)
    print(name, 'late scope and crouch activations', count)
    gap = capture('gap/' + name, stillaim_gap, receipt, read=read, root=root)
    assert gap['clientSha256'] == pins['client.js'] and gap['hudSha256'] == pins['loadout-hud.js']
    assert gap['reference'] is reference
    capture('tabs/' + name, stillaim_tabs, receipt, read=read, root=root)
    capture('touch/' + name, stillaim_touch, receipt, read=read, root=root)


def check(port=None):
    release, old = read('release'), prior.read('release')
    assert release['previousCommit'] == BASE and release['serverChanges'] == {}
    pins = release['changedFiles']
    assert pins.keys() == old['changedFiles'].keys() and len(pins) == 67
    assert {k for k in pins if pins[k] != old['changedFiles'][k]} == set(MODULES)
    player, internal = read('player'), read('internal-server')
    assert release['worlds'] == old['worlds'] == player['worlds']
    prior.client.check_client(port, release)
    stage('prior', prior.read('player'), old['changedFiles'], True)
    controls(player, pins, read=read, root=ROOT)
    prior.gameplay(player, internal, read=read, root=ROOT, previous=prior, revision=REV, modules=MODULES)
    print('Verified delayed weapon controls, scoped tab switches and both packages.')


def controls(player, pins, *, read, root):
    stage('current', player, pins, False, read=read, root=root)
    for name, test in [('drive', gapreset_drive), ('fire', gapreset_fire), ('scope', gapreset_scope)]:
        capture('reset/' + name, test, player, read=read, root=root)
    prior.browser('current', player, pins, False, read=read, root=root)
    print('Narrow touch retries', prior.playagain_retry.verify(read('retry'), player))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
