"""Validate the two rifle models, magazine feedback and touches held across rounds."""
from argparse import ArgumentParser
from pathlib import Path
import sys

GAME = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(GAME/'qa'))
import sidestep_check as shared
import deckview_check as deck
import foyer_check as checks

ROOT=GAME/'verification/arda-worlds/lockback'
REV='07e8d23bccb3d680fc0b15dfcbc6bc0c574c345c'
PARENT='27c211c34a7210a00acb0a07039fcb0ceb886691'
SLOTS=(22,29)


def previous(name):
    return shared.read('../sidestep/'+name)


def verify_round(report):
    reference=report['reference']
    assert sorted(t['team'] for t in report['teams'])==['amber','cyan']
    cases=('auto','reload','crouch-primary','crouch-secondary','jump-primary','jump-secondary')
    leaked=0
    for trial in report['teams']:
        assert [r['kind'] for r in trial['rows']]==list(cases)
        for row in trial['rows']:
            kind=row['kind']
            before=row['before']
            reset=row['reset']
            released=row['released']
            count=before['held']
            assert count==reset['held'] and released['held']==0 and row['blur']==0
            assert reset['slot']==released['slot']==19 and released['fresh']
            assert reset['ammo']==released['ammo'] and reset['ammo'][:2]==[12,24]
            assert row['freshAmmo']==[11,24,reset['ammo'][2]+1]
            assert row['quiet']==[[],[]]
            assert not any(released[k] for k in ('reloading','zoom','reticle','running','pad'))
            assert not any(reset[k] for k in ('reloading','zoom','reticle','running','pad','low','lowButton'))
            assert reset['grounded'] and reset['fresh']
            if kind=='auto':
                assert count==2 and before['running'] and before['pad'] and before['ammo'][2]>=2
                assert ['pointerdown','use-device',False,False] in row['edges']
                assert ['pointerup','use-device',False,True] in row['edges']
            elif kind=='reload':
                assert count==0 and before['slot']==27
                assert before['reloading'] and before['zoom'] and before['reticle']
                assert before['ammo'][:2]==[4,10]
            else:
                action,edge=kind.split('-')
                primary=edge=='primary'
                assert count==(1 if primary else 2) and before['running']!=primary
                assert ['pointerdown','touch-'+action,primary,False] in row['edges']
                assert ['pointerup','touch-'+action,primary,True] in row['edges']
            if reference and kind not in ('auto','reload'):
                leaked+=1
                if kind.startswith('jump'):
                    assert row['commands']==['jump'] and not released['grounded']
                else:
                    assert set(row['commands'])=={'crouch'}
                    assert released['lowButton'] and released['low']
            else:
                assert not row['commands'],(trial['team'],kind,row['commands'])
                assert released['where']==reset['where'] and released['grounded']
                assert not released['lowButton'] and not released['low']
    assert leaked==(8 if reference else 0)
    print('Verified 12 transitions with',leaked,'stale releases and 12 successful fresh taps.')


def verify_magazines(data):
    reference=data['reference']
    assert [row['slot'] for row in data['rows']]==list(SLOTS)
    for row,(team,n,duration) in zip(data['rows'],[('cyan',14,1320),('amber',15,1270)],strict=True):
        assert row['label']==f"{team}-{row['slot']}" and row['capacity']==n
        assert row['samePeerCues'] and row['shots']==3*n and row['dry']==3
        redundant=3 if reference else 0
        assert row['whileReloading']==redundant
        shots=['pulse']*n
        assert row['cues']==(shots+['long-reload-complete']+shots+
                             ['long-empty','long-reload-complete']+shots+['long-empty']*3)
        attempts=[]
        for mag in range(3):
            attempts.extend(['pulse',n-i,(2-mag)*n,False,mag*n+i] for i in range(n))
            if mag==0:
                attempts.append(['reload',0,2*n,False,n])
            elif mag==1:
                attempts.append(['pulse',0,n,False,2*n])
                attempts.extend([['pulse',0,n,True,2*n]]*redundant)
        assert row['actions']==attempts+[['pulse',0,0,False,3*n]]*3
        states=row['states']
        assert states['empty']['ammo']==[0,2*n,n] and states['empty']['hint']=='Tap reload'
        assert states['loaded1']['ammo']==[n,n,n] and states['loaded2']['ammo']==[n,0,2*n]
        end=states['dry']
        assert end['ammo']==[0,0,3*n] and end['empty']==4 and end['hint']=='Empty'
        assert end['started']==end['completed']==2 and not end['touch']
        assert 0<states['manual']['remaining']<states['early']['remaining']
        for name,s in states.items():
            assert s['team']==team and s['slot']==row['slot'] and not s['outside'] and not s['blocked']
            assert s['reloading']==(name in ('early','manual','repeated'))
            assert s['markEmpty']==(not reference and not s['ammo'][0] and not s['reloading'])
            if s['reloading'] and not reference:
                target=1-s['remaining']/duration
                assert 0<=target<1 and s['hint']=='Reloading' and s['reloadDisabled']=='true'
                assert s['progress'].endswith('%') and abs(float(s['progress'][:-1])-100*target)<.11
                assert s['barHeight']>0 and abs(s['barWidth']-target*s['buttonWidth'])<1
            else:
                assert not s['progress'] and not s['barWidth']


