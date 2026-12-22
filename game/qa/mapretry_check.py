"""Verify map retry with Enter, tab reloads, gameplay and package receipts."""
from argparse import ArgumentParser
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import anchor_rollback
import beacon_rebuild
import changeover_retry as retry
import mapretry_fetch as fetch
import mapretry_hidden as hidden
import mapretry_keys as keys
import relaykeys_check as suite
import respite_cancel as cancel
import respite_scope as scope
import switchyard_arena as arena
import switchyard_pending as pending
import switchyard_welcome as welcome
import triggerwindow_origin as origin
import triggerwindow_room as ready

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/mapretry'
REV='fefb406afd9c8c851a7f50d53cf88542a7260e94'
PREVIOUS='a5e03c803960a93a62431fc88a8593e74c1a2197'
BASELINE='728fa6ade1466f3ce489aefe028107776e3a9daa'


def read(name,folder=ROOT):
    return suite.game.beacon.read(name,folder)


def previous(name):
    return read(name,ROOT.parent/'switchyard')


def match(report,player):
    suite.shared.proof(report,player)
    for field in ('server','serverSha256'):
        if field in report:
            assert report[field]==player['serverSha256']
    for field in ('revision','worldRevision'):
        if field in report:
            assert report[field]==player['worlds'][report['world']]


def check_recovery(player):
    old=previous('player')
    assert old['commit']==BASELINE
    browsers=set()
    for stage,build in [('start',old),('end',player)]:
        for name,module in [('keys',keys),('fetch',fetch),('hidden',hidden)]:
            folder=ROOT/f'{name}-{stage}'
            report=read('summary',folder)
            match(report,build)
            browsers.add(report['chrome'])
            print(folder.name,module.verify(report,folder))
    for name,module in [('welcome-end',welcome),('pending-end',pending),('arena-end',arena),
                        ('cancel-end',cancel),('aim-return',scope),('outage',retry),
                        ('launch',origin),('ready',ready)]:
        folder=ROOT/name
        report=read('summary',folder)
        match(report,player)
        browsers.add(report['chrome'])
        if module is arena:
            assert report['revisions']=={key:player['worlds'][key] for key in ('depot','yerevan','cape-town')}
        elif module is origin:
            assert report['mapRevision'] in player['worlds'].values()
            assert report['modules']==previous('launch/summary')['modules']
        options={'repeat':True} if module is retry else {}
        print(name,module.verify(report,folder,**options))
    assert len(browsers)==1


def check_exit(player):
    # While Leave is in flight the trigger is still held. Preserve this
    # outlier alongside the standard run checked by shared.movement().
    report=read('after/fire-concurrent')
    match(report,player)
    assert not report['reference'] and not report['errors']
    assert len(report['rows'])==8
    for r in report['rows']:
        assert not r['pressed'] and r['whileHeld']==len(r['commands'])
        assert all(cmd['held'] for cmd in r['commands'])
        assert r['loaded']-r['loadedAfter']==r['pulseAfter']-r['pulse']==r['accepted']
        if r['action']=='exit':
            assert r['phase']=='waiting' and r['commandsAtExit']==len(r['commands'])
            assert 2<=r['accepted']<=r['commandsAtExit']
        else:
            assert r['phase']=='playing' and r['peerPulse']==r['pulseAfter']
            assert r['accepted']==len(r['commands'])
    exit_row=report['rows'][-1]
    assert exit_row['action']=='exit'
    print('Concurrent Leave sample, commands by exit and shots accepted',
          exit_row['commandsAtExit'],exit_row['accepted'])


def run(port):
    game=suite.game
    shared=game.shared
    shared.ROOT=game.ROOT=game.checks.ROOT=game.deck.ROOT=ROOT
    shared.REV=game.REV=game.checks.REV=REV
    shared.previous=game.checks.previous=previous
    player,server=shared.release(port,predecessor=PREVIOUS,models=(),controls=['client.js'],expected_pins=67)
    release=read('release')
    pins=release['changedFiles']
    old=previous('release')['changedFiles']
    assert not release['serverChanges'] and pins.keys()==old.keys()
    assert [k for k in pins if pins[k]!=old[k]]==['client.js']
    check_recovery(player)
    for name in ['motion','cover']:
        report,prior=read(name),previous(name)
        assert report.pop('server')==player['serverSha256']
        assert prior.pop('server')==previous('player')['serverSha256']
        assert report==prior
    beacon_rebuild.verify(read('reproduced'),{'player':player,'internal-server':server})
    anchor_rollback.verify(read('recovery'),('switchyard','mapretry'))
    assert read('rooms')['commit']==server['commit'] and read('rooms')['sha256']==server['sha256']
    game.check_rooms(server,checkpoint='mapretry')
    game.check_game(player,server)
    check_exit(player)
    assert suite.world_results(read('worlds'),player)==suite.world_results(previous('worlds'),previous('player'))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    run(args.port)
