"""Verify the Crossfade comparison, game packages and optional live loopback service."""
from argparse import ArgumentParser
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import anchor_rollback
import beacon_rebuild
import coldframe_check as cold
import crossfade_direct as direct
import crossfade_turn as turn
import crossfade_memory as memory
import crossfade_rejoin as rejoin
import coldframe_first as first
import coldframe_edges as edges
import coldframe_ladder as ladder
import coldframe_respawn as respawn
import escapement_swap as swaps
import relaykeys_check as suite

ROOT=suite.ROOT.parent/'crossfade'
REV='dbd8768a3e7d4a1a680c10c1d3c8505e48d2c002'
PREVIOUS='e4af1c92d78b8d1327c3f55a5af9936b2f2ba356'


def read(name):
    return suite.game.beacon.read(name,ROOT)


def previous(name):
    return suite.game.beacon.read(name,ROOT.parent/'coldframe')


FILES=['client.js','loadout-view.js']


def report(name,player):
    data=read(name+'/summary')
    suite.shared.proof(data,player)
    assert data['serverSha256']==player['serverSha256']
    if 'worldRevision' in data:
        assert data['worldRevision']==player['worlds'][data.get('world','depot')]
    return data


def compare(player):
    runs={}
    for stage,build in [('start',previous('player')),('end',player)]:
        samples=runs[stage]={}
        for name,test in [('turn',turn),('direct',direct),('memory',memory),('return',rejoin)]:
            folder=name+'-'+stage
            data=samples[name]=report(folder,build)
            stats=test.verify(data,ROOT/folder)
            if test is memory:
                assert data['priorityHook']==data['resizeHook']==(stage=='end')
                hits=sum(len(r['hits']) for r in data['rows'] if r['name'] in ('narrow','return','rotate','restore'))
                assert hits==(5 if stage=='start' else 72)
                stats=dict(resizeHits=hits,peakBytes=data['peak'],evictions=len(data['catalog'])-data['limit'])
            if test is turn:
                assert (stats['staleJobs']>0)==(stage=='start')
                assert stats['prepared']==(0 if stage=='start' else 2)
            print(folder,stats)
    for name in runs['start']:
        before,after=[runs[t][name] for t in ('start','end')]
        assert before['chrome']==after['chrome']
        for a,b in zip(before['rows'],after['rows'],strict=True):
            if name=='memory':
                assert (a['name'],a['actual'])==(b['name'],b['actual'])
            elif name=='turn':
                assert a['team']==b['team']
                assert [r['actual'] for r in a['steps']]==[r['actual'] for r in b['steps']]
            elif name=='direct':
                assert a['surfaceSha256']==b['surfaceSha256']
            else:
                assert all(a[k]==b[k] for k in ('slot','team','phase','sound','before','shot','final'))
                assert [x['actual'] for x in a['steps']]==[x['actual'] for x in b['steps']]


def foreground(player):
    for folder,module in [('first-end',first),('edges-end',edges),('ladder-end',ladder),('respawn',respawn)]:
        data=report(folder,player)
        stats=module.verify(data,ROOT/folder)
        if stats:
            print(folder,stats)
        old=previous(folder+'/summary')
        if module in (first,edges):
            assert data['images']==old['images']
        if module is first:
            for a,b in zip(old['rows'],data['rows'],strict=True):
                for x,y in zip(a['frames'],b['frames'],strict=True):
                    assert x==dict(y,micros=x['micros'])
        if module is edges:
            assert data['frames']==old['frames']
    active=report('swap-end',player)
    swaps.verify(active,ROOT/'swap-end',swaps.REMAINING)
    for new,old in zip(active['rows'],previous('swap-end/summary')['rows'],strict=True):
        assert all(new[k]==old[k] for k in ('team','slot','scale','skin','origin','actor','observer','surfaceSha256'))
    assert read('cache')==dict(previous('cache'),server=player['serverSha256'])
    cold.cache(read('cache'),player['serverSha256'],cold.CORE+cold.EXTRA)
    for a,b in zip(previous('preload')['cases'],read('preload')['cases'],strict=True):
        assert a['preload']['requests']==b['preload']['requests']==cold.CORE+cold.EXTRA
        assert a['preload']['rgbaBytes']==b['preload']['rgbaBytes']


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
    foreground(player)
    compare(player)
    suite.shots(player)
    suite.combat.loadout(player)
    beacon_rebuild.verify(read('reproduced'),{'player':player,'internal-server':server})
    anchor_rollback.verify(read('recovery'),('coldframe','crossfade'))
    for folder,name,package in [(ROOT/'baseline','coldframe',previous('internal-server')),
                                (ROOT,'crossfade',server)]:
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
