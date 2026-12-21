"""Verify the extracted player and server evidence for MP7, MAC-10 and held fire."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

GAME=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(GAME/'qa'))
import lockback_check as controls
import sable_check as sable
import sidestep_check as shared
import tumbler_check as tumbler

ROOT=GAME/'verification/arda-worlds/ratchet'
REV='4eaf3a94bb38c63d86151ac96abe4e1380e3c3a0'
PARENT='4b8488d94381fa299eb7d8408f58e9ae25e0244d'
SLOTS=(28,34)
PROFILES=[[40,False,True,False],[70,False,False,True]]


def previous(name):
    return shared.read('../tumbler/'+name)


def expected_art(key):
    old=controls.expected_art(key,slots=SLOTS,baseline=previous)
    return old


def verify_fire(report):
    held=3 if report['reference'] else 12
    for r,(team,slot,n) in zip(report['rows'],[('cyan',28,18),('amber',34,17)],strict=True):
        assert (r['label'],r['slot'],r['capacity'])==(team,slot,n)
        assert r['staleActions']==0 and r['heldShots']==held and r['sameCues']
        assert r['shots']==n+15 and r['reloads']==2
        expected={
            'reselected':(19,0,[12-held,24,held],0),
            'empty':(19,0,[0,24,12],0),
            'returned':(19,2,[0,24,12],0),
            'loaded':(19,2,[12,12,12],1),
            'held-swap':(23,3,[8,16,13],0),
            'last':(slot,4,[0,2*n,14+n],0),
            'empty-swap':(23,5,[7,16,14+n],0),
            'fresh':(slot,6,[n-1,n,15+n],1),
        }
        states=r['states']
        assert states.keys()==expected.keys()
        for key,(active,equip,ammo,reloads) in expected.items():
            s=states[key]
            assert s['team']==team and s['spawn']==states['fresh']['spawn']
            assert (s['slot'],s['equip'],s['ammo'])==(active,equip,ammo)
            assert s['started']==s['completed']==reloads and not s['reloading']
        for swap,(label,seen) in zip(r['swaps'],[('returned','empty'),('held-swap',None),('empty-swap','last')],strict=True):
            assert swap['name']==label and swap['ms']>=424 and swap['packets']>0
            assert [c['type'] for c in swap['commands']]==(['pulse','reload'] if seen else [])
            for cmd in swap['commands']:
                assert cmd['delayed'] and cmd['seenSpawn']==states[seen]['spawn']
                assert (cmd['seenSlot'],cmd['seenEquip'])==expected[seen][:2]
                assert (cmd['slot'],cmd['equip'])==expected[label][:2]
        cues=[['pulse',19,i] for i in range(1,13)]
        cues.extend([['long-empty',19,12],['long-reload-complete',19,12],['pulse',19,13],['pulse',23,14]])
        cues.extend(['pulse',slot,i] for i in range(15,15+n))
        cues.extend([['long-reload-complete',slot,n+14],['pulse',slot,n+15]])
        assert r['cues']==cues


def verify_sound(report):
    old=report['reference']
    assert sorted(r['team'] for r in report['rows'])==['amber','cyan']
    for i,row in enumerate(report['rows']):
        assert set(row['stages'])=={'start','hidden','muted','changed','resumed','fresh'}
        assert row['sameSeats'] and row['walk']==(not i)
        assert row['visibility']==[True,False]
        for name,s in row['stages'].items():
            hidden=name in ('hidden','muted','changed')
            profile=PROFILES[i].copy()
            if name not in ('start','hidden'):
                profile[1:]=[name=='muted',bool(i),not i]
            assert s['manual']==profile[:2] and s['loaded']
            assert s['hidden']==hidden and s['ui']==s['actual']==profile
            assert s['gain']==(0 if profile[1] or hidden and not old else profile[0])
            assert s['bedSources']==(3 if not hidden and profile[2] else 0)
            assert (s['nodes']==0)==hidden
            if hidden and not old:
                assert not s['voices'] and not s['cues']
            if name=='hidden' and old:
                assert s['cues']
            if name=='resumed':assert not s['cues']
            if name=='fresh':assert s['cues']==[['pulse',False,profile[0]/100]]


def trials(player):
    for side,build in [('before',previous('player')),('after',player)]:
        for key,verify,world,count in [('fire',verify_fire,'depot',12),('sound',verify_sound,'yerevan',2)]:
            path=side+'/'+key
            data=shared.read(path+'/summary')
            shared.proof(data,build)
            assert data['reference']==(side=='before') and data['world']==world
            assert data['sound']==[65,False,False,False]
            verify(data)
            sable.images(data,path,count)
    print('Verified delayed empty swaps, automatic holds and Chrome background sound.')


def verify_catalog(player):
    raw=(ROOT/'catalog/catalog.js').read_text('utf8')
    assert raw.startswith('const catalog = ') and raw.endswith(';\n')
    data=json.loads(raw.removeprefix('const catalog = ')[:-2])
    shared.proof(data,player)
    pictures=shared.read('weapons')['pictures']
    assert [r['slot'] for r in data['models']]==list(range(18,35))
    assert len(set(r['name'] for r in data['models']))==17
    keys=[19,18,20,21,22,23,24,25,26]
    for r in data['models']:
        slot=r['slot']
        assert r['shortcut']==(keys.index(slot)+1 if slot in keys else 0)
        assert len(set(r['labels']))==len(r['labels'])==11 and all(r['labels'])
        shared.picture('catalog',f'{slot}.webp',r['sha256'])
        shared.picture('after',f'{slot}.webp',pictures[str(slot)])
    print('Verified 17 first-person views and the catalog of 187 portraits.')


def run(port):
    shared.ROOT,shared.REV,shared.previous=ROOT,REV,previous
    player,server=shared.release(port,predecessor=PARENT,models=('mp7','mac-10'),
                                 controls=('client.js','game-audio.js'),expected_pins=64)
    assert shared.read('release')['serverChanges']=={}
    trials(player)
    verify_catalog(player)
    tumbler.regression_inputs(player)
    assert shared.read('room')==dict(previous('room'),server=player['serverSha256'])
    controls.verify_models(models=((28,'MP7',1382),(34,'MAC-10',1361)),baseline=previous)
    shared.art(player,slots=SLOTS,race_changes=())
    tumbler.regression_build(player,server,expected_art)
    tumbler.checks.check_rejoin(player,'rejoin-repeat')
    runs=[shared.read(key) for key in ['https','https-repeat']]
    for report in runs:
        seats=report['match'].pop('returns')
        assert sorted(r['team'] for r in seats)==['amber','cyan']
        for row in seats:
            assert row['interrupted']==[11,24,0] and row['completed']==[12,23,1]
            assert row['framesBefore']>0 and row['framesAfter']>0 and row['reloadMs']==1200
    assert runs[0]==runs[1]
    print('Verified a second reload run in parallel with private HTTPS and touch controls.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
