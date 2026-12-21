"""Recheck P90 and XM1014, sound preferences, control focus and seat returns."""
from argparse import ArgumentParser
from pathlib import Path
import sys

GAME=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(GAME/'qa'))
import deckview_check as deck
import foyer_check as checks
import lockback_check as controls
import sidestep_check as shared
import sable_check as sable
import hinge_check as hinge
import keyslot_check as keys

ROOT=GAME/'verification/arda-worlds/tumbler'
REV='6f1d3865e62c14c2831bc8c3c764b339dd7d78bf'
PARENT='e62b1e5dc33f96766e15bb00c17612421a66e044'
SLOTS=(32,21)
AUDIO_FILES=('game-audio.js','sector-audio.js')


def previous(name):
    return shared.read('../keyslot/'+name)


def expected_art(key):
    old=controls.expected_art(key,slots=SLOTS,baseline=previous)
    if key=='edges':
        # Only the P90 changes clearance. Pin each reviewed viewport.
        clearance={94.87:95.67,62.97:63.6,149.48:149.48}
        for row in old['rows']:
            if row['slot']==32:
                row['clear']=clearance[row['clear']]
    return old


def verify_audio(data):
    ref=data['reference']
    assert [r['team'] for r in data['rows']]==['cyan','amber']
    for r,profile in zip(data['rows'],[[40,False,True,False],[70,False,False,True]],strict=True):
        level,_,bed,steps=profile
        assert r['received']==([65,False,False,False] if ref else [65,True,True,False])
        assert r['saved']==[level,not ref,not ref,True]
        assert r['peer']==([65,True,True,False] if ref else r['saved'])
        assert r['sameSeats'] and r['steps']==steps
        playing=[profile,level,3 if bed else 0,True]
        silent=[[level,True,bed,steps],0,0,False]
        assert r['live']==[playing if ref else silent,playing]
        assert r['states']=={key:[profile,level,3 if bed else 0] for key in ('start','return-0','return-1')}


def verify_return(data):
    assert sorted(r['label'] for r in data['rows'])==['amber-delayed','amber-live','cyan-delayed','cyan-live']
    for row in data['rows']:
        team,mode=row['label'].split('-')
        assert row['sameSeat'] and row['sameRound'] and row['proofChanged'] and row['peerReloaded']
        messages=row['messages']
        for item in [*messages['initial'],messages['returned']]:
            announced=item is not messages['returned'] or data['reference']
            assert item['polite'] and item['badge']==announced and item['hidden']!=announced
            assert item['announcement']==('Round started.' if announced else 'Reconnected.')+' Casual Team PvP.'
        first=row['first']
        assert first['team']==team and first['score'][team]==sum(first['score'].values())==1
        assert first['health']==[50,0,1] and first['slot']==24 and first['equip']==1
        assert first['ammo']==[17,36,4] and not first['reloading']
        expected={
            'overlap':([17,36,4],1,0,True),
            'returned':([17,36,4],1,0,False),
            'fresh':([16,36,5],2,0,True),
            'ready':([18,34,5],2,1,False),
        }
        for key,values in expected.items():
            state=row['states'][key]
            actor,peer=state['actor'],state['peer']
            assert all(actor[k]==first[k] for k in ('spawn','health','score','slot','team'))
            assert actor['equip']==(1 if key=='overlap' else 3)
            for player in [actor,state['hud']]:
                assert (player['ammo'],player['started'],player['completed'],player['reloading'])==values
            assert peer['ammo']==([10,24,2] if key=='overlap' else [12,22,2])
            assert peer['reloading']==(key=='overlap')
        trace=row['trace']
        late=[s for s in trace['sent'] if s['delayed']]
        assert [s['type'] for s in late]==(['pulse','reload'] if mode=='delayed' else [])
        assert (trace['delayMs']>=420)==(mode=='delayed')
        assert all(s['seenEquip']==1 and s['equip']==3 and s['seenSlot']==s['slot']==24 for s in late)
        # The other player can finish reloading before this seat returns.
        assert trace['cues'][:-2] in ([],[['long-reload-complete',19,2]])
        assert trace['cues'][-2:]==[['pulse',24,5],['long-reload-complete',24,5]]


