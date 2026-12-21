"""Recheck Hinge pistols, delayed promotions, touch selection and round changes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import sys

GAME=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(GAME/'qa'))
import deckview_check as deck
import foyer_check as checks
import lockback_check as controls
import sidestep_check as shared
import sable_check as sable

ROOT=GAME/'verification/arda-worlds/hinge'
REV='3a95ad48739a3ce1a9bc27a1cdf9ff98a0492a97'
PARENT='bc86c71c91e1af48838244de094463375c013ead'
SLOTS=(18,31)


def previous(name):
    return shared.read('../sable/'+name)



def expected_art(key):
    old=controls.expected_art(key,slots=SLOTS,baseline=previous)
    if key=='edges':
        # Distance in pixels from the reticle. Only the two new silhouettes
        # changed clearance, on both teams and at all three viewport sizes.
        limits={18:{93.51:95.67,62.37:63.78,161.62:161.62},
                31:{109.62:111.76,73.55:74.95,176.78:178.9}}
        # Pin the visible area of the smallest pose in each size. All
        # cropping, edge contact and maximum area checks remain unchanged.
        areas={(960,22129):22212,(640,9837):9876,(1280,22140):22224}
        for size in old['sizes']:
            size['minArea']=areas[size['w'],size['minArea']]
        for row in old['rows']:
            if row['slot'] in limits:
                row['clear']=limits[row['slot']][row['clear']]
    return old


def verify_ladder(report):
    reference=report['reference']
    expected={team+'-'+mode for team in ['amber','cyan'] for mode in ['live','delayed']}
    assert len(report['rows'])==4 and {r['label'] for r in report['rows']}==expected
    for row in report['rows']:
        team,mode=row['label'].split('-')
        delayed=mode=='delayed'
        assert row['requestedDelayMs']==(445 if delayed else 0)
        assert row['respawns']==2 and row['sameCues']
        leak=int(reference and delayed)
        assert row['wrongShot']==row['wrongReload']==leak
        state=row['states']
        initial,promoted,rifle=(state[k] for k in ('start','promoted','rifle'))
        assert [s['slot'] for s in (initial,promoted,rifle)]==[19,18,33]
        assert [s['stage'] for s in (initial,promoted,rifle)]==['1/3','2/3','3/3']
        assert initial['team']==promoted['team']==rifle['team']==team
        assert initial['spawn']==promoted['spawn']==rifle['spawn']
        assert initial['ammo']==[12,24,0]
        assert promoted['ammo']==[10-leak,20,3+leak]
        assert promoted['reloading']==bool(leak) and promoted['started']==leak
        assert state['ready']['ammo']==[10,20-leak,3+leak]
        assert rifle['ammo']==[12,24,7+leak] and state['fresh']['ammo']==[12,23,8+leak]
        trace=row['trace']
        assert trace['scores'][team]==sum(trace['scores'].values())==2
        assert (trace['delayedPackets']>0)==delayed
        if delayed:
            assert trace['delayMs']>=440
        cues=[e[0] for e in trace['cues']]
        assert cues.count('pulse')==8+leak and cues.count('long-reload-complete')==1+leak
        pending=[c['type'] for c in trace['sent'] if c['authoritative']==18 and c['visible']=='1/3']
        assert pending==(['pulse','reload'] if delayed else [])
        if not reference:
            slots={'1/3':19,'2/3':18,'3/3':33}
            assert all(c['seenSlot']==slots[c['visible']] for c in trace['sent'])


def verify_taps(report):
    reference=report['reference']
    assert sorted(r['team'] for r in report['rows'])==['amber','cyan']
    assert sorted(r['size'] for r in report['rows'])==[[320,568],[568,320]]
    trials=[(18,True),(31,False),(18,True),(31,True),(18,False)]
    for row in report['rows']:
        for sample,(slot,suppress) in zip(row['samples'],trials,strict=True):
            assert sample['slot']==slot and sample['suppress']==suppress
            assert sample['opened']==sample['chosen']==(not reference or not suppress)
            assert sample['opens']==['true','false'] and sample['picks']==[slot]
            assert not sample['pulse'] and not sample['pressed'] and sample['focus']=='arena-view'
            assert len(sample['peerErrors'])==2 and max(sample['peerErrors'])<.001
            for target in ('loadout-toggle',str(slot)):
                events=[kind for kind,key in sample['taps'] if key==target]
                assert events.count('pointerdown')==events.count('pointerup')==1+int(suppress and reference)
                assert events.count('click')==int(reference or not suppress) and 'pointercancel' not in events


DELAY=295
ACTIONS=['use-device','touch-jump','reload-device','touch-scope']


def verify_reset(report):
    assert report['delayMs']==DELAY
    assert sorted(t['team'] for t in report['teams'])==['amber','cyan']
    for team in report['teams']:
        assert [(r['key'],r['secondary']) for r in team['rows']]==[(k,s) for k in ACTIONS for s in (False,True)]
        for row in team['rows']:
            key=row['key']
            second=row['secondary']
            assert row['before']['held']==1+int(second)
            assert row['sameSeats'] and not row['blur']
            assert row['reset']['held']==1 and not row['released']['held']
            assert ['pointerdown',key,not second,False] in row['edges']
            assert ['pointerup',key,not second,not second] in row['edges']
            if key=='touch-scope':
                assert row['before']['zoom'] and row['before']['reticle']
            assert row['airborne']==(key=='touch-jump') and row['refilled']==(key=='reload-device')
            attempted={'touch-jump':'jump','reload-device':'reload','use-device':'pulse'}
            if key in attempted and second:
                assert [attempted[key],True] in row['attempts']
            assert all(old for action,old in row['attempts'])
            assert not row['commands'] and row['quiet']==[[],[]]
            for state in (row['reset'],row['released']):
                assert state['grounded'] and state['where']==team['spawn']
                assert state['slot']==19 and state['fresh'] and state['ammo'][:2]==[12,24]
                assert not any(state[k] for k in ('running','low','pad','lowButton','zoom','reticle','reloading'))
            assert row['freshAmmo']==[11,24,row['released']['ammo'][2]+1]



def touch(player):
    for side,build in [('before',previous('player')),('after',player)]:
        for key,verify,count in [('ladder',verify_ladder,12),('reset',verify_reset,12),('rack',verify_taps,2)]:
            path=side+'/'+key
            data=shared.read(path+'/summary')
            shared.proof(data,build)
            assert data['sound']==[65,False,False,False] and data['reference']==(side=='before')
            assert data['world']==('harbor' if key=='rack' else 'depot')
            verify(data)
            sable.images(data,path,count)
    assert shared.read('after/ladder/summary')['beforeCommit']==previous('player')['commit']
    for name,verify,count in [('secondary',sable.verify_rack,4),('round',controls.verify_round,8),
                              ('mag',controls.verify_magazines,8)]:
        data=shared.read(f'after/{name}/summary')
        shared.proof(data,player)
        assert not data['reference'] and data['sound']==[65,False,False,False]
        verify(data)
        sable.images(data,'after/'+name,count)
    print('Checked both teams across delayed promotions, reset, swipe, multi-touch and reload.')


def run(port):
    shared.ROOT,shared.REV,shared.previous=ROOT,REV,previous
    player,server=shared.release(port,predecessor=PARENT,models=('five-seven','p250'),
                                 controls=('client.js','loadout-hud.js','movement-stance.js'))
    native=shared.read('release')['serverChanges']
    assert set(native)=={'ClientCommand.cs','GameRoom.cs'}
    for name,stamp in native.items():
        assert sha256((checks.WEB.parent/name).read_bytes()).hexdigest()==stamp
    touch(player)
    controls.verify_models(models=((18,'Five-SeveN',1296),(31,'P250',1324)),baseline=previous)
    shared.art(player,slots=SLOTS,race_changes=(2,))
    deck.ROOT=ROOT
    deck.modes('after',player)
    deck.turns('after',player)
    deck.equipment(player)
    shared.movement(player,compare=False)
    checks.ROOT,checks.REV,checks.previous=ROOT,REV,expected_art
    checks.check_scope(player,server)
    checks.check_reload(player)
    checks.check_rejoin(player,'rejoin')
    checks.phases(server)
    checks.transport(server,'wss')
    a,b=shared.effect_views()
    assert a==b
    checks.regressions(player)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
