"""Check both Respite packages, room cancellation, expiry and 320 px touch sign-in."""
from argparse import ArgumentParser
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import anchor_rollback
import aperture_interrupt as interrupt
import beacon_rebuild
import changeover_retry as retry
import halfturn_check as half
import pivot_reload as reloads
import relaykeys_check as suite
import respite_cancel as cancel
import respite_expiry as expiry
import respite_narrow as narrow
import respite_scope as scope

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/respite'
REV = '8ba28d5f7e315491696dc7d1b95eabc815d40b42'
PREVIOUS = '90f14a757bdbc29204d023dfda2e7bcec43e5325'
FILES = ('client.js','game-reconnect.js','yard.css')


def read(name, folder=ROOT):
    return suite.game.beacon.read(name,folder)


def previous(name):
    return read(name,ROOT.parent/'changeover')


def checked(report, player):
    suite.shared.proof(report,player)
    assert report['serverSha256']==player['serverSha256']
    if 'worldRevision' in report:
        assert report['worldRevision']==player['worlds'][report['world']]


def returns(player):
    browsers=set()
    for stage,build in [('start',previous('player')),('end',player)]:
        for name,module in [('cancel',cancel),('expiry',expiry),('narrow',narrow)]:
            folder=ROOT/f'{name}-{stage}'
            report=read('summary',folder)
            if module is narrow:
                suite.shared.proof(report,build)
                assert report['worldRevision']==build['worlds'][report['world']]
                blocked=report['rows'][0]
                assert blocked['manual'] and blocked['intro'] and not blocked['draft']
            else:
                checked(report,build)
            browsers.add(report['chrome'])
            print(folder.name,module.verify(report,folder))
    assert len(browsers)==1
    report=read('aim-return/summary')
    checked(report,player)
    print('aim-return',scope.verify(report,ROOT/'aim-return'))
    report=read('outage/summary')
    checked(report,player)
    print('outage',retry.verify(report,ROOT/'outage',repeat=True))


def run(port):
    game=suite.game
    shared=game.shared
    suite.ROOT=suite.combat.ROOT=shared.ROOT=game.ROOT=game.checks.ROOT=game.deck.ROOT=ROOT
    shared.REV=game.REV=game.checks.REV=REV
    suite.previous=suite.combat.previous=shared.previous=game.checks.previous=previous
    player,server=shared.release(port,predecessor=PREVIOUS,models=(),controls=FILES,expected_pins=67)
    pins=read('release')['changedFiles']
    earlier=previous('release')['changedFiles']
    assert pins.keys()==earlier.keys() and not read('release')['serverChanges']
    assert sorted(k for k in pins if pins[k]!=earlier[k])==list(FILES)
    returns(player)
    half.ROOT=ROOT
    half.previous=previous
    half.regressions(player)
    for name,module in [('reload',reloads),('interrupt',interrupt)]:
        folder=ROOT/(name+'-end')
        report=read('summary',folder)
        checked(report,player)
        options={'warm_resident':True} if module is reloads else {}
        print(name,module.verify(report,folder,**options))
        for a,b in zip(previous(name+'-end/summary')['rows'],report['rows'],strict=True):
            assert all(a[k]==b[k] for k in ('name','wire','cues','team'))
    suite.shots(player)
    suite.combat.loadout(player)
    beacon_rebuild.verify(read('reproduced'),{'player':player,'internal-server':server})
    anchor_rollback.verify(read('recovery'),('changeover','respite'))
    game.check_rooms(server,checkpoint='respite')
    game.check_game(player,server)
    assert suite.world_results(read('worlds'),player)==suite.world_results(previous('worlds'),previous('player'))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    run(args.port)
