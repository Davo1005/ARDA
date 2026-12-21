"""Verify Pendulum against Escapement and optionally the running loopback player."""
from argparse import ArgumentParser
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bridle_check as game
import escapement_palette as palette
import escapement_swap as swaps
import pendulum_film as film
import pendulum_pose as pose
import pendulum_room as room

shared=game.shared
ROOT=game.ROOT.parent/'pendulum'
REV='abfeb47bd2e57c5097a661cb8fb83c59d18b08a5'
PREVIOUS='3c89eea323809a707a2564211ab44407839c14e2'
FILES=[
    "assets/arda/devices/bases/galil-ar.js",
    "assets/arda/devices/bases/tec-9.js",
    "assets/arda/devices/firearm-studio.js",
    "assets/arda/devices/held-firearm.js",
    "assets/arda/devices/reload-worker.js",
    "loadout-view.js",
    "long-emitter-view.js"
]


def read(name):
    return game.beacon.read(name,ROOT)


def previous(name):
    return game.beacon.read(name,ROOT.parent/'escapement')


def geometry(player):
    data=read('geometry')
    shared.proof(data,player)
    assert data['order']==['receiver','support','magazine']
    assert data['columns']==['width','height','occupied','missing','extra','changed','meanRgbDelta','sha256']
    sizes={(25,512):(2913344,4041536),(25,720):(5759744,7990664),
           (30,512):(3396608,3396608),(30,720):(6711616,6711616)}
    jobs={(slot,name,team,scale) for slot,key in [(25,'tec-9'),(30,'galil-ar')]
          for name in [key]+[s['id'] for s in read('skins')['finishes'] if s['slot']==slot]
          for team in ('cyan','amber') for scale in (512,720)}
    assert len(jobs)==len(data['rows'])==88
    for entry in data['rows']:
        slot=entry['slot']
        jobs.remove((slot,entry['id'],entry['team'],entry['scale']))
        assert entry['count']==(66 if slot==25 else 124)
        assert (entry['bytes'],entry['untrimmed'])==sizes[slot,entry['scale']]
        layers=entry['layers']
        assert len(layers)==3 and sum(w*h*4 for w,h,*_ in layers)==entry['bytes']
        for w,h,pixels,missing,extra,changed,delta,digest in layers:
            assert 100<pixels<=w*h and missing==extra==0
            assert 0<=changed<=pixels and 0<=delta<=255 and len(bytes.fromhex(digest))==32
    assert not jobs
    print('264 layer silhouettes match the full viewport.')


def artwork(player):
    old=previous('player')
    for name in ('queue','worker'):
        data=read(name)
        shared.proof(data,player)
        game.bridle_worker.verify(data,pendulum=name=='queue')
    assert read('worker')==dict(previous('worker'),commit=REV,archiveSha256=player['sha256'])
    poses=read('poses/summary')
    assert poses==dict(previous('poses/summary'),commit=REV,archiveSha256=player['sha256'])
    game.bridle_pose.verify(poses,game.beacon.read('poses/anchor/summary',ROOT.parent/'bridle'))
    for file,digest in poses['images'].items():
        shared.picture('poses',file,digest)
    before,after=read('pose-before/summary'),read('pose-after/summary')
    pose.verify(after,before)
    for suffix,data,build in [('before',before,old),('after',after,player)]:
        shared.proof(data,build)
        for file,digest in data['images'].items():
            shared.picture('pose-'+suffix,file,digest)
        folder='film-'+suffix
        film.verify(read(folder+'/summary'),data,ROOT/folder)
    frames,prior=read('edges/checks'),read('edges-before/checks')
    game.breech_views.verify_pendulum(frames,prior)
    for folder,report,build,pins,total,cuts in [('edges',frames,player,read('release'),52,0),
                                                ('edges-before',prior,old,previous('release'),51,48)]:
        assert report['server']==build['serverSha256']
        assert len(report['captures'])==total and report['samples']==1122
        for file,digest in report['captures'].items():
            shared.picture(folder,file+'.webp',digest)
        modules=dict(report['modules'])
        modules['assets/arda/devices/held-firearm.js']=report['held-firearm.js']
        assert modules=={key:pins['changedFiles'][key] for key in FILES}
        assert report['gloves.js']==pins['changedFiles']['assets/arda/devices/gloves.js']
        assert sum(s['samples'] for s in report['sweeps'])==1560
        assert sum(len(s['clipped']) for s in report['sweeps'])==cuts
    geometry(player)
    print('Checked 187 portraits, 520 preview frames, 704 reload poses and 48 corrected sprint frames.')


