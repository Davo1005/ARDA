"""Recheck Keyslot models, repeated equips, AWP taps and cancelled gestures."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import sys

GAME=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(GAME/'qa'))
import deckview_check as deck
import foyer_check as checks
import lockback_check as controls
import sidestep_check as shared
import sable_check as sable
import hinge_check as hinge

ROOT=GAME/'verification/arda-worlds/keyslot'
REV='a4dd1a9ae992b049e1000357d1ce92a5a1e5e7ff'
PARENT='ba247bc5b09e874123900aaeffa7cbadff87d1de'
SLOTS=(25,26)


def previous(name):
    return shared.read('../hinge/'+name)


def verify_room(player):
    # Include the complete 36 native shot records. Verify each new counter
    # before comparing every pre-existing field against the earlier digest.
    report=shared.read('room')
    assert report.pop('server')==player['serverSha256']
    assert len(report['output'])==36
    counts={19:0,27:0}
    for trial in report['output'].values():
        for key in ('prior','now'):
            assert len(trial[key])==16
            for seat in trial[key]:
                slot=seat['activeSlot']
                assert seat.pop('equipSequence')=={19:0,27:1}[slot]
                counts[slot]+=1
    assert counts=={19:1116,27:36}
    payload=json.dumps(report,sort_keys=True,separators=(',',':')).encode()
    assert sha256(payload).hexdigest()==previous('ordinary')['matches']['room'][1]


def expected_art(key):
    old=controls.expected_art(key,slots=SLOTS,baseline=previous)
    if key=='edges':
        # Match the per-size change to subpixel clearance for these two
        # silhouettes only. All cropping and visible area bounds stay fixed.
        clearance={25:{98.23:97.74,65.22:65.12,160.7:160.86},
                   26:{101.14:100.5,67.21:67.18,154.18:154.18}}
        for row in old['rows']:
            if row['slot'] in clearance:
                row['clear']=clearance[row['slot']][row['clear']]
    return old


def verify_sight(report):
    reference=report['reference']
    assert sorted(t['team'] for t in report['rows'])==['amber','cyan']
    assert sorted(t['size'] for t in report['rows'])==[[320,568],[568,320]]
    for team in report['rows']:
        scoped=False
        for row,suppressed in zip(team['samples'],[True,True,False,False,True,True],strict=True):
            assert row['suppress']==suppressed
            assert len(row['drift'])==2 and max(map(abs,row['drift']))<.0001
            assert all(key=='touch-scope' for _,key,_ in row['edges'])
            events=[kind for kind,_,_ in row['edges']]
            assert events==['pointerdown','touchstart','pointerup']+([] if suppressed else ['click'])
            if not suppressed or not reference:
                scoped=not scoped
            assert row['scope']==scoped and row['scale']==(3 if scoped else 1)
        assert not scoped and team['reloading']!=reference
        assert [(kind,key) for kind,key,_ in team['reloadEdges']]==[
            (kind,'reload-device') for kind in ('pointerdown','touchstart','pointerup')]
        assert team['sent']==[['equip',27],['pulse',None],['reload',None]]
        assert team['final']==[5,9,1]


def verify_switch(report):
    reference=report['reference']
    labels={team+'-'+mode for team in ('cyan','amber') for mode in ('live','return','single')}
    assert len(report['rows'])==len(labels) and {r['label'] for r in report['rows']}==labels
    for row in report['rows']:
        team,mode=row['label'].split('-')
        delayed=mode!='live'
        back=mode=='return'
        leak=int(reference and back)
        assert row['wrongShot']==row['wrongReload']==leak and row['sameCues']
        states=row['states']
        spawn=states['start']['spawn']
        for key,slot,count in [('start',19,0),('pistol',23,1),('automatic',24,2),
                              ('swapped',24 if back else 23,4 if back else 3),
                              ('fresh',24 if back else 23,4 if back else 3)]:
            step=states[key]
            assert step['team']==team and step['slot']==slot and step['spawn']==spawn
            assert step['equip']==(None if reference else count)
        assert states['start']['ammo']==[12,24,0] and states['pistol']['ammo']==[7,16,1]
        assert states['automatic']['ammo']==[17,36,2]
        swapped=states['swapped']
        assert swapped['ammo']==([16-leak,36,3+leak] if back else [7,16,3])
        assert swapped['started']==leak and swapped['reloading']==bool(leak)
        assert states['fresh']['ammo']==([18,33-leak,4+leak] if back else [8,14,4])
        trace=row['trace']
        assert (trace['delayMs']>=420)==delayed and (trace['packets']>0)==delayed
        assert sum(c[0]=='pulse' for c in trace['cues'])==4+leak
        assert sum(c[0]=='long-reload-complete' for c in trace['cues'])==1+leak
        pending=[c for c in trace['sent'] if c['delayed']]
        assert [c['type'] for c in pending]==(['pulse','reload'] if delayed else [])
        assert all(c['visible']=='MP5-SD' and c['seenSlot']==24 and c['slot']==swapped['slot'] for c in pending)
        for c in trace['sent']:
            assert c['seenSpawn']==spawn
            assert c['seenEquip']==(None if reference else 2 if c['delayed'] else c['equip'])
        if back:
            reset=states['respawn']
            assert reset['slot']==19 and reset['ammo'][:2]==[12,24] and reset['spawn']==spawn+1
            assert not reset['reloading'] and reset['started']==0
            assert reset['equip']==(None if reference else 0)


def verify_cancel(report):
    reference=report['reference']
    assert sorted(t['team'] for t in report['teams'])==['amber','cyan']
    for team in report['teams']:
        cases={r['tag']:r for r in team['rows']}
        assert len(cases)==len(team['rows'])==13
        for tag,row in cases.items():
            assert not row['held'] and not row['fire'] and not row['pulses']
            actions=[e[0] for e in row['edges']]
            if tag.startswith('choose-'):
                slot=int(tag.split('-')[1])
                assert row['slots']==[slot] and row['slot']==slot and not row['open']
            elif tag.startswith('scroll-') or tag in ('cancel','secondary','primary'):
                accidental=tag=='secondary' and reference
                assert row['slots']==([27] if accidental else [])
                assert row['slot']==(27 if accidental else 19)
                assert row['open']!=accidental
                if tag.startswith('scroll-') or tag=='cancel':
                    assert 'pointercancel' in actions
                    if tag!='cancel':
                        assert row['scrollBefore']!=row['top']
                if tag in ('primary','secondary'):
                    assert ['pointerup','27',tag=='primary'] in row['edges']
                    assert 'click' not in actions and row['travelPx']>=16 and row['suppress']
            else:
                assert not row['slots'] and row['slot']==27 and not row['open']
                assert actions.count('click')==int(tag.startswith('normal-'))
                assert ['pointerup','touch-scope',True] in row['edges']
                scoped={'interrupt':False,'fresh':not reference,'normal-0':reference,'normal-1':not reference}
                assert row['scoped']==scoped[tag] and row['cross']==4*int(row['scoped'])
                assert row['suppress']==(tag in ('interrupt','fresh'))
                if tag=='interrupt':
                    assert row['reset'] and row['resetMs']<80 and not row['transitions']
                elif tag=='fresh':
                    assert not row['reset'] and row['transitions']==([] if reference else [True])


def verify_input_timing(player):
    # rMs measures when the test sent R after the first active frame.
    # Retain the missed window of the initial concurrent run.
    trials=shared.read('reload-input')
    assert len(trials)==4
    for i,trial in enumerate(trials):
        shared.proof(trial,player)
        assert trial['soundSettings']==[65,False,False,False]
        assert trial['group']==('full suite' if i==0 else 'three concurrent probes')
        for row,prior in zip(trial['rows'],shared.read('rejoin')['rows'],strict=True):
            for key in ('label','team','slot','immediate','ammo','hashes','traces','cues','observerCues',
                        'work','draws','responses'):
                assert row[key]==prior[key]
            assert row['sameSeat'] and row['sameRound'] and row['rotatedProof']
            assert not row['invalid'] and row['minLag']>=158 and row['frames']>0 and row['received']>0
            if row['immediate']:
                late,=row['late']
                assert late['slot']==35 and late['ms']>=500
                if i==0 and row['label']=='amber-19-immediate':
                    assert row['rMs']==223
                else:
                    assert 0<=row['rMs']<160
            else:
                assert row['rMs']>=1000 and not row['late']


def touch(player):
    for side,build in [('before',previous('player')),('after',player)]:
        for key,verify,count in [('sight',verify_sight,8),('cancel',verify_cancel,8),('switch',verify_switch,18)]:
            path=side+'/'+key
            data=shared.read(path+'/summary')
            shared.proof(data,build)
            assert data['sound']==[65,False,False,False] and data['reference']==(side=='before')
            assert data['world']==('depot' if key=='switch' else 'harbor')
            verify(data)
            sable.images(data,path,count)
    assert shared.read('after/switch/summary')['beforeCommit']==previous('player')['commit']
    for name,verify,count in [('rack',sable.verify_rack,4),('round',controls.verify_round,8),
                              ('mag',controls.verify_magazines,8),('reset',hinge.verify_reset,12),
                              ('ladder',hinge.verify_ladder,12),('hinge',hinge.verify_taps,2)]:
        data=shared.read(f'after/{name}/summary')
        shared.proof(data,player)
        assert not data['reference'] and data['sound']==[65,False,False,False]
        verify(data)
        sable.images(data,'after/'+name,count)
    for key,delay,count in [('return',0,10),('delay',295,4)]:
        path='after/'+key
        report=shared.read(path+'/summary')
        shared.proof(report,player)
        assert report['delayMs']==delay and not report['reference']
        assert report['world']=='depot' and report['sound']==[65,False,False,False]
        sable.verify_return(report)
        sable.images(report,path,count)
    for i,report in enumerate([shared.read('touch'),*shared.read('concurrent')],start=1):
        if i>1:
            sable.images(report,'touch'+str(i),sum(len(r['images']) for r in report['rows']))
        shared.proof(report,player)
        assert sorted(r['team'] for r in report['rows'])==['amber','cyan']
        for row in report['rows']:
            assert row['equips']==[27,19,27]
            assert row['ammo']==[[5,10,0],[4,10,1],[5,9,1]]
            assert row['scopedAfterFire'] and row['sameSeat'] and row['sameRound'] and row['leftUnscoped']
            assert row['observerCues']==['pulse','long-reload-complete']
            assert max(map(abs,row['peerErrorRad']))<.0001
            for key,count in [('touch-scope',5),('use-device',1),('reload-device',1),
                              ('loadout-toggle',3),('27',2),('19',1),('leave',1)]:
                assert row['taps'].count(key)==count and row['actions'].count(key)<=count
    assert len(shared.read('concurrent'))==2
    print('Verified repeated equips, scope after swiping, reloads, cancelled touches and concurrent play.')


def run(port):
    shared.ROOT,shared.REV,shared.previous=ROOT,REV,previous
    player,server=shared.release(port,predecessor=PARENT,models=('tec-9','ump-45'),
                                 controls=('client.js','movement-stance.js'))
    native=shared.read('release')['serverChanges']
    assert set(native)=={'ClientCommand.cs','GameRoom.cs','Loadout.cs'}
    for name,stamp in native.items():
        assert sha256((checks.WEB.parent/name).read_bytes()).hexdigest()==stamp
    touch(player)
    verify_room(player)
    controls.verify_models(models=((25,'Tec-9',1389),(26,'UMP-45',1397)),baseline=previous)
    shared.art(player,slots=SLOTS,race_changes=())
    deck.ROOT=ROOT
    deck.modes('after',player)
    deck.turns('after',player)
    deck.equipment(player)
    shared.movement(player,compare=False)
    checks.ROOT,checks.REV,checks.previous=ROOT,REV,expected_art
    checks.check_scope(player,server)
    checks.check_reload(player)
    checks.check_rejoin(player,'rejoin')
    verify_input_timing(player)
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
