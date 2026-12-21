"""Check Selvedge against Filament and optionally the live loopback game."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import anchor_rollback
import beacon_rebuild
import bridle_check as game
import escapement_palette as palette
import escapement_swap as swaps
import selvedge_edges as edges
import selvedge_pose as pistol
import selvedge_room as sprint
import selvedge_film as film
import selvedge_transitions as transitions
import filament_input as inputs
import filament_pose as pose
import pendulum_room as room

shared=game.shared
BUILD=game.ROOT.parent/'selvedge'
ROOT=BUILD/'sidearms'
REV='3cf1d6c85b820766c80926b10e90af75eefb2168'
PREVIOUS='04519d6e0d6aa3581b6ee6a0228b3a085e3f2b07'
FILES=['long-emitter-view.js']


def read(name):
    return game.beacon.read(name,BUILD if name in ('release','player','internal-server','media') else ROOT)


def previous(name):
    return game.beacon.read(name,BUILD.parent/'filament')


def replay(tag,frames):
    data=read('film-'+tag+'/summary')
    folder='film-'+tag
    assert data['worldRevision']==frames['mapRevision']
    assert data['steps']==film.STEPS and len(data['sheets'])==4
    shared.picture(folder,'scene.webp',data['scene'])
    count=total=0
    margins=[]
    for team in ('cyan','amber'):
        for slot in (18,31):
            name=f'{team}-{slot}.webp'
            sheet=data['sheets'][name]
            shared.picture(folder,name,sheet['digest'])
            for r,size in zip(sheet['rows'],film.SIZES,strict=True):
                w,h=size
                assert w==r['w'] and h==r['h']
                assert len(r['offsets'])==len(r['rotations'])==65
                assert r['rotations'][0]==0 and r['rotations'][-1]==-135
                assert r['rotations'][28]==min(r['rotations'])==(-425 if tag=='before' else -380)
                for margin,cuts in r['offsets']:
                    assert cuts>=0 and bool(cuts)==(margin < -2000)
                    margins.append(margin)
                    count+=int(cuts>0)
                    total+=cuts
                if w==960:
                    assert len(r['hashes'])==65
                    for digest in r['hashes']:
                        assert len(bytes.fromhex(digest))==32
                else:
                    assert not r['hashes']
                if w in (960,640):
                    sample,=[x for x in frames['records'] if (x['slot'],x['team'],x['w'])==(slot,team,w)]
                    for key,pose_data in sample['poses'].items():
                        if key.isdigit():
                            i=film.STEPS.index(int(key))
                            assert r['offsets'][i][1]==pose_data['cuts']
                            if w==960:
                                assert r['hashes'][i]==pose_data['rgba']
    assert len(margins)==1560
    assert (count,total,min(margins))==((248,2256,-11325) if tag=='before' else (0,0,3345))
    return data


def artwork(player):
    old=previous('player')
    for tag,build,pins in [('before',old,previous('release')),('after',player,read('release'))]:
        folder='edges-before' if tag=='before' else 'edges'
        frames=read(folder+'/summary')
        shared.proof(frames,build)
        assert frames['server']==build['serverSha256'] and frames['mapRevision']==build['worlds']['gyumri']
        assert frames['modules']['arena.js']==previous('edges/summary')['modules']['arena.js']
        for key,digest in frames['modules'].items():
            if key!='arena.js':
                assert pins['changedFiles'][key]==digest
        edges.verify_images(frames,ROOT/folder)
        edges.verify(frames,read('edges-before/summary') if tag=='after' else None)
        pose_data=read('pose-'+tag+'/summary')
        shared.proof(pose_data,build)
        pistol.verify(pose_data,read('pose-before/summary') if tag=='after' else None)
        pistol.sheets(pose_data,ROOT/('pose-'+tag))
        recorded=replay(tag,frames)
        shared.proof(recorded,build)
        data=read('room-'+tag+'/summary')
        shared.proof(data,build)
        assert data['serverSha256']==build['serverSha256']
        assert data['worldRevision']==build['worlds'][data['world']]
        print(tag,sprint.verify(data,ROOT/('room-'+tag)))
    sprint.compare(read('room-before/summary'),read('room-after/summary'))
    first=read('film-before/summary')
    assert recorded['scene']==first['scene']
    for key,sheet in recorded['sheets'].items():
        a=first['sheets'][key]['rows'][0]['hashes']
        b=sheet['rows'][0]['hashes']
        assert [i for i,pair in enumerate(zip(a,b,strict=True)) if pair[0]==pair[1]]==[0,64]
    print('Verified moving pistols, 1,068 poses, 1,560 walk/sprint samples and 1,560 measurements on six displays.')


def split_controls(player):
    for key,prior in [('layers','layers-after'),('composites','grain-after/summary'),('worker','worker'),('fault','fault')]:
        data=read(key)
        shared.proof(data,player)
        assert data==dict(previous(prior),commit=REV,archiveSha256=player['sha256'])
        if key in ('fault','worker'):
            game.bridle_worker.verify(data,pendulum=key=='fault')
    active=read('splits/summary')
    shared.proof(active,player)
    pose.verify(active)
    for group,old in zip(active['groups'],previous('pose-after/summary')['groups'],strict=True):
        assert group==dict(old,timingsUs=group['timingsUs'])
        if group['scale']==720:
            shared.picture('splits',group['team']+'.webp',group['sheet'])
    movement=read('moving/summary')
    shared.proof(movement,player)
    assert movement['worldRevision']==player['worlds'][movement['world']]
    assert movement['serverSha256']==player['serverSha256']
    print('Moving fire',inputs.verify(movement,ROOT/'moving'))


def loadout(player):
    server=player['serverSha256']
    studio=read('release')['changedFiles']['assets/arda/devices/studio.js']
    for key in ('entry','race','motion','cover'):
        assert read(key)==dict(previous(key),server=server),key
    skins=read('skins')
    assert skins==dict(previous('skins'),server=server,studio=studio)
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
    assert read('finishes')==previous('finishes')
    assert read('cache')==dict(previous('cache'),server=server)
    active=read('swap-after/summary')
    shared.proof(active,player)
    swaps.verify(active,ROOT/'swap-after')
    for row,orig in zip(active['rows'],previous('swap-after/summary')['rows'],strict=True):
        assert all(row[k]==orig[k] for k in ('team','slot','scale','skin','origin','actor','observer','surfaceSha256'))
    print('21 slots, 210 finishes, four cache paths and eight live switches.')


def pairs(player):
    for folder,check in [('pendulum-room',room.verify),('compact-reload',game.bridle_room.verify)]:
        data=read(folder+'/summary')
        shared.proof(data,player)
        assert data['serverSha256']==player['serverSha256']
        assert data['worldRevision']==player['worlds'][data['world']]
        print(folder,check(data,ROOT/folder))
    for a,b in zip(previous('room-after/summary')['rows'],read('pendulum-room/summary')['rows'],strict=True):
        for role in ('actor','observer'):
            for key in ('wire','cues'):
                assert a[role][key]==b[role][key]


def check_transitions(player):
    profiles=transitions.filament_edges.PROFILES
    for tag,build in [('before',previous('player')),('after',player)]:
        data=read('transitions-'+tag)
        shared.proof(data,build)
        expected={(slot,team,w,path) for slot in range(18,35) for team in ('cyan','amber')
                  for w,h in transitions.SIZES for path in transitions.PATHS}
        totals={key:0 for key in transitions.PATHS}
        samples=0
        for r in data['records']:
            slot=r['slot']
            expected.remove((slot,r['team'],r['w'],r['path']))
            duration=profiles[slot-18][1]
            assert r['samples']==(duration+19)//20
            assert (0<r['split']<r['samples'])==(slot in transitions.filament_edges.SPLIT)
            samples+=r['samples']
            for ms,depth in r['hits']:
                assert slot in (18,31) and ms%20==0 and 0<=ms<duration and depth>=2000
                totals[r['path']]+=1
        assert not expected and samples==19206
        if tag=='before':
            assert totals==dict(jump=52,brace=0,sprint=74)
        else:
            assert sum(totals.values())==0
    print('19,206 reload samples across sprint, crouch and landing transitions.')


def run(port):
    shared.ROOT=game.ROOT=game.checks.ROOT=game.deck.ROOT=ROOT
    shared.REV=game.REV=game.checks.REV=REV
    shared.previous=previous
    game.checks.previous=previous
    shared.ROOT=BUILD
    player,server=shared.release(port,predecessor=PREVIOUS,models=(),controls=FILES,expected_pins=64)
    shared.ROOT=ROOT
    pins=read('release')['changedFiles']
    old=previous('release')['changedFiles']
    assert not read('release')['serverChanges'] and set(pins)==set(old)
    assert {k for k in pins if pins[k]!=old[k]}==set(FILES)
    artwork(player)
    split_controls(player)
    check_transitions(player)
    loadout(player)
    pairs(player)
    beacon_rebuild.verify(read('reproduced'),{'player':player,'internal-server':server})
    anchor_rollback.verify(read('recovery'),('filament','selvedge'))
    game.check_rooms(server,checkpoint='selvedge')
    game.check_game(player,server)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
