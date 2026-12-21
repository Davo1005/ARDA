"""Run Continuity checkpoint QA without browser dependencies. Requires Python 3.10+."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
REPORT = GAME/'verification/arda-worlds/continuity'
SERVER = GAME/'work/full-game/PrismYard.Server'


def read(name):
    return json.loads((REPORT/(name+'.json')).read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(url, archive):
    release = read('release')
    worlds = release['worlds']
    assert len(worlds)==24
    for path,expected in release['sources'].items():
        assert digest((SERVER/path).read_bytes())==expected,path
    for path,expected in release['evidence'].items():
        assert digest((REPORT/path).read_bytes())==expected,path
    server=release['serverSha256']
    summary=read('regression')
    assert summary['assembly']==server
    for source,key in [('stride/movement/movement.json','movement'),('roundtrip/chase/chase.json','chase')]:
        raw=(REPORT.parent/source).read_bytes()
        assert digest(raw)==summary[key]
        data=json.loads(raw)
        if key=='movement':
            assert set(data)==set(summary['fieldsChecked'])|{'sectors','assemblies'}
            assert (data['spawnJumps'],data['walks'],data['saved'])==(3840,22,98)
        else:
            assert data['pursuit']['arrived']==384 and len(data['rooms'])==30
    changed={k for k,v in worlds.items() if summary['previousRevisions'][k]!=v}
    assert changed==set(summary['changedRevisions']) and len(changed)==11
    assert summary['series']['quickReady'] and summary['series']['passXP']['reset']==[50,50]
    ranked=read('ranked/report')
    assert ranked['server']==server and ranked['client']==release['changedFiles']['client.js']
    assert ranked['roster']==ranked['reloaded']==ranked['reconnect']['profiles']==10
    assert ranked['checkpoints']==17 and ranked['reconnect']['leaderRestored']
    assert read('pose/measurements')['after']['renderer']==release['changedFiles']['world-renderer.js']
    for label in ('before','after','timeout'):
        trial=read('interval/'+label)
        assert trial['server']==(summary['previous'] if label=='before' else server)
        observed=trial['checks']
        assert observed['reserved']['held']==1
        for name,row in observed.items():
            assert digest((REPORT/'interval'/(label+'-'+name+'.jpg')).read_bytes())==row['photo']
        if label=='before':
            assert observed['continued']['round']==1 and not observed['continued']['sameMatch']
        else:
            assert observed['reserved']['disabled'] and observed['attempt']['sent']==0
            assert observed['attempt']['sameRound'] and observed['attempt']['history']==1
            if label=='after':
                assert observed['restored']['button']=='Next round'
                assert observed['continued']['round']==2 and observed['continued']['sameMatch']
            else:
                assert not observed['expired']['disabled'] and observed['waiting']['phase']=='waiting'
    rooms=read('interval/rooms')
    assert rooms['assembly']==server and {r['mode'] for r in rooms['cases']}=={'casual','gun-game'}
    for room in rooms['cases']:
        assert len(room['states'])==16 and len(room['trials'])==2
        for sample in room['trials']:
            assert sample['sameTeamAndRound'] and sample['interruptedReloadCancelled']
            assert sample['confirmedReloadAndFirstShot'] and sample['receivingPeers']==16
    print('Matched sources, photographs, five game modes, seat returns and movement records.')
    preview=read('distribution/verification')
    assert preview['worlds']==worlds and preview['servedAssets']==1243
    if archive:
        assert archive.stat().st_size==preview['bytes']
        assert digest(archive.read_bytes())==preview['sha256']
        print('Matched the tested Windows ZIP.')
    upgrade=read('distribution/upgrade')
    assert upgrade['current']==preview['commit']
    assert all(upgrade[k] for k in ('retainedAccount','restoredAccount',
                                    'installationsUnchanged','backupUnchanged'))
    replay=read('distribution/archive-play')
    assert replay['assembly']==preview['serverSha256']
    assert replay['commit']==preview['commit'] and replay['archiveSha256']==preview['sha256']
    assert replay['installationUnchanged'] and len(replay['cases'])==2
    for recorded,archived in zip(rooms['cases'],replay['cases'],strict=True):
        assert archived['mode']==recorded['mode']
        assert archived['finalSequences']==recorded['finalSequences']
        assert sum(archived['finalSequences'])==104 and len(archived['trials'])==2
    rehearsal=read('distribution/no-film')
    assert rehearsal['commit']==preview['commit'] and rehearsal['worlds']==worlds
    assert rehearsal['registrationAndReload'] and rehearsal['trailerRequests']==0
    assert len(rehearsal['missing404'])==20 and rehearsal['servedAssets']==1238
    print('Verified archived play, rollback and the isolated film removal test.')
    if url:
        def get(path):
            return urlopen(url.rstrip('/')+'/'+path,timeout=10).read()
        assert json.loads(get('health'))['status']=='ok'
        assert {w['key']:w['mapRevision'] for w in json.loads(get('api/worlds'))['worlds']}==worlds
        for path,expected in release['changedFiles'].items():
            assert digest(get(path))==expected,path
        print('Matched 24 map versions and client assets on',url)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    if not __debug__:
        parser.error('Do not disable assertions.')
    parser.add_argument('--archive',type=Path,help='Optional original ZIP to compare')
    args=parser.parse_args()
    check(args.url,args.archive)
