"""Verify the room handshake, timeouts, late map replies and both Switchyard packages."""
from argparse import ArgumentParser
from hashlib import sha256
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
import respite_scope as scope
import switchyard_arena as arena
import switchyard_close as close
import switchyard_pending as pending
import switchyard_welcome as welcome

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/switchyard'
REV = '728fa6ade1466f3ce489aefe028107776e3a9daa'
PREVIOUS = 'e03cfe5d5afdf7120e5176542d838f36b63e3a85'
FILES = ('client.js',)


def read(name, folder=ROOT):
    return suite.game.beacon.read(name,folder)


def previous(name):
    return read(name,ROOT.parent/'respite')


def checked(report, player):
    suite.shared.proof(report,player)
    assert report['serverSha256']==player['serverSha256']
    if 'worldRevision' in report:
        assert report['worldRevision']==player['worlds'][report['world']]


def returns(player):
    browsers=set()
    old=previous('player')
    assert old['serverSha256']!=player['serverSha256']
    for stage,build in [('start',old),('end',player)]:
        for name,module in [('welcome',welcome),('arena',arena),('pending',pending),('close',close)]:
            folder=ROOT/f'{name}-{stage}'
            report=read('summary',folder)
            if module is arena:
                suite.shared.proof(report,build)
                assert report['revisions']=={k:build['worlds'][k] for k in ('depot','yerevan','cape-town')}
            else:
                checked(report,build)
            browsers.add(report['chrome'])
            print(folder.name,module.verify(report,folder))
    for name,module in [('cancel-end',cancel),('aim-return',scope),('outage',retry)]:
        folder=ROOT/name
        report=read('summary',folder)
        checked(report,player)
        browsers.add(report['chrome'])
        options={'repeat':True} if module is retry else {}
        print(name,module.verify(report,folder,**options))
    assert len(browsers)==1


def run(port):
    game=suite.game
    shared=game.shared
    suite.ROOT=suite.combat.ROOT=shared.ROOT=game.ROOT=game.checks.ROOT=game.deck.ROOT=ROOT
    shared.REV=game.REV=game.checks.REV=REV
    suite.previous=suite.combat.previous=shared.previous=game.checks.previous=previous
    player,server=shared.release(port,predecessor=PREVIOUS,models=(),controls=FILES,expected_pins=67)
    pins=read('release')['changedFiles']
    earlier=previous('release')['changedFiles']
    assert pins.keys()==earlier.keys()
    source=game.checks.WEB.parent/'GameConnection.cs'
    assert read('release')['serverChanges']=={'GameConnection.cs':sha256(source.read_bytes()).hexdigest()}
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
    anchor_rollback.verify(read('recovery'),('respite','switchyard'))
    game.check_rooms(server,checkpoint='switchyard')
    game.check_game(player,server)
    assert suite.world_results(read('worlds'),player)==suite.world_results(previous('worlds'),previous('player'))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    run(args.port)
