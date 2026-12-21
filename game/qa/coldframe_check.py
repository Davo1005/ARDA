"""Verify the Cold Frame comparison, game packages and optional live loopback service."""
from argparse import ArgumentParser
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import anchor_rollback
import beacon_rebuild
from statistics import median
import coldframe_first as first
import coldframe_edges as edges
import coldframe_ladder as ladder
import coldframe_respawn as respawn
import escapement_swap as swaps
import relaykeys_check as suite

ROOT=suite.ROOT.parent/'coldframe'
REV='57f172e74750b86bd45fc4562ce5d25f9d67fda3'
PREVIOUS='4971e3d7aad73174ba30d8fc3cc4935fa64f0111'


def read(name):
    return suite.game.beacon.read(name,ROOT)


def previous(name):
    return suite.game.beacon.read(name,ROOT.parent/'lensreturn')


FILES=['assets/arda/devices/equip-worker.js','client.js','loadout-view.js']
CORE=[19,35,18,33,27,24,26,30,25]
EXTRA=[20,21,22,23,28,29,31,32,34]


def foreground(player):
    for stage,build in [('start',previous('player')),('end',player)]:
        for test,module in [('first',first),('edges',edges),('ladder',ladder)]:
            folder=test+'-'+stage
            data=read(folder+'/summary')
            assert data['commit']==build['commit'] and data['archiveSha256']==build['sha256']
            assert data['serverSha256']==build['serverSha256']
            if module is ladder:
                assert data['worldRevision']==build['worlds']['depot']
                jobs=[s for r in data['rows'] for seat in ('actor','peer') for _,s,_ in r[seat]['jobs']]
                surplus=sum(s not in (19,18,33) for s in jobs)
                assert (surplus>0)==(stage=='start')
                print(folder,len(jobs),'jobs,',surplus,'outside ladder')
            print(folder,module.verify(data,ROOT/folder))
    for name in ['first','edges']:
        old=read(name+'-start/summary')
        new=read(name+'-end/summary')
        assert old['images']==new['images']
        if name=='edges':
            assert old['frames']==new['frames']
        else:
            for a,b in zip(old['rows'],new['rows'],strict=True):
                assert all(a[k]==b[k] for k in ('width','height','team','reduced','slot'))
                for x,y in zip(a['frames'],b['frames'],strict=True):
                    assert x==dict(y,micros=x['micros'])


def rooms(player):
    scope=read('respawn/summary')
    suite.shared.proof(scope,player)
    assert scope['serverSha256']==player['serverSha256']
    assert scope['worldRevision']==player['worlds'][scope['world']]
    print('Tag while scoped',respawn.verify(scope,ROOT/'respawn'))
    reports=[]
    for folder,build in [('swap-start',previous('player')),('swap-end',player)]:
        data=read(folder+'/summary')
        suite.shared.proof(data,build)
        assert data['serverSha256']==build['serverSha256']
        assert data['worldRevision']==build['worlds']['depot']
        swaps.verify(data,ROOT/folder,swaps.REMAINING)
        reports.append(data)
    assert list(swaps.REMAINING)==EXTRA
    trial=swaps.compare(*reports,swaps.REMAINING)
    assert trial['identicalSurfaces']==18
    print('Live swaps',trial['after']['worker'],'worker hits. Median preparation µs',
          *[median(trial[k]['prepareUs']) for k in ('before','after')])


def cache(data,server,slots):
    n=len(slots)
    assert data['server']==server
    digests=data['baseline']['hashes']
    assert len(set(digests))==n
    for mode,count in [('baseline',0),('late',n-1),('racing',n),('blocked',0),('missing',0),('partial',n)]:
        if mode=='partial' and n==len(CORE):
            continue
        row=data[mode]
        assert row['writes']==n and row['hashes']==digests and row['prepared']==count
        assert row['failures']==int(mode=='missing')
        assert row['created']=={'baseline':0,'late':2}.get(mode,1)
        assert row['closed']==row['created']-int(mode=='blocked')
        expected=[]
        if mode=='late':
            expected=[[1,'cyan',19,512]]+[[2,'amber',s,512] for s in slots if s!=35]
        elif mode in ('racing','partial','missing'):
            expected=[[1,'amber',s,512] for s in slots if mode!='partial' or s!=19]
            if mode=='missing':
                expected=expected[:1]
        assert row['calls']==expected,mode
    return digests


def queues(player):
    old=previous('player')
    a=cache(read('baseline/cache'),old['serverSha256'],CORE)
    b=cache(read('cache'),player['serverSha256'],CORE+EXTRA)
    assert a==b[:len(a)]
    prior=read('baseline/preload')
    assert prior['server']==old['serverSha256']
    assert prior['client']==previous('release')['changedFiles']['loadout-view.js']
    assert prior['studio']==previous('skins')['studio']
    after=read('preload')
    assert len(prior['cases'])==len(after['cases'])==8
    assert prior['chrome']==after['chrome']
    times=[[],[]]
    for left,right in zip(prior['cases'],after['cases'],strict=True):
        assert all(left[k]==right[k] for k in ('width','height','scale','team','painted'))
        assert right['preload']['requests']==CORE+EXTRA
        assert right['preload']['rgbaBytes']>0
        for x,y in zip(left['rows'],right['rows'],strict=True):
            assert all(x[k]==y[k] for k in ('slot','id','draw','idle'))
            if x['slot'] in EXTRA:
                for ticks,row in zip(times,(x,y)):
                    ticks.append(row['first']['totalMs'])
    assert all(len(t)==72 and min(t)>=0 for t in times)
    print('Median first draw CPU ms for 9 additional slots',*[median(t) for t in times])
    assert median(times[1])<median(times[0])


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
    queues(player)
    rooms(player)
    suite.shots(player)
    suite.combat.loadout(player)
    beacon_rebuild.verify(read('reproduced'),{'player':player,'internal-server':server})
    anchor_rollback.verify(read('recovery'),('lensreturn','coldframe'))
    for folder,name,package in [(ROOT/'baseline','lensreturn',previous('internal-server')),
                                (ROOT,'coldframe',server)]:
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
