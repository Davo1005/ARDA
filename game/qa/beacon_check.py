"""Validate the Anchor rerun and its partial-magazine regression offline or against the live player."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
import anchor_check as anchor
import anchor_transitions
import beacon_input
import beacon_magazine
import beacon_rebuild
import deckview_check as deck
import foyer_check as checks
import ratchet_check as ratchet
import sable_check as sable
import sidestep_check as shared

ROOT=anchor.ROOT.parent/'beacon'


def read(name,folder=ROOT):
    return json.loads((folder/(name+'.json')).read_bytes())


def previous(name):
    return read(name,anchor.ROOT)


def timeline(trial,server,exhaust):
    assert trial['sha256']==server['sha256'] and trial['commit']==server['commit']
    assert trial['loopbackOnly'] and trial['restart'] and trial['verifiedProfiles']==18
    assert trial['exhaust'] is exhaust and trial['room']==dict(
        world='gyumri',perTeam=8,clients=16,deflate=15,matchingSnapshots=2,acceptedShots=16)
    shots=trial['volleys']
    assert 9<=shots<=36 and trial['shots']==16*shots
    assert all(1<=m['startVolley']<m['endVolley']<=shots for m in trial['returns'])
    # List the expected third load independently of the driver's transfer logic.
    expected=[(0,12,24,0)]
    for i in range(1,shots+1):
        if i in (10,19,28):
            expected.append({10:(9,12,15,1),19:(18,12,6,2),28:(27,9,0,3)}[i])
        reloads=(i-1)//9
        reserve=(24,15,6,0)[reloads]
        expected.append((i,36-i-reserve,reserve,reloads))
    if exhaust:
        assert shots==36 and len(expected)==40
    last=last_shot=None
    for row,required in zip(trial['timeline'],expected,strict=True):
        assert tuple(row[k] for k in ('volley','loaded','reserve','reloads'))==required
        assert row['peers']==16 and row['frames']>=16
        assert 0<=row['waitMs']<12000 and 0<=row['maxGapMs']<=row['serverMs']
        assert 0<=row['bufferMs']<=row['serverMs']-(last['serverMs'] if last else 0)
        if last:
            if row['volley']==last['volley']:
                assert row['serverMs']-last['serverMs']>=1200
            else:
                if last_shot is not None:
                    assert row['serverMs']-last_shot>=220
                last_shot=row['serverMs']
        last=row


def diagnosis(server):
    old,new,steady=map(read,['original','corrected','partial'])
    for data in (old,new,steady):
        assert data['loopbackOnly'] and data['diagnostic']
        assert data['commit']==server['commit'] and data['sha256']==server['sha256']
    for data in (old,new):
        assert abs(data['actualChromeMs']+data['completionDelayMs']-18000)<=1
        assert data['completionDelayMs']>0 and data['chrome']['returns']==64
        assert data['chrome']['roundStable'] and data['chrome']['proofRotation']
    assert old['lines']=={'exercise':50,'common':261}
    assert old['error']=='Timed out waiting for a common snapshot'
    assert old['volley']==27 and old['loaded']==12 and old['index']==0
    assert old['activeCount']==16 and not old['heldCount'] and old['phase']=='playing'
    assert old['histogram']==[[27,9,0,False,True,3,16]]
    assert set(new['currentScripts'])==set(old['archivedScripts'])=={'handback_wss','crossing_wss','handback_browser'}
    for name,stamp in new['currentScripts'].items():
        body=(QA/(name+'.py')).read_bytes().replace(b'\r\n',b'\n')
        assert sha256(body).hexdigest()==stamp
        assert (old['archivedScripts'][name]==stamp)==(name=='handback_browser')
    timeline(new['run'],server,False)
    assert new['run']['volleys']==36 and new['run']['returns']==[dict(new['chrome'],startVolley=1,endVolley=36)]
    assert steady['teamSize']==8 and steady['clients']==16 and steady['deflate']==15
    assert steady['windowSeconds']==12 and len(steady['shots'])==27
    for i,r in enumerate(steady['shots']):
        assert r['volley']==i+1 and r['reloads']==i//9
        assert (r['loaded'],r['reserve'])==(11-i%9,24-9*(i//9))
    assert [(r['volley'],r['loaded'],r['reserve'],r['ready']) for r in steady['reloads']]==[
        (9,12,15,16),(18,12,6,16),(27,9,0,16)]
    for seat,r in zip(range(16),steady['observations'],strict=True):
        assert r['seat']==seat and r['deflate']==bool(seat) and not r['oldMatches']
        assert r['observed']>1 and r['first']>=steady['reloads'][-1]['serverMs']
        assert r['last']-r['first']+r['maxDeltaMs']>=12000
    print('Reproduced the obsolete 12-round expectation, verified 9+0 and all 576 shots.')


def rerun(player,server):
    beacon_rebuild.verify(read('rebuild'),{k:previous(k) for k in beacon_rebuild.LABELS})
    baseline=None
    for data in [read('https'),previous('https')]:
        rows=data['match'].pop('returns')
        assert sorted(r['team'] for r in rows)==['amber','cyan']
        for row in rows:
            anchor_transitions.verify_transitions(row)
        if baseline is not None:
            assert data==baseline
        baseline=data
    current=read('worlds')
    baseline=previous('worlds')
    for data in (current,baseline):
        assert data['columns'][-1]=='meshBuildMs'
        assert all(row.pop()>=0 for row in data['perWorld'])
        assert data['result'].pop('runtimeSeconds')['total']>0
    assert current==baseline and read('cover')==previous('cover') and read('motion')==previous('motion')
    for name,verify,count in [('magazine',beacon_magazine.verify,8),('input',beacon_input.verify,12),
                              ('auto',ratchet.verify_fire,12),('sound',ratchet.verify_sound,2)]:
        data=read(name+'/summary')
        shared.proof(data,player)
        verify(data)
        sable.images(data,name,count)
    repeat=read('repeat')
    shared.proof(repeat,player)
    beacon_input.verify(repeat)
    assert repeat!=read('input/summary')
    deck.ROOT=ROOT
    deck.modes('after',player)
    deck.turns('after',player)
    deck.equipment(player)
    shared.movement(player,compare=False)
    checks.check_rejoin(player,'rejoin')
    print('Confirmed both ZIPs, two teams, six stalls twice, M4A4 dry fire, scope, touch and 24 maps.')


def run(port):
    anchor.run(port)
    player,server=previous('player'),previous('internal-server')
    shared.ROOT=checks.ROOT=ROOT
    shared.REV=checks.REV=anchor.REV
    checks.previous=previous
    diagnosis(server)
    assert read('exhaust')['controls']==read('wss')['controls']
    runs=[]
    for name in ('wss','exhaust'):
        checks.transport(server,name)
        report=read(name)
        for trial in report['browser']+report['reload']:
            timeline(trial,server,name=='exhaust')
            assert trial['timeline'] not in runs
            runs.append(trial['timeline'])
    trace=[[r[k] for k in ('volley','loaded','reserve','reloads','serverMs')]
           for r in read('exhaust')['browser'][0]['timeline']]
    page=(ROOT/'index.html').read_text('utf8')
    assert 'const trace='+json.dumps(trace,separators=(',',':'))+'\n' in page
    rerun(player,server)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
