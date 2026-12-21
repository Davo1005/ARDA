"""Verify the Lens Return comparison, game packages and optional live loopback service."""
from argparse import ArgumentParser
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import anchor_rollback
import beacon_rebuild
import lensreturn_aim as keyboard
import lensreturn_blur as mouse
import lensreturn_touch as touch
import lensreturn_visual as visual
import relaykeys_check as suite

ROOT=suite.ROOT.parent/'lensreturn'
REV='d4ffac68db1a57b553e54b8e6e07f1fd4a3262d7'
PREVIOUS='c36863a85ed71c1e31875e04fa835dfc90d2ff0b'


def read(name):
    return suite.game.beacon.read(name,ROOT)


def previous(name):
    return suite.game.beacon.read(name,ROOT.parent/'relaykeys')


def sensitivity(player):
    for stage,build in [('start',previous('player')),('end',player)]:
        for name,module in [('aim',keyboard),('blur',mouse),('touch',touch),('visual',visual)]:
            folder=f'{name}-{stage}'
            sample=read(folder+'/summary')
            suite.shared.proof(sample,build)
            assert sample['serverSha256']==build['serverSha256']
            assert sample['worldRevision']==build['worlds']['depot']
            if module in (keyboard,mouse):
                assert sample['reference']==(stage=='start')
            print(folder,module.verify(sample,ROOT/folder))
    baseline=read('visual-start/summary')
    current=read('visual-end/summary')
    assert all(current[key]==baseline[key] for key in ('world','modules','modes','images'))
    for case in ('aim','touch'):
        before=read(case+'-start/summary')['rows']
        after=read(case+'-end/summary')['rows']
        for first,last in zip(before,after,strict=True):
            assert first['team']==last['team'] and first['delay']==last['delay']
            if case=='touch':
                for state,turn in first['turns'].items():
                    repeated=last['turns'][state]
                    assert repeated['dx']==turn['dx']
                    assert abs(repeated['yaw']-turn['yaw'])<.0002
            else:
                assert first['stages']==last['stages']
                assert first['commands']==last['commands']


def overlapping_buttons(player):
    for mode in ('webgl','software'):
        folder='view-'+mode
        data=read(folder+'/summary')
        suite.shared.proof(data,player)
        assert data['world']=='harbor' and not data['before'] and data['invalid']==0
        assert data['ammo']==[5,3] and data['frames']>0 and data['received']>0
        assert ['mouseup',2,1] in data['events'] and ['mousedown',2,3] in data['events']
        frames=data['samples']
        assert len(frames)==12 and frames['sprint']['sprint']
        assert frames['open']['peerZ']>frames['sprint']['peerZ'] and frames['sprint']['z']>frames['open']['z']
        assert frames['knife']['slot']==35 and frames['rifle']['slot']==19
        assert set(data['images'])=={k+'.webp' for k in frames}|{'comparison.webp'}
        for name,frame in frames.items():
            zoom=name in ('aim','shot','reverse','rightOnly','beforeSwap')
            assert frame['locked'] and frame['renderer']==mode and frame['reduced']==(mode=='software')
            assert frame['mag']==(3 if zoom else 1) and frame['draws']==int(not zoom)
            if name!='knife':
                assert frame['focal']==frames['open']['focal']*frame['mag']
        for name,digest in data['images'].items():
            suite.shared.picture(folder,name,digest)


def run(port):
    game=suite.game
    shared=game.shared
    suite.ROOT=suite.combat.ROOT=shared.ROOT=game.ROOT=game.checks.ROOT=game.deck.ROOT=ROOT
    shared.REV=game.REV=game.checks.REV=REV
    suite.previous=suite.combat.previous=shared.previous=game.checks.previous=previous
    player,server=shared.release(port,predecessor=PREVIOUS,models=(),controls=['client.js'],expected_pins=64)
    pins=read('release')['changedFiles']
    old=previous('release')['changedFiles']
    assert not read('release')['serverChanges'] and set(pins)==set(old)
    assert [k for k in pins if pins[k]!=old[k]]==['client.js']
    sensitivity(player)
    overlapping_buttons(player)
    for name in ('wheel-end','number-end'):
        data=read(name+'/summary')
        shared.proof(data,player)
        assert not data['reference'] and data['world']==player['worlds']['depot']
        if name=='wheel-end':
            assert data['serverSha256']==player['serverSha256']
            suite.wheel.verify(data,ROOT/name)
        else:
            suite.number.verify(data,ROOT/name,False)
    suite.shots(player)
    suite.combat.loadout(player)
    beacon_rebuild.verify(read('reproduced'),{'player':player,'internal-server':server})
    anchor_rollback.verify(read('recovery'),('relaykeys','lensreturn'))
    for folder,name,package in [(ROOT/'baseline','relaykeys',previous('internal-server')),
                                (ROOT,'lensreturn',server)]:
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
