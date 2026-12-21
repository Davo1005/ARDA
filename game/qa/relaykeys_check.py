"""Check Relay Keys evidence and, optionally, the running loopback package."""
from argparse import ArgumentParser
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import anchor_rollback
import beacon_rebuild
import filament_input
import relaykeys_blur as blur
import relaykeys_number as number
import relaykeys_tab as tab
import relaykeys_wheel as wheel
import relaykeys_views as views
import triggerwindow_check as combat

game=combat.game
shared=combat.shared
ROOT=combat.ROOT.parent/'relaykeys'
REV='3472ff8c5161bb413c8e3e7748d8b04cecf97401'
PREVIOUS='6a3288e15dc9baa96e5ef2f45e187d6fd4f4d6f5'


def read(name):
    return game.beacon.read(name,ROOT)


def previous(name):
    return game.beacon.read(name,ROOT.parent/'triggerwindow')


def controls(player):
    for stage,build in [('start',previous('player')),('end',player)]:
        reference=stage=='start'
        for name,test in [('number',number),('wheel',wheel),('tab',tab),('blur',blur)]:
            folder=name+'-'+stage
            data=read(folder+'/summary')
            shared.proof(data,build)
            assert data.get('worldRevision',data['world'])==build['worlds']['depot']
            if name!='number':
                assert data['serverSha256']==build['serverSha256'] and data['loopbackOnly']
            if name=='wheel':
                assert data['reference'] is reference
            if name=='number':
                result=number.verify(data,ROOT/folder,reference)
            else:
                result=test.verify(data,ROOT/folder)
            print(folder,result)


def shots(player):
    combat.picker(read('picker-end/summary'),'picker-end',player,False)
    ready=read('ready/summary')
    shared.proof(ready,player)
    assert ready['worldRevision']==player['worlds'][ready['world']]
    assert ready['serverSha256']==player['serverSha256']
    print('ready',combat.room.verify(ready,ROOT/'ready'))
    combat.room.compare(previous('ready/summary'),ready)
    delayed=read('delayed/summary')
    assert all(delayed[k]==player[k] for k in ('commit','sha256','inventorySha256','serverSha256'))
    assert delayed['worldRevision']==player['worlds'][delayed['world']]
    combat.delay.verify(delayed,ROOT/'delayed')
    combat.delay.compare(previous('delayed/summary'),delayed)
    launch=read('launch/summary')
    shared.proof(launch,player)
    assert launch['server']==player['serverSha256'] and launch['mapRevision']==player['worlds']['gyumri']
    print('origins',combat.origin.verify(launch,ROOT/'launch'))
    old=previous('launch/summary')
    assert all(launch[key]==old[key] for key in ('modes','images','mapRevision'))
    modules=old['modules'].copy()
    pins=read('release')['changedFiles']
    for name in ('loadout-view.js','assets/arda/devices/held-firearm.js','arena.js','world-renderer.js'):
        if name in pins:
            modules[name]=pins[name]
    assert launch['modules']==modules
    for name in ('immediate','lag'):
        data=read(name+'/summary')
        shared.proof(data,player)
        assert data['serverSha256']==player['serverSha256'] and data['worldRevision']==player['worlds']['depot']
        print(name,combat.cancel.verify(data,ROOT/name))
    combat.cancel.compare(read('immediate/summary'),read('lag/summary'))
    running=read('filament_input/summary')
    shared.proof(running,player)
    assert running['worldRevision']==player['worlds']['depot']
    assert running['serverSha256']==player['serverSha256'] and not running['reference']
    print('running',filament_input.verify(running,ROOT/'filament_input'))
    for name,test,total in [('rack',combat.sable_check.verify_rack,4),
                            ('sable_switch',combat.sable_check.verify_switch,8),
                            ('hinge',combat.hinge_check.verify_taps,2),
                            ('pointer',combat.keyslot_check.verify_cancel,8)]:
        data=read(name+'/summary')
        shared.proof(data,player)
        if name=='sable_switch':
            assert not data['reference'] and data['world']=='harbor'
        test(data)
        combat.sable_check.images(data,name,total)


def world_results(report,build):
    assert report.pop('archive')==build['archive']
    result=report['result']
    assert result.pop('commit')==build['commit']
    assert result.pop('archive')==build['sha256']
    assert result.pop('server')==build['serverSha256']
    for trace in ('movement','pursuits'):
        assert re.fullmatch('[a-f0-9]{64}',result.pop(trace))
    assert result.pop('runtimeSeconds')['total']>0
    assert report['columns'][-1]=='meshBuildMs' and len(report['perWorld'])==24
    for row in report['perWorld']:
        assert row.pop()>=0
    return report


def run(port):
    combat.ROOT=shared.ROOT=game.ROOT=game.checks.ROOT=game.deck.ROOT=ROOT
    shared.REV=game.REV=game.checks.REV=REV
    combat.previous=shared.previous=game.checks.previous=previous
    player,server=shared.release(port,predecessor=PREVIOUS,models=(),controls=['loadout-hud.js'],expected_pins=64)
    pins=read('release')['changedFiles']
    old=previous('release')['changedFiles']
    assert not read('release')['serverChanges'] and set(pins)==set(old)
    assert [k for k in pins if pins[k]!=old[k]]==['loadout-hud.js']
    controls(player)
    first=read('arsenal/summary')
    shared.proof(first,player)
    assert first['serverSha256']==player['serverSha256'] and first['worldRevision']==player['worlds']['depot']
    print('desktop',views.verify(first,ROOT/'arsenal'))
    touch=read('equipment')
    for item,row in zip(first['rows'],touch['rows'],strict=True):
        assert all(item[k]==row[k] for k in ('team','slot','name'))
        assert item['start'][3]==row['loaded']
        assert item['actor']==[row['observed'][0],item['slot']-17,*row['observed'][1:]]
    shots(player)
    combat.loadout(player)
    beacon_rebuild.verify(read('reproduced'),{'player':player,'internal-server':server})
    anchor_rollback.verify(read('recovery'),('triggerwindow','relaykeys'))
    for folder,name,package in [(ROOT/'baseline','triggerwindow',previous('internal-server')),
                                (ROOT,'relaykeys',server)]:
        game.ROOT=game.checks.ROOT=folder
        game.checks.REV=package['commit']
        game.check_rooms(package,checkpoint=name)
    game.check_game(player,server)
    baseline=world_results(read('baseline/worlds'),previous('player'))
    assert baseline==world_results(previous('worlds'),previous('player'))
    assert baseline==world_results(read('worlds'),player)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