def verify_focus(report):
    assert sorted(t['team'] for t in report['teams'])==['amber','cyan']
    reference=report['reference']
    for team in report['teams']:
        cases={r['tag']:r for r in team['rows']}
        assert len(cases)==len(team['rows'])==12
        assert team['sameSeat'] and team['rotated']
        hidden=team['visibility']
        assert hidden['hidden'] and not hidden['transitions']
        assert ['pointerup','touch-scope'] in hidden['edges']
        assert ['click','touch-scope'] not in hidden['edges']
        for tag,r in cases.items():
            assert not r['held'] and not r['pulses']
            assert r['cross']==int(r['scoped'])*4
            if tag=='rejoined':
                assert r['slot']==27 and not r['scoped'] and not r['reloading'] and not r['open']
                continue
            assert r['suppress']
            assert [t for t,key in r['edges'] if t=='click']==(['click'] if tag=='open-rack' else [])
            assert any(t=='pointerup' for t,key in r['edges'])
            if r['change']:
                assert 0<=r['resetMs']<80
            slots={'tile-change':[27] if reference else [],'tile-fresh':[26],'awp':[27]}
            assert r['slots']==slots.get(tag,[])
            if tag=='tile-change':
                assert 'loadout-toggle' in r['focusEvents']
                assert r['open']!=reference and r['slot']==(27 if reference else 19)
            if tag=='scope-change':
                assert r['origin']=='reload-device' and 'team-beacon' in r['focusEvents']
                assert r['scoped']==reference
            if tag=='open-rack':
                assert ['click','loadout-toggle'] in r['edges'] and '27' in r['focusEvents']
                assert r['open']!=reference and r['scoped']==reference
            if tag=='reload-change':
                assert r['origin']=='touch-scope' and r['focusEvents'][:2]==['team-beacon','touch-scope']
                assert r['reloads']==int(reference) and r['reloading']==reference
            if tag=='pause':
                assert r['released'] and not r['scoped'] and not r['transitions']
            if tag=='reload-fresh':
                assert r['reloads']==1 and r['reloading']
            if tag in ('scope-fresh','unpause','rejoined-fresh'):
                assert r['scoped'] and r['transitions']==[True]


def verify_session(side,build):
    for key,verify,count in [('return',verify_return,16),('focus',verify_focus,12),('audio',verify_audio,4)]:
        path=side+'/'+key
        data=shared.read(path+'/summary')
        shared.proof(data,build)
        assert data['sound']==[65,False,False,False] and data['reference']==(side=='before')
        assert data['world']=={'return':'depot','audio':'yerevan','focus':'harbor'}[key]
        verify(data)
        sable.images(data,path,count)



def trials(player):
    verify_session('before',previous('player'))
    assert shared.read('after/return/summary')['beforeCommit']==previous('player')['commit']
    regression_inputs(player)


def regression_inputs(player):
    verify_session('after',player)
    for name,verify,count in [('rack',sable.verify_rack,4),('round',controls.verify_round,8),
                              ('mag',controls.verify_magazines,8),('reset',hinge.verify_reset,12),
                              ('ladder',hinge.verify_ladder,12),('hinge',hinge.verify_taps,2),
                              ('switch',keys.verify_switch,18),('cancel',keys.verify_cancel,8),
                              ('barrel',keys.verify_sight,8)]:
        data=shared.read(f'after/{name}/summary')
        shared.proof(data,player)
        assert not data['reference'] and data['sound']==[65,False,False,False]
        verify(data)
        sable.images(data,'after/'+name,count)
    for row in shared.read('touch')['rows']:
        assert row['equips']==[27,19,27] and row['taps'].count('touch-scope')==5
        assert row['observerCues']==['pulse','long-reload-complete']
    print('Checked return badges, overlapping reloads, focus changes and audio on both teams.')


def run(port):
    shared.ROOT,shared.REV,shared.previous=ROOT,REV,previous
    player,server=shared.release(port,predecessor=PARENT,models=('p90','xm1014'),
                                 controls=('client.js','movement-stance.js',*AUDIO_FILES),expected_pins=64)
    assert shared.read('release')['serverChanges']=={}
    trials(player)
    assert shared.read('room')==dict(previous('room'),server=player['serverSha256'])
    controls.verify_models(models=((32,'P90',1341),(21,'XM1014',1369)),baseline=previous,extra_pins=AUDIO_FILES)
    shared.art(player,slots=SLOTS,race_changes=())
    regression_build(player,server,expected_art)


def regression_build(player,server,expected):
    deck.ROOT=shared.ROOT
    deck.modes('after',player)
    deck.turns('after',player)
    deck.equipment(player)
    shared.movement(player,compare=False)
    checks.ROOT,checks.REV,checks.previous=shared.ROOT,shared.REV,expected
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