def loadout(player):
    server=player['serverSha256']
    client=read('release')['changedFiles']['loadout-view.js']
    for k in ('cover','cache'):
        assert read(k)==dict(previous(k),server=server)
    assert read('finishes')==dict(previous('finishes'),client=client)
    assert read('motion')==dict(previous('motion'),server=server,client=client)
    skins=read('skins')
    assert len(skins['finishes'])==210 and skins['server']==server and skins['client']==client
    for x,y in zip(skins['finishes'],previous('skins')['finishes'],strict=True):
        assert all(x[k]==y[k] for k in ('slot','id','portrait'))
        for k in ('cyan720','amber720','cyan512','amber512'):
            assert (x[k]!=y[k])==(x['slot']==30)
    palette.verify(read('palette'),skins)
    for key in ('matrix','preload','entry'):
        data=read(key)
        assert data['server']==server and len(data['cases'])==8
        if key!='entry':
            assert data['client']==client
        field='samples' if key=='entry' else 'rows'
        for case,old in zip(data['cases'],previous(key)['cases'],strict=True):
            assert len(case[field])==21
            assert all(case[k]==old[k] for k in ('scale','team'))
            for x,y in zip(case[field],old[field],strict=True):
                assert x['slot']==y['slot'] and x['id']==y['id']
                galil=x['slot']==30
                if key=='entry':
                    assert (x['digest']!=y['digest'])==galil
                    continue
                for state in ('draw','idle'):
                    left,right=x[state],y[state]
                    assert (left['hash']!=right['hash'])==galil
                    assert left['box']==right['box'] and left['clear']==right['clear']
                    delta=-1 if galil and state=='idle' and case['scale']==720 else 0
                    assert left['area']-right['area']==delta
    race=read('race')
    assert race['server']==server
    for mode,prior in previous('race').items():
        if mode=='server':
            continue
        new=race[mode]
        assert new['hashes']==race['baseline']['hashes']
        assert new==dict(prior,hashes=new['hashes'])
        assert [i for i,(a,b) in enumerate(zip(new['hashes'],prior['hashes'],strict=True)) if a!=b]==[7]
    active=read('swap-after/summary')
    shared.proof(active,player)
    swaps.verify(active,ROOT/'swap-after')
    for row,orig in zip(active['rows'],previous('swap-after/summary')['rows'],strict=True):
        assert all(row[k]==orig[k] for k in ('team','slot','scale','skin','origin','actor','observer'))
        assert (row['surfaceSha256']!=orig['surfaceSha256'])==(row['slot']==30)
    print('Verified all 21 slots, 210 finishes, nine worker jobs and eight live switches.')


def live_pairs(player):
    for name in ('room','repeat'):
        for suffix,build in [('before',previous('player')),('after',player)]:
            folder=name+'-'+suffix
            data=read(folder+'/summary')
            shared.proof(data,build)
            assert data['serverSha256']==build['serverSha256']
            assert data['worldRevision']==build['worlds']['depot']
            room.verify(data,ROOT/folder)
            gaps=sorted(b[0]-a[0] for row in data['rows'] for s in row['actor']['samples']
                        for a,b in zip(s,s[1:]))
            print(folder,'p95 and maximum gaps in ms',gaps[int(len(gaps)*.95)],max(gaps))
        room.compare(read(name+'-before/summary'),read(name+'-after/summary'))


def run(port):
    shared.ROOT=game.ROOT=game.checks.ROOT=game.deck.ROOT=ROOT
    shared.REV=game.REV=game.checks.REV=REV
    shared.previous=game.checks.previous=previous
    player,server=shared.release(port,predecessor=PREVIOUS,models=(),controls=FILES,expected_pins=64)
    pins=read('release')['changedFiles']
    old=previous('release')['changedFiles']
    assert not read('release')['serverChanges'] and set(pins)==set(old)
    assert {k for k in pins if pins[k]!=old[k]}==set(FILES)
    artwork(player)
    loadout(player)
    live_pairs(player)
    game.check_rooms(server,checkpoint='pendulum')
    game.check_game(player,server)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
