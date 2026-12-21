"""Verify the compact reloads, room transfers, maps and optional loopback install."""
from argparse import ArgumentParser
import re
from statistics import median
from pathlib import Path
import sys

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
import anchor_transitions
import beacon_check as beacon
import deckview_check as deck
import foyer_check as checks
import ratchet_check as ratchet
import remainder_handoff as handoff
import bridle_pose
import bridle_room
import bridle_worker
import breech_views
import remainder_rooms as rooms
import remainder_scope as scope
import remainder_trigger as trigger
import sable_check as sable
import sidestep_check as shared

ROOT=beacon.ROOT.parent/'bridle'
REV='9f188f0a080ece96378adc9382298d8c437c1220'
CHANGED=[
    "assets/arda/devices/bases/mp5-sd.js",
    "assets/arda/devices/bases/ump-45.js",
    "assets/arda/devices/held-firearm.js",
    "assets/arda/devices/reload-worker.js",
    "loadout-view.js",
    "long-emitter-view.js"
]


def read(name):
    return beacon.read(name,ROOT)


def check_rooms(server,*,checkpoint='bridle'):
    samples=read('rooms')
    assert samples['checkpoint']==checkpoint
    totals=rooms.verify(samples)
    assert totals['shots']==1332 and totals['partialReloads']==34
    result=read('handoff')
    assert result['commit']==server['commit'] and result['sha256']==server['sha256']
    handoff.verify(result)
    assert len(result['returns'])==68
    for original,trial in zip(samples['rows'],result['trials'],strict=True):
        assert all(original[k]==trial[k] for k in ('slot','weapon','capacity','cadenceMs','reloadMs'))
        assert original['timeline'][-1][5:8]==trial['timeline'][-1][5:8]
    checks.transport(server,'wss')
    full=read('wss')
    for trial in full['browser']+full['reload']:
        beacon.timeline(trial,server,True)
    print('Verified two 17-room runs, 68 seat returns and 6 full 8v8 inventories.')


def check_view(player):
    old=beacon.previous('player')
    for label in ('before','after','repeat','isolated'):
        data=read(f'room/{label}/summary')
        shared.proof(data,old if label=='before' else player)
        assert data['reference']==(label=='before')
        bridle_room.verify(data,ROOT/'room'/label)
        streams=[s for row in data['rows'] for s in row['actor']['samples']]
        gaps=sorted(b[0]-a[0] for s in streams for a,b in zip(s,s[1:]))
        draw=sorted(row[6] for s in streams for row in s)
        print(f'{label} frame gaps (ms) {median(gaps):g} / {gaps[int(.95*len(gaps))]} / {max(gaps)}, '
              f'draw p95 {draw[int(.95*len(draw))]/1000:g} ms')
    poses=read('poses/bridle/summary')
    prior=read('poses/anchor/summary')
    bridle_pose.verify(poses,prior)
    for label,data,build in [('anchor',prior,old),('bridle',poses,player)]:
        shared.proof(data,build)
        for name,digest in data['images'].items():
            shared.picture('poses/'+label,name,digest)
    current=read('edges/checks')
    before=read('edges-before/checks')
    breech_views.verify(current,before)
    for label,data,build,pins in [('edges',current,player,read('release')),
                                  ('edges-before',before,old,beacon.previous('release'))]:
        assert data['server']==build['serverSha256']
        assert data['gloves.js']==pins['changedFiles']['assets/arda/devices/gloves.js']
        assert data['samples']==1122 and not data['cuts']
        assert len(data['captures'])==(36 if label=='edges' else 35)
        for name,digest in data['captures'].items():
            shared.picture(label,name+'.webp',digest)
        files=dict(data['modules'])
        files['assets/arda/devices/held-firearm.js']=data['held-firearm.js']
        assert files=={k:pins['changedFiles'][k] for k in CHANGED}
    worker=read('worker')
    shared.proof(worker,player)
    bridle_worker.verify(worker)
    print('Checked the poses, worker failures, race recovery and 71 frames.')


