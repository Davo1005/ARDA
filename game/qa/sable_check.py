"""Recheck Sable models, authoritative respawns, touch switching and paired builds."""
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

ROOT=GAME/'verification/arda-worlds/sable'
REV='f6df8255d09dcadfe6282450fd0cd2fec12305d9'
PARENT='516e309895fb47caa520061811f57eb928c34e09'
SLOTS=(24,23)


def previous(name):
    return shared.read('../lockback/'+name)


def expected_art(key):
    return controls.expected_art(key,slots=SLOTS,baseline=previous,clearance_slot=23)


def verify_return(report):
    delay=report['delayMs']
    assert sorted(t['team'] for t in report['teams'])==['amber','cyan']
    for trial in report['teams']:
        assert [r['kind'] for r in trial['rows']]==(['respawn'] if delay else ['respawn','return'])
        for row in trial['rows']:
            assert row['sameSeats'] and row['sameRound']
            assert row['rotated']==(row['kind']=='return')
            assert row['before']['held']==row['clear']['held']==row['guard']['held']==3
            assert row['peerHeld']['running'] and row['before']['pad']
            assert not row['messages'] and row['quiet']==[[],[]]
            end=row['released']
            assert not end['held'] and end['where']==row['peerPosition']
            for control,primary in [('touch-stick',True),('touch-crouch',False),('use-device',False)]:
                assert ['pointerdown',control,primary,False] in row['touches']
                assert ['pointerup',control,primary,True] in row['touches']
            for key in ('guard','released'):
                assert not any(row[key][k] for k in ('running','low','lowButton','pad','zoom','reticle'))
                assert row[key]['ammo']==row['clear']['ammo']
            if row['kind']=='respawn':
                assert end['ammo'][:2]==[12,24]
                drift=sum((x-y)**2 for x,y in zip(row['spawn'],end['where']))**.5
                print(trial['team'],'delay',delay,'post-respawn displacement',round(drift,4))
                if delay and report['reference']:
                    assert drift>.2
                elif not report['reference']:
                    assert drift<.001
            loaded,reserve,seq=end['ammo']
            assert row['freshAmmo']==[loaded-1,reserve,seq+1]


def verify_switch(report):
    ref=report['reference']
    assert sorted(r['label'] for r in report['rows'])==['amber','cyan']
    for row in report['rows']:
        assert row['retainedCrouch'] and row['retainedPad'] and row['samePeerCues']
        assert row['staleReload']==(2 if ref else 0) and row['staleScope']==ref
        assert row['cues']==['pulse','pulse','long-reload-complete','pulse','pulse']
        assert [a[0] for a in row['actions']]==['pulse']*2+['reload']*(3 if ref else 1)+['pulse']*2
        states=row['states']
        for name in ('primary','reload'):
            assert states[name]['slot']==23 and states[name]['ammo']==[7,16,2]
            assert states[name]['reloading']==ref
        assert states['fresh-reload']['reloading'] and states['loaded']['ammo']==[8,15,2]
        assert states['fire']['ammo']==[8,15,3] and states['fresh-fire']['ammo']==[7,15,4]
        assert states['scope']['scope']==ref and states['fresh-scope']['scope']
        if not ref:
            assert states['rack']['slot']==23 and not states['rack']['reloading']
            assert states['rack']['ammo']==[7,15,4]


def verify_rack(report):
    ref=report['reference']
    assert sorted(r['team'] for r in report['rows'])==['amber','cyan']
    for row in report['rows']:
        for sample,(slot,moving) in zip(row['samples'],[(24,False),(23,True)],strict=True):
            assert sample['target']==slot and sample['sprint']==moving
            assert sample['opened']!=ref and sample['closed']
            assert sample['focus']=='arena-view' and not sample['shots']
            assert sample['slot']==(47-slot if ref else slot)
            assert sample['picks']==([] if ref else [slot])
            keys=['loadout-toggle']+([] if ref else [str(slot)])
            assert sample['edges']==[[t,k,False] for k in keys for t in ['pointerdown','pointerup']]


def images(data,folder,count):
    rows=data.get('rows',data.get('teams'))
    pictures={file:stamp for row in rows for file,stamp in row['images'].items()}
    assert len(pictures)==count
    for filename,digest in pictures.items():
        shared.picture(folder,filename,digest)
    if 'comparison' in data:
        shared.picture(folder,'comparison.webp',data['comparison'])


def touch(player):
    for side,build in [('before',previous('player')),('after',player)]:
        for key,verify,count in [('return',verify_return,10),('delay',verify_return,4),
                                 ('switch',verify_switch,8),('rack',verify_rack,4)]:
            path=side+'/'+key
            data=shared.read(path+'/summary')
            shared.proof(data,build)
            assert data['sound']==[65,False,False,False] and data['reference']==(side=='before')
            assert data['world']==('depot' if key in ('return','delay') else 'harbor')
            assert data.get('delayMs',0)==(295 if key=='delay' else 0)
            verify(data)
            images(data,path,count)
    data=shared.read('after/legacy/summary')
    shared.proof(data,player)
    assert data['delayMs']==295 and not data['reference']
    verify_return(data)
    images(data,'after/legacy',4)
    earlier=previous('player')
    mix=data['mixedAssets']
    assert mix['clientCommit']==earlier['commit'] and mix['clientArchiveSha256']==earlier['sha256']
    assert mix['clientInventorySha256']==earlier['inventorySha256']
    assert len(mix['clients'])==4
    for client in mix['clients']:
        assert client['seenTimeMs'] and client['pulses'] and not client['seenSpawn']
        assert not client['missing'] and client['distinctAssets']>=530
    swap=shared.read('after/switch/summary')
    assert swap['beforeCommit']==previous('player')['commit']
    controls.verify_round(shared.read('after/round/summary'))
    controls.verify_magazines(shared.read('after/mag/summary'))
    for name in ('round','mag'):
        data=shared.read(f'after/{name}/summary')
        shared.proof(data,player)
        assert not data['reference']
        images(data,'after/'+name,8)
    print('Verified both teams changing weapons, respawning, reconnecting and reloading.')


def run(port):
    shared.ROOT,shared.REV,shared.previous=ROOT,REV,previous
    player,server=shared.release(port,predecessor=PARENT,models=('desert-eagle','mp5-sd'),
                                 controls=('client.js','loadout-hud.js','movement-stance.js'))
    native=shared.read('release')['serverChanges']
    assert set(native)=={'ClientCommand.cs','GameRoom.cs','GameRoom.Devices.cs','Player.cs'}
    for name,stamp in native.items():
        assert sha256((checks.WEB.parent/name).read_bytes()).hexdigest()==stamp
    touch(player)
    controls.verify_models(models=((24,'MP5-SD',1393),(23,'Desert Eagle',1302)),baseline=previous)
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
