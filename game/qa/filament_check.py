"""Check Filament against Pendulum and optionally the live loopback game."""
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
import filament_edges as edges
import filament_input as inputs
import filament_pose as pose
import pendulum_room as room

shared=game.shared
ROOT=game.ROOT.parent/'filament'
REV='0922bdae7987442c4b7b20e9e2531f8862c0a0f9'
PREVIOUS='5657dc66de98ed77912ff3d09f2a5a3d93b1cfc6'
FILES=[
    "assets/arda/devices/firearm-studio.js",
    "assets/arda/devices/studio.js"
]
GUNS={19:'m4a4',24:'mp5-sd',25:'tec-9',26:'ump-45',30:'galil-ar',33:'ak-47'}


def read(name):
    return game.beacon.read(name,ROOT)


def previous(name):
    return game.beacon.read(name,ROOT.parent/'pendulum')


def combinations():
    return {(slot,team,scale) for slot in GUNS for team in ('cyan','amber') for scale in (512,720)}


def expected_return(name):
    data=previous(name)
    if name=='rejoin':
        # The second observed canvas is the magazine. Bind its expected
        # digest to the independent layer test for this exact slot and team.
        def magazines(tag):
            return {(r['slot'],r['team']):r['layers'][2][-1] for r in read('layers-'+tag)['rows']
                    if r['scale']==720 and r['id']==GUNS[r['slot']]}
        old,new=magazines('before'),magazines('after')
        for row in data['rows']:
            key=row['slot'],row['team']
            assert row['hashes'][1]==old[key]!=new[key]
            row['hashes'][1]=new[key]
    return data


def geometry(player):
    base=read('layers-before')
    new=read('layers-after')
    shared.proof(base,previous('player'))
    shared.proof(new,player)
    assert base['order']==new['order']==['receiver','support','magazine']
    assert base['columns']==new['columns']==['width','height','occupied','missing','extra','changed','meanRgbDelta','sha256']
    skins=read('skins')['finishes']
    jobs={(slot,key,team,scale) for slot,team,scale in combinations()
          for key in [GUNS[slot]]+[x['id'] for x in skins if x['slot']==slot]}
    assert len(jobs)==len(new['rows'])==264
    affected=errors=0
    for a,b in zip(base['rows'],new['rows'],strict=True):
        jobs.remove((b['slot'],b['id'],b['team'],b['scale']))
        assert a==dict(b,layers=a['layers'])
        assert len(a['layers'])==len(b['layers'])==3
        assert sum(w*h*4 for w,h,*_ in b['layers'])==b['bytes']<=b['untrimmed']
        for old,layer in zip(a['layers'],b['layers']):
            w,h,area,lost,extra,changed,mean,digest=layer
            assert 100<area<=w*h and lost==extra==changed==mean==0
            assert old[:5]==layer[:5] and 0<=old[5]<=area and 0<=old[6]<=255
            assert (old[7]!=digest)==(old[5]>0)
            assert len(bytes.fromhex(old[7]))==len(bytes.fromhex(digest))==32
            affected+=int(old[5]>0)
            errors+=old[5]
    assert not jobs and (affected,errors)==(352,15687569)
    print('All 792 cropped layers equal the full render. Original allocation and masks retained.')


def grain(player):
    base=read('grain-before/summary')
    new=read('grain-after/summary')
    names={f'{slot}-{t}-{mode}.png' for slot in GUNS for t in (3,31,44,91) for mode in ('actual','delta')}
    for tag,data,build in [('before',base,previous('player')),('after',new,player)]:
        shared.proof(data,build)
        assert set(data['images'])==names
        for name,digest in data['images'].items():
            shared.picture('grain-'+tag,name,digest)
    jobs=combinations()
    counts={}
    errors=0
    for a,b in zip(base['rows'],new['rows'],strict=True):
        slot,team,scale=key=(b['slot'],b['team'],b['scale'])
        jobs.remove(key)
        assert a==dict(b,samples=a['samples'])
        assert [s['t'] for s in b['samples']]==[.0299,.0301,.31,.44,.9099,.9101]
        if (team,scale)==('cyan',720):
            counts[slot]=[s['changed'] for s in a['samples'][1:-1]]
        for x,y in zip(a['samples'],b['samples'],strict=True):
            assert x['t']==y['t'] and x['active']==y['active']>0
            assert x['reference']==y['reference']
            for s in (x,y):
                assert 0<=s['changed']<=s['active'] and 0<=s['peak']<=255
                assert s['changed']<=s['absolute']<=3*s['changed']*s['peak']
                assert (s['actual']==s['reference'])==(s['changed']==0)
            if .03<y['t']<.91:
                assert y['changed']==y['peak']==0
                errors+=x['changed']
            else:
                # The unsplit control replays the Canvas matrix in one operation.
                rounding=int(slot==25 and scale==720 and y['t']==.0299)
                assert x==y and y['changed']==y['peak']==y['absolute']==rounding
    assert not jobs and errors==785444
    assert 'const counts='+json.dumps(counts)+';' in (ROOT/'index.html').read_text('utf8')
    print('96 moving frames now match the full composite. Both unsplit controls retained.')