def check_surfaces(player):
    server=player['serverSha256']
    client=read('release')['changedFiles']['loadout-view.js']
    for key in ('cover','cache','race'):
        assert read(key)==dict(beacon.previous(key),server=server),key
    assert read('motion')==dict(beacon.previous('motion'),server=server,client=client)
    assert read('finishes')==dict(beacon.previous('finishes'),client=client)
    skins=read('skins')
    assert skins['server']==server and skins['client']==client
    assert len(skins['finishes'])==210
    for a,b in zip(skins['finishes'],beacon.previous('skins')['finishes'],strict=True):
        assert all(a[k]==b[k] for k in ('slot','id','portrait'))
        for k in ('cyan720','amber720','cyan512','amber512'):
            assert (a[k]!=b[k])==(a['slot'] in (24,26))
    for key in ('matrix','preload','entry'):
        data=read(key)
        assert data['server']==server and len(data['cases'])==8
        if key!='entry':
            assert data['client']==client
        items='samples' if key=='entry' else 'rows'
        for case,prior in zip(data['cases'],beacon.previous(key)['cases'],strict=True):
            assert all(case[k]==prior[k] for k in ('team','scale'))
            assert len(case[items])==21
            for a,b in zip(case[items],prior[items],strict=True):
                assert a['slot']==b['slot'] and a['id']==b['id']
                changed=a['slot'] in (24,26)
                if key=='entry':
                    assert (a['digest']!=b['digest'])==changed
                    continue
                for pose in ('draw','idle'):
                    left,right=a[pose],b[pose]
                    assert (left['hash']!=right['hash'])==changed
                    assert abs(left['area']-right['area']) <= (2 if pose=='draw' else 0)
                    assert left['box']==right['box'] and left['clear']==right['clear']
    print('Verified 210 finishes, portraits, all slots at entry, draw and rest.')


def check_game(player,server):
    for key,verify,total in [('scope',scope.verify,16),('trigger',trigger.verify,8),
                             ('auto',ratchet.verify_fire,12),('sound',ratchet.verify_sound,2)]:
        data=read(key+'/summary')
        shared.proof(data,player)
        verify(data)
        sable.images(data,key,total)
    deck.modes('after',player)
    deck.turns('after',player)
    deck.equipment(player)
    shared.movement(player,compare=False)
    checks.check_rejoin(player,'rejoin')
    current=read('https')
    assert current['sha256']==server['sha256'] and current['commit']==REV
    for key in ('loopbackOnly','https','localSmtp','codeVerified','linkVerified','secureHttpOnly'):
        assert current[key]
    events=current['match']['returns']
    assert sorted(row['team'] for row in events)==['amber','cyan']
    for row in events:
        anchor_transitions.verify_transitions(row)
    current,baseline=read('worlds'),beacon.previous('worlds')
    for report,build in ((current,player),(baseline,beacon.previous('player'))):
        assert report.pop('archive')==build['archive']
        result=report['result']
        assert result.pop('archive')==build['sha256']
        assert result.pop('server')==build['serverSha256']
        assert result.pop('commit')==build['commit']
        for trace in ('movement','pursuits'):
            assert re.fullmatch('[a-f0-9]{64}',result.pop(trace))
        assert result.pop('runtimeSeconds')['total']>0
        assert report['columns'][-1]=='meshBuildMs'
        assert all(row.pop()>=0 for row in report['perWorld'])
    assert current==baseline
    print('Checked the AWP, AK-47, 21 slots on both teams, five modes, 384 pursuits and 24 maps.')


def run(port):
    shared.ROOT=checks.ROOT=deck.ROOT=ROOT
    shared.REV=checks.REV=REV
    shared.previous=checks.previous=beacon.previous
    player,server=shared.release(port,predecessor='bce2b220d958b0f91f9ea4c6cfe095ad8f75bf33',
                                 models=(),controls=CHANGED,expected_pins=64)
    release=read('release')
    old=beacon.previous('release')['changedFiles']
    pins=release['changedFiles']
    assert not release['serverChanges'] and set(pins)==set(old)
    assert {k for k in pins if pins[k]!=old[k]}==set(CHANGED)
    check_surfaces(player)
    check_rooms(server)
    check_view(player)
    check_game(player,server)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
