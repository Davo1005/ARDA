"""Verify repeated-size, scoped and reload comparisons on the two local ARDA packages."""
from argparse import ArgumentParser
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import anchor_rollback
import beacon_rebuild
import bridle_worker
import crossfade_check as recent
import pivot_cache as cache
import pivot_reload as reloads
import pivot_scope as scope
import relaykeys_check as suite

ROOT=recent.ROOT.parent/'pivot'
REV='f020edaab717d668e23e51bcbe6d239480a1c8b8'
PREVIOUS='be63c05ce48871158ff3a31ee45ff0c4a5ed4a1a'
FILES=['assets/arda/devices/held-firearm.js','loadout-view.js']


def read(name):
    return suite.game.beacon.read(name,ROOT)


def previous(name):
    return suite.game.beacon.read(name,ROOT.parent/'crossfade')


def checked(folder,player):
    data=read(folder+'/summary')
    suite.shared.proof(data,player)
    assert data['serverSha256']==player['serverSha256']
    if 'worldRevision' in data:
        assert data['worldRevision']==player['worlds'][data.get('world','depot')]
    return data


def compare(player):
    results={}
    for stage,build in [('start',previous('player')),('end',player)]:
        for name,test in [('reload',reloads),('scope',scope),('cache',cache)]:
            folder=name+'-'+stage
            data=checked(folder,build)
            results[name,stage]=data
            summary=test.verify(data,ROOT/folder)
            if test is cache:
                summary=dict(peak=max(r['peak'] for r in data['cases']),
                             tests=sum(len(r['tests']) for r in data['cases']))
                assert summary['tests']==38
            print(folder,summary)
    for name in ('reload','scope','cache'):
        old,new=[results[name,stage] for stage in ('start','end')]
        assert old['chrome']==new['chrome']
        prop='cases' if name=='cache' else 'rows'
        for a,b in zip(old[prop],new[prop],strict=True):
            if name=='cache':
                assert a['mode']==b['mode'] and a['tests']==b['tests']
            elif name=='scope':
                assert all(a[k]==b[k] for k in ('team','skin','rotate','states','sound','cues'))
                assert [s.get('image') for s in a['edges']]==[s.get('image') for s in b['edges']]
            else:
                assert all(a[k]==b[k] for k in ('team','name','cues','wire'))
                assert {(r[1],r[2]) for r in a['hashes']}=={(r[1],r[2]) for r in b['hashes']}


def regressions(player):
    recent.ROOT=ROOT
    recent.previous=previous
    recent.foreground(player)
    for name,test in [('memory',recent.memory),('turn',recent.turn),('direct',recent.direct),('return',recent.rejoin)]:
        folder=name+'-end'
        data=checked(folder,player)
        old=previous(folder+'/summary')
        if name=='memory':
            test.verify(data,ROOT/folder,retain_active=True)
            assert all(19 in r['resident'] for r in data['rows'] if r['name'] in ('return','restore'))
        else:
            print(folder,test.verify(data,ROOT/folder))
        for a,b in zip(old['rows'],data['rows'],strict=True):
            if name=='memory':
                assert a['actual']==b['actual']
            elif name=='direct':
                assert a['surfaceSha256']==b['surfaceSha256']
            else:
                assert [r['actual'] for r in a['steps']]==[r['actual'] for r in b['steps']]
    for name in ('worker','fault'):
        data=read(name)
        suite.shared.proof(data,player)
        bridle_worker.verify(data,pendulum=name=='fault')


def run(port):
    game=suite.game
    shared=game.shared
    suite.ROOT=suite.combat.ROOT=shared.ROOT=game.ROOT=game.checks.ROOT=game.deck.ROOT=ROOT
    shared.REV=game.REV=game.checks.REV=REV
    suite.previous=suite.combat.previous=shared.previous=game.checks.previous=previous
    player,server=shared.release(port,predecessor=PREVIOUS,models=(),controls=FILES,expected_pins=64)
    pins=read('release')['changedFiles']
    old=previous('release')['changedFiles']
    assert not read('release')['serverChanges'] and set(pins)==set(old)
    assert sorted(k for k in pins if pins[k]!=old[k])==FILES
    compare(player)
    regressions(player)
    suite.shots(player)
    suite.combat.loadout(player)
    beacon_rebuild.verify(read('reproduced'),{'player':player,'internal-server':server})
    anchor_rollback.verify(read('recovery'),('crossfade','pivot'))
    for folder,name,package in [(ROOT/'baseline','crossfade',previous('internal-server')),
                                (ROOT,'pivot',server)]:
        game.ROOT=game.checks.ROOT=folder
        game.checks.REV=package['commit']
        game.check_rooms(package,checkpoint=name)
    game.check_game(player,server)
    baseline=suite.world_results(read('baseline/worlds'),previous('player'))
    assert baseline==suite.world_results(previous('worlds'),previous('player'))
    assert baseline==suite.world_results(read('worlds'),player)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
