"""Verify the two seat changes, every sampled recipient and all 128 Rosevault races."""
from collections import Counter
import gzip
import json
from pathlib import Path

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/amberfold'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'


def read(path):
    return json.loads(path.read_bytes())


def hits(stage):
    return {(tuple(sorted(row['pose'].items())),index,row['victim'])
            for row in stage['damage'] for index in row['aimIndices']}


def verify():
    report=read(ROOT/'starts/races.json')
    shots=json.loads(gzip.decompress((ROOT/'starts/room.json.gz').read_bytes()))
    before,after=shots['before'],shots['after']
    prior,current=(report[tag]['sectors'] for tag in ('baseline','candidate'))
    assert prior[1:]==current[1:]
    a,b=prior[0],current[0]
    atlas=read(ROOT/'atlas.json')['sectors']['yerevan']
    assert report['tickRate']==60
    for side,game,run in [('before',before,a),('after',after,b)]:
        assert game['mapRevision']==atlas[side]==run['mapRevision']
        assert game['uniformShots']==32256 and len(game['centreTrials'])==720
        assert run['summary']['cyanFirstEntries']==run['summary']['amberFirstEntries']==64
        assert run['summary']['medianFirstDeckSeconds']==5.783
        assert all(r['duringRaceContacts']==64 and not r['spawnContacts'] for r in run['legs'])
    old=before['positionsXZ']
    players=read(WEB/'assets/maps/yerevan.json')['spawns']
    positions=after['positionsXZ']
    for team in ('cyan','amber'):
        for i,seat in enumerate(players[team],1):
            key=team[0]+str(i)
            assert positions[key]==[seat['x'],seat['z']]
            if key not in ('a3','a7'):
                assert positions[key]==old[key]
    assert old['a3']==[-1.5,12] and old['a7']==[-1.5,16]
    assert positions['a3']==[-1.464,12] and positions['a7']==[-1.462,16]
    assert shots['comparison']['passed'] and hits(after)<hits(before)
    assert len(hits(before))==1176 and len(hits(after))==468
    centre=shots['offsetsMetres'].index(0)
    assert Counter(v for _,i,v in hits(before) if i==centre)=={'a3':456}
    assert not any(i==centre for _,i,v in hits(after))
    assert all(c['actualVictim'] is None for c in after['centreTrials'])
    for index in (0,1):
        for i,(u,v) in enumerate(zip(a['sides'][index]['seats'],b['sides'][index]['seats'],strict=True),1):
            if not index or i not in (3,7):
                assert u==v
            else:
                for mark in ('A','B'):
                    key=f'mark{mark}DeckTicks'
                    assert v[key]-u[key]=={3:2,7:3}[i]
    pairs=[]
    for x,y in zip(a['legs'],b['legs'],strict=True):
        assert x['cyanMark']==y['cyanMark']
        for i,(m,n) in enumerate(zip(x['contactTicksByStartingSeat'],y['contactTicksByStartingSeat'],strict=True),1):
            for j,(p,q) in enumerate(zip(m,n,strict=True),1):
                if j not in (3,7):
                    assert p==q
                pairs.append((i,j,p,q))
    assert len(pairs)==128
    print('Contact changes',Counter('earlier' if q<p else 'later' if q>p else 'same' for _,_,p,q in pairs))
    print('C1 and C5 vs A7',[(i,p,q) for i,j,p,q in pairs[:64] if i in (1,5) and j==7])
    print('All 456 centre hits removed. No added or transferred starting damage in 32,976 trials.')


if __name__=='__main__':
    verify()
