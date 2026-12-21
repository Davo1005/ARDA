"""Validate the Trigger Window reports and optionally both game code and a running build."""
from argparse import ArgumentParser
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import anchor_rollback
import beacon_rebuild
import bridle_check as game
import escapement_palette as palette
import escapement_swap as swaps
import hinge_check
import keyslot_check
import sable_check
import triggerwindow_cancel as cancel
import triggerwindow_delay as delay
import triggerwindow_origin as origin
import triggerwindow_room as room

shared=game.shared
ROOT=game.ROOT.parent/'triggerwindow'
REV='8cd93d88064bd915e7d960902a0b74c2e4fdeecd'
PREVIOUS='d639582dd0264038cef405dc23055a5887839895'
FILES=['loadout-hud.js']


def read(name):
    return game.beacon.read(name,ROOT)


def previous(name):
    folder=ROOT.parent/'selvedge'
    if name not in ('player','internal-server','media','release'):
        folder=folder/'sidearms'
    return game.beacon.read(name,folder)


def picker(data,folder,build,reference):
    shared.proof(data,build)
    assert data['reference']==reference and data['world']==build['worlds']['depot']
    rows=data['rows']
    assert [(r['team'],r['delay']) for r in rows]==[(t,d) for d in (0,160) for t in ('cyan','amber')]
    for row in rows:
        assert row['loaded']==8 and row['open'] is not reference
        assert row['picture']==f"{row['team']}-{row['delay']}.png"
        shared.picture(folder,row['picture'],row['sha256'])
        if row['delay']:
            assert row['lag']>=158 and row['peak']>=318
        else:
            assert row['lag']==row['peak']==0
        start,*rest=row['events']
        assert start[0]==35 and start[-2:]==[True,True]
        if reference:
            stop,=rest
            assert stop[0]==35 and stop[-2:]==[False,False]
            assert abs(stop[1]-start[1])>1
        else:
            assert not rest
        points=row['positions']
        assert all(r[1]==35 for r in points)
        assert all(a[0]<=b[0] for a,b in zip(points,points[1:]))
        assert abs(points[-1][2]-start[1])>1
        assert points[-1][-2:]==[row['open']]*2


def combat(player):
    old=previous('player')
    for reference,build,folder,matched,lag,render in [
            (True,old,'picker-start','room','delay','origin'),
            (False,player,'picker-end','ready','delayed','launch')]:
        picker(read(folder+'/summary'),folder,build,reference)
        paired=read(matched+'/summary')
        shared.proof(paired,build)
        assert paired['worldRevision']==build['worlds'][paired['world']]
        assert paired['serverSha256']==build['serverSha256']
        print(matched,room.verify(paired,ROOT/matched))
        network=read(lag+'/summary')
        assert network['commit']==build['commit'] and network['sha256']==build['sha256']
        assert network['inventorySha256']==build['inventorySha256']
        assert network['serverSha256']==build['serverSha256']
        assert network['worldRevision']==build['worlds'][network['world']]
        delay.verify(network,ROOT/lag)
        view=read(render+'/summary')
        shared.proof(view,build)
        assert view['server']==build['serverSha256'] and view['mapRevision']==build['worlds']['gyumri']
        print(render,origin.verify(view,ROOT/render))
    assert all(view[key]==read('origin/summary')[key] for key in ('modes','images','modules','mapRevision'))
    room.compare(read('room/summary'),paired)
    delay.compare(read('delay/summary'),network)
    for name in ('immediate','lag'):
        data=read(name+'/summary')
        shared.proof(data,player)
        assert data['serverSha256']==player['serverSha256'] and data['worldRevision']==player['worlds']['depot']
        print(name,cancel.verify(data,ROOT/name))
    cancel.compare(read('immediate/summary'),read('lag/summary'))
    for key,verify,total in [('rack',sable_check.verify_rack,4),('hinge',hinge_check.verify_taps,2),
                             ('pointer',keyslot_check.verify_cancel,8)]:
        data=read(key+'/summary')
        shared.proof(data,player)
        verify(data)
        sable_check.images(data,key,total)


def loadout(player):
    server=player['serverSha256']
    studio=read('release')['changedFiles']['assets/arda/devices/studio.js']
    client=read('release')['changedFiles']['loadout-view.js']
    assert read('motion')==dict(previous('motion'),server=server,client=client)
    for key in ('entry','cover'):
        assert read(key)==dict(previous(key),server=server),key
    skins=read('skins')
    assert skins==dict(previous('skins'),server=server,studio=studio,client=client)
    assert len(skins['finishes'])==210
    palette.verify(read('palette'),skins)
    for key in ('matrix','preload'):
        data=read(key)
        assert data['server']==server and data['studio']==studio
        assert data['client']==skins['client'] and len(data['cases'])==8
        for a,b in zip(previous(key)['cases'],data['cases'],strict=True):
            assert len(b['rows'])==21
            assert all(a[k]==b[k] for k in ('width','height','team','painted','scale'))
            if key=='preload':
                assert 0<=b['preload']['scheduleMs']<=b['preload']['completedMs']
            for x,y in zip(a['rows'],b['rows'],strict=True):
                assert all(x[k]==y[k] for k in ('slot','id','draw','idle'))
    active=read('swap-after/summary')
    shared.proof(active,player)
    swaps.verify(active,ROOT/'swap-after')
    for row,orig in zip(active['rows'],previous('swap-after/summary')['rows'],strict=True):
        assert all(row[k]==orig[k] for k in ('team','slot','scale','skin','origin','actor','observer','surfaceSha256'))
    print('21 slots, 210 finishes, four cache paths and eight live switches.')


def run(port):
    shared.ROOT=game.ROOT=game.checks.ROOT=game.deck.ROOT=ROOT
    shared.REV=game.REV=game.checks.REV=REV
    shared.previous=game.checks.previous=previous
    player,server=shared.release(port,predecessor=PREVIOUS,models=(),controls=FILES,expected_pins=64)
    pins=read('release')['changedFiles']
    old=previous('release')['changedFiles']
    assert not read('release')['serverChanges'] and set(pins)==set(old)
    assert {k for k in pins if pins[k]!=old[k]}==set(FILES)
    combat(player)
    loadout(player)
    beacon_rebuild.verify(read('reproduced'),{'player':player,'internal-server':server})
    anchor_rollback.verify(read('recovery'),('selvedge','triggerwindow'))
    game.ROOT=game.checks.ROOT=ROOT/'baseline'
    game.checks.REV=previous('player')['commit']
    game.check_rooms(previous('internal-server'),checkpoint='selvedge')
    game.ROOT=game.checks.ROOT=ROOT
    game.checks.REV=REV
    game.check_rooms(server,checkpoint='triggerwindow')
    game.check_game(player,server)
    for name in ('worlds','baseline/worlds'):
        world=read(name)
        assert world['result']['commit']==(REV if name=='worlds' else previous('player')['commit'])
        assert world['result']['archive']==(player if name=='worlds' else previous('player'))['sha256']
        base=previous('worlds')
        for trace in ('movement','pursuits'):
            assert re.fullmatch('[a-f0-9]{64}',world['result'][trace])
        assert world['columns'][-1]=='meshBuildMs'
        assert [row[:-1] for row in world['perWorld']]==[row[:-1] for row in base['perWorld']]
        assert all(row[-1]>=0 for row in world['perWorld'])
        for k in ('paces','spawnJumps','starts','ramps','races','botVisits','routes','contacts'):
            assert world['result'][k]==base['result'][k],k
        for k in ('movingSight','coverChecks','wallContactsOnFixedVisits','pursuitContacts'):
            assert world[k]==base[k]


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
