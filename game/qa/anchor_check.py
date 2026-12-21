"""Verify tab return behavior, private players, inventory and recovery from the Anchor evidence."""
from argparse import ArgumentParser
from pathlib import Path
import sys

GAME=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(GAME/'qa'))
import anchor_inputs
import anchor_inventory
import anchor_rollback
import anchor_transitions
import ratchet_check as ratchet
import sable_check as sable
import sidestep_check as shared
import tumbler_check as tumbler

ROOT=GAME/'verification/arda-worlds/anchor'
REV='ec8e059ea8d01cf5046cc7fa6f1d727abb5cfa12'
PARENT='cca723f3c42ad4646952e156da291cf82381cafc'


def previous(name):
    return shared.read('../ratchet/'+name)


def check_tabs(player):
    for side,build in [('before',previous('player')),('after',player)]:
        folder=side+'/tabs'
        data=shared.read(folder+'/summary')
        shared.proof(data,build)
        assert data['reference']==(side=='before')
        anchor_inputs.verify(data)
        sable.images(data,folder,12)
        cover=shared.read('cover') if side=='after' else previous('cover')
        for name,value in cover['pictures'].items():
            shared.picture(side,name,value)
    for key,verify,count,world in [('holds',ratchet.verify_fire,12,'depot'),('sound',ratchet.verify_sound,2,'yerevan')]:
        folder='after/'+key
        data=shared.read(folder+'/summary')
        shared.proof(data,player)
        assert not data['reference'] and data['world']==world and data['sound']==[65,False,False,False]
        verify(data)
        sable.images(data,folder,count)
    print('Checked four repeat activations, eight deliberate resumes and both audio profiles.')


def check_reload(server):
    # Compare all private rehearsal fields except the measured transition traces.
    baseline=None
    for name in ['https','https-repeat','https-pressure','https-regression']:
        report=shared.read(name)
        assert report['commit']==REV and report['sha256']==server['sha256']
        rows=report['match'].pop('returns')
        assert sorted(r['team'] for r in rows)==['amber','cyan']
        for row in rows:
            anchor_transitions.verify_transitions(row)
        if baseline is not None:
            assert report==baseline
        baseline=report
    for name in ('before/solo','before/parallel-1','before/parallel-2','before/parallel-3'):
        data=shared.read(name)
        assert data['commit']==previous('internal-server')['commit']
        assert data['sha256']==previous('internal-server')['sha256']
        assert len(data['match']['returns'])==2
        for row in data['match']['returns']:
            anchor_transitions.verify_transitions(row)
    diagnostic=shared.read('stall')
    assert diagnostic['commit']==REV and diagnostic['sha256']==server['sha256']
    anchor_transitions.verify_stall(diagnostic)
    departure=shared.read('departure')
    assert departure['team']=='cyan'
    t=departure['timing']
    peer=t['peer']['states']
    assert len(peer)==9 and peer[:4]==t['observer']['states']
    assert peer[3]['pose']==[True,True,1,11,24,0]
    assert peer[4]['pose']==[False,True,1,11,24,0] and peer[5]['pose'] is None
    assert peer[4]['serverMs']>=max(t[k]['serverMs'] for k in ('actor','observer'))
    assert peer[5]['serverMs']-peer[4]['serverMs']==2
    print('Checked both reload perspectives, the unload frame and a separate synthetic stall.')


def run(port):
    shared.ROOT,shared.REV,shared.previous=ROOT,REV,previous
    player,server=shared.release(port,predecessor=PARENT,models=(),controls=('client.js',),expected_pins=64)
    release=shared.read('release')
    assert release['serverChanges']=={}
    old=previous('release')['changedFiles']
    assert {k for k,v in release['changedFiles'].items() if v!=old[k]}=={'client.js'}
    assert shared.read('media')['art']['imageManifestSha256']==previous('media')['art']['imageManifestSha256']
    anchor_inventory.check()
    anchor_rollback.verify(shared.read('recovery'),['ratchet','anchor'])
    print('Verified 10 Ranked profiles, three recoveries and same-origin sound.')
    check_tabs(player)
    check_reload(server)
    tumbler.regression_inputs(player)
    assert shared.read('room')==dict(previous('room'),server=player['serverSha256'])
    shared.finish_views(player,slots=(),race_changes=())
    tumbler.regression_build(player,server,previous)
    tumbler.checks.check_rejoin(player,'rejoin-repeat')
    for name in ('wss-repeat','wss-pressure'):
        followup=shared.read(name)
        original=shared.read('wss')
        assert followup['controls']==original['controls']
        assert followup['reload'][1:]==original['reload'][1:]
        if name=='wss-repeat':
            assert followup['reload']==original['reload']
        tumbler.checks.transport(server,name)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
