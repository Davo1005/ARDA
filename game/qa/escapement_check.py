"""Verify the extended first-draw queue, paired frame traces and matching game package."""
from argparse import ArgumentParser
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bridle_check as game
import bridle_room as room
import escapement
import escapement_palette as palette
import escapement_swap as swaps

shared=game.shared
ROOT=game.ROOT.parent/'escapement'
OLD=game.ROOT
REV='26e9bd9965422dbbea7a6fa4ebda79810d24e9ef'
PREVIOUS='01df96b45a1d1b4e10559372a1a0a2ebca118036'
FILES=['assets/arda/devices/equip-worker.js','loadout-view.js']
PRIORITY=[19,35,18,33,27,24,26,30,25]


def read(name):
    return game.beacon.read(name,ROOT)


def previous(name):
    return game.beacon.read(name,OLD)


def traces(player):
    pairs=['quiet','routes','parallel','paired','crowded']
    labels=[kind+'-'+build for kind in pairs for build in ('anchor','bridle')]
    intervals={}
    stats={}
    for label in labels+['candidate','legacy','current','solo']:
        dest='traces/'+label
        data=read(dest+'/summary')
        reference=label.endswith('anchor')
        build=player if label in ('candidate','current','solo') else (
            game.beacon.previous('player') if reference else previous('player'))
        shared.proof(data,build)
        assert data['serverSha256']==build['serverSha256']
        assert data['worldRevision']==build['worlds']['depot']
        assert data['reference']==reference and data['travel']==(not label.startswith('paired-'))
        assert data['traceFields']==escapement.FIELDS
        intervals[label]=data['interval']
        room.verify(data,ROOT/dest)
        gaps=[]
        spans=[]
        for row in data['rows']:
            t=row['trace']
            for frames,samples in zip(t['frames'],row['actor']['samples'],strict=True):
                for entry,sample in zip(frames,samples,strict=True):
                    start,stamp,pre,draw,post,copy,age=entry
                    # Timestamps are independently quantized to 100 microseconds.
                    assert 0<=stamp<=start+100 and min(pre,draw,post,copy,age)>=0
                    assert copy<=draw and abs((start+pre)-sample[0]*1000)<=1000
                for a,b in zip(frames,frames[1:]):
                    gap=b[0]-a[0]
                    assert gap>0
                    gaps.append(gap)
                    if gap>50000:
                        hits=lambda kind:[e for e in t[kind] if e[0]<b[0] and sum(e[:2])>a[0]]
                        spans.append([gap,b[1]-a[1],len(hits('longtask')),hits('long-animation-frame')])
        stats[label]=[len(gaps),median(gaps),max(gaps),spans]
        print(label,stats[label][:3],'long gaps',len(spans))
    for a,b in [(k+'-anchor',k+'-bridle') for k in pairs[2:]]+[('current','legacy')]:
        assert min(intervals[a][1],intervals[b][1])>max(intervals[a][0],intervals[b][0])
    for k in pairs[:2]:
        a,b=intervals[k+'-anchor'],intervals[k+'-bridle']
        assert a[1]<=b[0] or b[1]<=a[0]
    for key in ('crowded-anchor','crowded-bridle'):
        assert stats[key][3]
        for gap,stamp,tasks,frames in stats[key][3]:
            assert stamp>100000 and tasks==0 and frames and all(r[2]==0 for r in frames)
    for key in ('legacy','current'):
        assert stats[key][3]
        for gap,stamp,tasks,frames in stats[key][3]:
            assert tasks==0 and frames and all(r[2]==0 for r in frames)
    return stats


def verify_swaps(player):
    a,b=[read('swap-'+side+'/summary') for side in ('before','after')]
    for side,data,build in [('before',a,previous('player')),('after',b,player)]:
        shared.proof(data,build)
        swaps.verify(data,ROOT/('swap-'+side))
        print('Room',side,'first prepare (us)',[r['prepareUs'] for r in data['rows']])
    swaps.compare(a,b)
    client=read('release')['changedFiles']['loadout-view.js']
    server=player['serverSha256']
    for k in ('cache','entry','cover'):
        assert read(k)==dict(previous(k),server=server),k
    for k in ('skins','motion'):
        assert read(k)==dict(previous(k),server=server,client=client)
    assert read('finishes')==dict(previous('finishes'),client=client)
    palette.verify(read('palette'),read('skins'))
    for name in ('matrix','oldmatrix','preload'):
        data=read(name)
        old=name=='oldmatrix'
        assert data['server']==(previous('player')['serverSha256'] if old else server)
        assert data['client']==(previous('matrix')['client'] if old else client)
        assert len(data['cases'])==8
        for case,prior in zip(data['cases'],previous('matrix')['cases'],strict=True):
            assert all(case[k]==prior[k] for k in ('team','width','height','painted','scale'))
            assert len(case['rows'])==21
            for left,right in zip(case['rows'],prior['rows'],strict=True):
                assert all(left[k]==right[k] for k in ('id','slot','draw','idle'))
        if name!='matrix':
            for scale in ('512','720'):
                assert data['preloaded'][scale]['samples']==4*(5 if old else 9)
    race=read('race')
    assert race['server']==server
    for name,before in previous('race').items():
        if name=='server':
            continue
        after=race[name]
        assert after['writes']==9 and after['hashes']==race['baseline']['hashes']
        assert after['hashes'][:5]==before['hashes']
        assert all(before[k]==after[k] for k in ('created','closed','failures'))
        assert after['prepared']=={'late':8,'racing':9}.get(name,0)
        calls=before['calls'][:]
        if name in ('late','racing'):
            calls.extend([2 if name=='late' else 1,'amber',slot,512] for slot in PRIORITY[5:])
        assert calls==after['calls']


def verify_art(player):
    for new,old in [('worker','worker'),('poses/summary','poses/bridle/summary')]:
        assert read(new)==dict(previous(old),commit=REV,archiveSha256=player['sha256'])
    game.bridle_worker.verify(read('worker'))
    poses=read('poses/summary')
    game.bridle_pose.verify(poses,previous('poses/anchor/summary'))
    for name,digest in poses['images'].items():
        shared.picture('poses',name,digest)
    frames=read('edges/checks')
    old=previous('edges/checks')
    client=read('release')['changedFiles']['loadout-view.js']
    assert frames==dict(old,server=player['serverSha256'],client=client,
                        modules={**old['modules'],'loadout-view.js':client})
    game.breech_views.verify(frames,previous('edges-before/checks'))
    for name,digest in frames['captures'].items():
        shared.picture('edges',name+'.webp',digest)


def run(port):
    shared.ROOT=game.ROOT=game.checks.ROOT=game.deck.ROOT=ROOT
    shared.REV=game.REV=game.checks.REV=REV
    shared.previous=game.checks.previous=previous
    player,server=shared.release(port,predecessor=PREVIOUS,models=(),controls=FILES,expected_pins=64)
    release=read('release')
    pins=release['changedFiles']
    old=previous('release')['changedFiles']
    assert not release['serverChanges'] and set(pins)==set(old)
    assert {k for k in pins if pins[k]!=old[k]}==set(FILES)
    verify_swaps(player)
    verify_art(player)
    traces(player)
    ref,orig=read('ref-worlds'),previous('worlds')
    for report in (ref,orig):
        assert report['result'].pop('runtimeSeconds')['total']>0
        assert all(row.pop()>=0 for row in report['perWorld'])
    assert ref==orig
    game.check_rooms(server,checkpoint='escapement')
    game.check_game(player,server)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