def transitions(player):
    for folder,build in [('before',previous('player')),('after',player)]:
        for name,key,verify in [('round','teams',verify_round),('reload','rows',verify_magazines)]:
            data=shared.read(folder+'/'+name)
            shared.proof(data,build)
            assert data['reference']==(folder=='before')
            assert data['world']=='harbor' and data['sound']==[65,False,False,False]
            verify(data)
            for row in data[key]:
                assert len(row['images'])==4
                for filename,digest in row['images'].items():
                    shared.picture(folder,filename,digest)
    report=shared.read('after/reload')
    assert report['beforeCommit']==previous('player')['commit']
    shared.picture('after','reload.webp',report['comparison'])
    print('Verified 12 resets, 87 shots, four reloads and eight empty cues per build.')


def expected_art(key, *, slots=SLOTS, baseline=previous, clearance_slot=None):
    # Only accept new hip and idle render digests for the models in this pair. The rest of
    # the pose, clipping, room, feedback and timing checks still use the previous release.
    old=baseline(key)
    if key not in ('actions','edges','weapons'):
        return old
    now=shared.read(key)
    if key=='actions':
        for slot in map(str,slots):
            assert old['rest'][slot]!=now['rest'][slot]
            old['rest'][slot]=now['rest'][slot]
    elif key=='edges':
        changed=set()
        for orig,current in zip(old['rows'],now['rows'],strict=True):
            if orig['slot'] in slots:
                assert current['hip']!=orig['hip']
                changed.add(orig['slot'])
                orig['hip']=current['hip']
                if orig['slot']==clearance_slot:
                    # At every tested size the revised frame leaves more space
                    # between the reticle and the nearest edge of the pistol.
                    assert 0<current['clear']-orig['clear']<1 and current['clear']>=12
                    orig['clear']=current['clear']
        assert changed==set(slots)
    else:
        for mode in ('normal','reduced'):
            assert old[mode]['rest']!=now[mode]['rest']
            old[mode]['rest']=now[mode]['rest']
    return old


def verify_pistol_mesh(name,old_base,old_finish,new_base,new_finish):
    # Artwork follows the new slide contours, so the painted layer also
    # changes topology. Compare both meshes against the reviewed renders.
    expected={
        'Five-SeveN':((695,2770),(1406,5730),(1296,5252),(2025,8308)),
        'P250':((672,2740),(1172,4742),(1324,5385),(1841,7468)),
    }
    parts=(old_base,old_finish,new_base,new_finish)
    assert all(part['name']==name for part in parts)
    assert tuple((part['faces'],part['vertices']) for part in parts)==expected[name]


def verify_models(*, models=((22,'AUG',1374),(29,'FAMAS',1391)), baseline=previous, extra_pins=()):
    old=baseline('release')['changedFiles']
    pins=shared.read('release')['changedFiles']
    assert old.keys() | set(extra_pins)==pins.keys()
    assert sorted(k for k in pins if old.get(k)!=pins[k])==sorted(shared.read('media')['recheck']['changedWebFiles'])
    art=shared.read('after/rifles')['art']
    before=shared.read('before/rifles')['art']
    assert set(art)==set(before)=={f'{kind}-{slot}' for kind in ('base','painted') for slot,_,_ in models}
    for slot,name,faces in models:
        base,painted=f'base-{slot}',f'painted-{slot}'
        assert art[base]['name']==art[painted]['name']==name
        assert art[base]['faces']==faces
        if name in ('Five-SeveN','P250'):
            verify_pistol_mesh(name,before[base],before[painted],art[base],art[painted])
        elif name=='Desert Eagle':
            # The overlay is triangulated against the slide and changes with it.
            assert before[base]['faces']==807
            assert (before[painted]['faces'],art[painted]['faces'])==(1841,2343)
            assert (before[painted]['vertices'],art[painted]['vertices'])==(7521,9571)
        else:
            assert art[painted]['faces']-faces==before[painted]['faces']-before[base]['faces']
    ref,worker=shared.read('still'),shared.read('latency')
    assert ref['mainThread'] and ref['reference'] and len(ref['trials'])==1
    for field in ('server','client','firearm','chrome','waitMs'):
        assert ref[field]==worker[field]
    # Only the first trial and reduced-motion run record pixel samples.
    # Later passes vary the visit order to collect timing data.
    for baseline,tested in [(ref['trials'][0],worker['trials'][0]),(ref['reduced'],worker['reduced'])]:
        assert len(baseline)==8
        for original,render in zip(baseline,tested,strict=True):
            assert not any(original['worker'].values())
            for field in ('slot','id','width','scale','pixels'):
                assert original[field]==render[field]


def main(port):
    shared.ROOT,shared.REV,shared.previous=ROOT,REV,previous
    player,server=shared.release(port,predecessor=PARENT,models=('aug','famas'))
    verify_models()
    transitions(player)
    shared.art(player,slots=SLOTS,race_changes=())
    deck.ROOT=ROOT
    deck.modes('after',player)
    deck.turns('after',player)
    deck.equipment(player)
    shared.movement(player,compare=False)
    print('Verified both teams, 42 selections, 96 layouts, 24 rotations and 24 rapid switches.')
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
    main(args.port)