def artwork(player):
    old=previous('player')
    geometry(player)
    grain(player)
    for name in ('fault','worker'):
        data=read(name)
        shared.proof(data,player)
        game.bridle_worker.verify(data,pendulum=name=='fault')
    for tag,build,pins in [('before',old,previous('release')),('after',player,read('release'))]:
        data=read('pose-'+tag+'/summary')
        shared.proof(data,build)
        pose.verify(data,read('pose-before/summary') if tag=='after' else None)
        for group in data['groups']:
            if group['scale']==720:
                shared.picture('pose-'+tag,group['team']+'.webp',group['sheet'])
        folder='edges-before' if tag=='before' else 'edges'
        frames=read(folder+'/summary')
        shared.proof(frames,build)
        assert frames['server']==build['serverSha256'] and frames['mapRevision']==build['worlds']['gyumri']
        for key,digest in frames['modules'].items():
            if key!='arena.js':
                assert pins['changedFiles'][key]==digest
        edges.verify_images(frames,ROOT/folder)
        edges.verify(frames,read('edges-before/summary') if tag=='after' else None)
        folder='input-'+tag
        data=read(folder+'/summary')
        shared.proof(data,build)
        assert data['serverSha256']==build['serverSha256']
        assert data['worldRevision']==build['worlds'][data['world']]
        assert data['reference']==(tag=='before')
        print(tag,inputs.verify(data,ROOT/folder))
    print('2,904 poses, 1,068 movement cases and four scopes per build.')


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
    finishes=read('finishes')
    old=previous('finishes')
    assert finishes['reduce']==old['reduce'] and finishes['client']==skins['client']
    rendered={}
    for a,b in zip(old['no-preference'],finishes['no-preference'],strict=True):
        assert a==dict(b,hashes=a['hashes'])
        assert [i for i,(x,y) in enumerate(zip(a['hashes'],b['hashes'],strict=True)) if x!=y]==[1,2,3]
        rendered[b['id']]=b['hashes'][2]
    assert len(rendered)==22
    cache=read('cache')
    assert cache['server']==server
    for k in ('async','swap','blocked','offline'):
        data=previous('cache')[k]
        assert cache[k]==dict(data,rows=[[name,rendered[name]] for name,_ in data['rows']])
    active=read('swap-after/summary')
    shared.proof(active,player)
    swaps.verify(active,ROOT/'swap-after')
    for row,orig in zip(active['rows'],previous('swap-after/summary')['rows'],strict=True):
        assert all(row[k]==orig[k] for k in ('team','slot','scale','skin','origin','actor','observer','surfaceSha256'))
    print('21 slots, 210 finishes, four cache paths and eight live switches.')


def pairs(player):
    for folder,check in [('room-after',room.verify),('compact-reload',game.bridle_room.verify)]:
        data=read(folder+'/summary')
        shared.proof(data,player)
        assert data['serverSha256']==player['serverSha256']
        assert data['worldRevision']==player['worlds'][data['world']]
        print(folder,check(data,ROOT/folder))
    for a,b in zip(previous('room-after/summary')['rows'],read('room-after/summary')['rows'],strict=True):
        for role in ('actor','observer'):
            for key in ('wire','cues'):
                assert a[role][key]==b[role][key]


def run(port):
    shared.ROOT=game.ROOT=game.checks.ROOT=game.deck.ROOT=ROOT
    shared.REV=game.REV=game.checks.REV=REV
    shared.previous=previous
    game.checks.previous=expected_return
    player,server=shared.release(port,predecessor=PREVIOUS,models=(),controls=FILES,expected_pins=64)
    pins=read('release')['changedFiles']
    old=previous('release')['changedFiles']
    assert not read('release')['serverChanges'] and set(pins)==set(old)
    assert {k for k in pins if pins[k]!=old[k]}==set(FILES)
    artwork(player)
    loadout(player)
    pairs(player)
    beacon_rebuild.verify(read('reproduced'),{'player':player,'internal-server':server})
    anchor_rollback.verify(read('recovery'),('pendulum','filament'))
    game.check_rooms(server,checkpoint='filament')
    game.check_game(player,server)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
