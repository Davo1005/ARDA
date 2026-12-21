"""Check the Changeover player and private server, recovery and serial rendering trials."""
from argparse import ArgumentParser
from datetime import datetime
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anchor_rollback
import aperture_interrupt as interrupt
import aperture_scene as scene
import beacon_rebuild
import changeover_gaps as gaps
import changeover_pair as pair
import changeover_retry as retry
import changeover_tabs as tabs
import halfturn_check as half
import pivot_reload as reloads
import relaykeys_check as suite

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/changeover'
REV = 'c35b855981c6e0620e3309ce32505bf1408a6156'
PREVIOUS = '4cc7724643e1be29159765e32523b2bda6574c65'


def read(name, folder=ROOT):
    return suite.game.beacon.read(name,folder)


def previous(name):
    return read(name,ROOT.parent/'halfturn')


def checked(report, player):
    suite.shared.proof(report,player)
    assert report['serverSha256']==player['serverSha256']
    if 'worldRevision' in report:
        assert report['worldRevision']==player['worlds'][report['world']]


def serial():
    """Verify the actual run order and pair the same render conditions across ZIPs."""
    builds=[read('player',ROOT.parent/k) for k in pair.BUILDS]
    assert len({item['commit'] for item in builds})==2
    end=None
    browsers=set()
    measures={}
    for name,test in [('scene',scene),('reload',reloads),('interrupt',interrupt),('gaps',gaps)]:
        order=read(f'serial/{name}/order')
        sides=[[],[]]
        for i,(entry,side) in enumerate(zip(order,pair.ORDERS[name],strict=True)):
            assert entry['index']==i and entry['build']==pair.BUILDS[side]
            assert entry['commit']==builds[side]['commit']
            start,stop=[datetime.fromisoformat(entry[k]) for k in ('start','end')]
            assert start.utcoffset()==stop.utcoffset() and start.tzinfo and start<stop
            assert end is None or end<=start
            assert abs((stop-start).total_seconds()*1000-entry['durationMs'])<2000
            end=stop
            folder=ROOT/'serial'/name/str(i)
            data=read('summary',folder)
            checked(data,builds[side])
            assert data['chrome']==entry['chrome']
            browsers.add(data['chrome'])
            options={'warm_resident':bool(side)} if test is reloads else {}
            test.verify(data,folder,**options)
            sides[side].extend(data['rows'])
        left,right=sides
        for a,b in zip(left,right,strict=True):
            assert a['team']==b['team']
            if test is gaps:
                assert all(a[k]==b[k] for k in ('repeat','mode','reduced','initial','area','actual','display'))
            elif test is scene:
                assert all(a[k]==b[k] for k in ('renderer','images','ammo','sound','shots'))
            else:
                assert all(a[k]==b[k] for k in ('name','wire','cues'))
                if test is reloads:
                    assert {(s[1],s[2]) for s in a['hashes']}=={(s[1],s[2]) for s in b['hashes']}
                else:
                    assert {tuple(s) for s in a['hashes']}=={tuple(s) for s in b['hashes']}
        if test is reloads:
            for side,rows in enumerate(sides):
                first=[r['sizes'][1] for r in rows if r['name'].startswith('turn-')]
                assert len(first)==4
                measures[pair.BUILDS[side]]=dict(arenaUs=median(s[6] for s in first),
                                                 handUs=median(s[7]+s[8] for s in first))
        if test is scene:
            for mode in ('webgl','software'):
                measures[mode]=[scene.summarize([r for r in rows if r['renderer']==mode])['returns']
                                for rows in sides]
    assert len(browsers)==1
    print('Serial measurements',measures)


def accounts(player):
    for stage,build in [('start',previous('player')),('end',player)]:
        folder=ROOT/('retry-'+stage)
        report=read('summary',folder)
        checked(report,build)
        print(folder.name,retry.verify(report,folder))
        if stage=='end':
            longer=read('retry-outage/summary')
            checked(longer,build)
            print('retry-outage',retry.verify(longer,ROOT/'retry-outage',repeat=True))
        folder=ROOT/('tabs-'+stage)
        report=read('summary',folder)
        assert [v['commit'] for v in report['versions']]==[read('player',ROOT.parent/'pivot')['commit'],build['commit']]
        print(folder.name,tabs.verify(report,folder))


def run(port):
    game=suite.game
    shared=game.shared
    suite.ROOT=suite.combat.ROOT=shared.ROOT=game.ROOT=game.checks.ROOT=game.deck.ROOT=ROOT
    shared.REV=game.REV=game.checks.REV=REV
    suite.previous=suite.combat.previous=shared.previous=game.checks.previous=previous
    player,server=shared.release(port,predecessor=PREVIOUS,models=(),controls=('client.js',),expected_pins=67)
    pins=read('release')['changedFiles']
    earlier=previous('release')['changedFiles']
    assert pins.keys()==earlier.keys() and not read('release')['serverChanges']
    assert [k for k in pins if pins[k]!=earlier[k]]==['client.js']
    serial()
    accounts(player)
    half.ROOT=ROOT
    half.previous=previous
    half.regressions(player)
    for name,module in [('reload',reloads),('interrupt',interrupt)]:
        folder=ROOT/(name+'-end')
        report=read('summary',folder)
        checked(report,player)
        print(name,module.verify(report,folder,**({'warm_resident':True} if module is reloads else {})))
        for a,b in zip(previous(name+'-end/summary')['rows'],report['rows'],strict=True):
            assert all(a[k]==b[k] for k in ('name','wire','cues','team'))
    suite.shots(player)
    suite.combat.loadout(player)
    beacon_rebuild.verify(read('reproduced'),{'player':player,'internal-server':server})
    anchor_rollback.verify(read('recovery'),('halfturn','changeover'))
    game.check_rooms(server,checkpoint='changeover')
    game.check_game(player,server)
    assert suite.world_results(read('worlds'),player)==suite.world_results(previous('worlds'),previous('player'))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
