"""Validate the local lobby, game rooms, art, controls and version handoff."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/frontdoor'
MODES=['casual','ranked','zone-control','relay-run','gun-game']


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def check_lobby():
    for side in ('old','new'):
        report=read(side+'/results')
        old=side=='old'
        assert report['reference']==old
        assert set(report['devices'])=={'1280','390','320'}
        for width,d in report['devices'].items():
            assert d['touch']==(width!='1280')
            assert ('Base finish' in d['gear'])!=old
            assert set(d['pictures'])=={'entry','ranked','size','world'}
            for label,digest in d['pictures'].items():
                path=ROOT/side/(width+'-'+label+'.jpg')
                assert sha256(path.read_bytes()).hexdigest()==digest
            assert set(d['modes'])==set(MODES)
            for mode,size in zip(MODES,'12358',strict=True):
                row=d['modes'][mode]
                personal=row['preferred']
                assert personal['mode']=='casual' and personal['world']=='tokyo'
                assert personal['size']==size and personal['archive']=='true'
                live=row['visible']
                assert live['mode']==mode and live['size']==('5' if mode=='ranked' else size)
                objective=mode in ('zone-control','relay-run')
                assert live['world']==('opal-viaduct' if objective else 'tokyo')
                assert all(live[k]==row['restored'][k] for k in ['mode','world','size','fare'])
                back=row['recovered']
                if old:
                    assert back['size']==live['size'] and back['world']==live['world']
                    assert back['archive']==('true' if objective else 'false')
                else:
                    assert back==personal
    rooms=read('new/results')['rooms']
    assert set(rooms)==set(MODES)
    for mode,room in rooms.items():
        size=5 if mode=='ranked' else 1
        assert room['phase']=='playing' and room['mode']==mode
        assert room['teamSize']==size and room['active']==size*2
        assert room['teams'].count('cyan')==room['teams'].count('amber')==size
    assert {row['host'] for row in rooms.values()}=={'touch','keyboard'}
    guest=rooms['zone-control']['guestRecovered']
    assert (guest['size'],guest['world'],guest['mode'])==('8','gyumri','gun-game')
    print('Verified 15 account returns, 24 captures and five active game modes.')


def check_play():
    tests=read('baseline/worlds')
    trial=tests['result']
    assert trial['archive']==read('../gunmetal/player')['sha256']
    assert len(tests['schedules'])==10 and tests['spawnSeatsExposed']==0
    assert {row[0] for row in tests['perWorld']}==set(read('release')['worlds'])
    assert trial['starts']==trial['botPursuits']==384 and trial['rooms']==30
    assert trial['cover']==150 and trial['races']==3072 and trial['botVisits']==2368
    assert tests['wallContactsOnFixedVisits']==0 and tests['maxRoomContactSeconds']<=.45
    assert tests['movingSight']['samples']==2211840
    assert read('baseline/cache')['counts']['transforms']==415800
    poses=read('baseline/poses')
    assert not poses['errors'] and poses['visible']['n']==84 and poses['reduced']['n']==68
    assert poses['blocked']['n']==8 and all(pair==[0,0] for pair in poses['blocked']['ranges'].values())
    rigs=read('switches')
    assert rigs['slots']==list(range(18,39)) and rigs['orderedRoundTrips']==2520
    assert rigs['interpolatedSamples']==22680 and rigs['maxSupportGap']<1e-5
    audio=read('audio')['after']
    assert audio['sha256']['client.js']==read('release')['changedFiles']['client.js']
    rows=audio['checks']
    assert len(rows)==24
    for key in ['fresh','peerLobby','peerMatch','peerIndependent']:
        assert rows[key][:4]==[65,False,False,False] and rows[key][7:10]==[0,0,0]
    for key in ['joined','sameTab','reloaded','returned','resume','manual-return','firstInput']:
        assert rows[key][:4]==[40,False,True,True]
    for key in ['muteRestored','mutedReturn','manualMuted']:
        assert rows[key][:4]==[70,True,True,True]
    assert rows['stepsOnly'][7]==0 and rows['stepsOnly'][9]>0
    assert rows['bedOnly'][7]==3 and rows['bedOnly'][9]==0
    print('Verified prior native map and pose evidence, 2,520 slot returns and 24 audio states.')


def check_build(port):
    release=read('release')
    player,internal=read('player'),read('internal-server')
    assert player['commit']==internal['commit']=='710417af70436207ff861a99e417a807d7df3d49'
    assert len(release['worlds'])==24 and player['worlds']==internal['worlds']==release['worlds']
    assert player['serverSha256']==internal['serverSha256']
    assert set(player['modes'])==set(internal['modes'])==set(MODES)
    assert internal['installationUnchanged'] and internal['internalOnly']
    assert player['servedAssets']==internal['servedAssets']+len(internal['excluded'])
    assert not player['legacyTitlePages'] and not internal['legacyTitlePages']
    assert release['changedFiles'].items()>=read('../gunmetal/assets').items()
    if port:
        def get(path):
            with urlopen(f'http://127.0.0.1:{port}/'+path,timeout=10) as response:
                return response.read()
        assert json.loads(get('health'))['status']=='ok'
        assert {w['key']:w['mapRevision'] for w in json.loads(get('api/worlds'))['worlds']}==release['worlds']
        assert {w['key'] for w in json.loads(get('api/modes'))['modes']}==set(MODES)
    for name,expected in release['changedFiles'].items():
        assert '..' not in name and not name.startswith('/')
        if port:
            assert sha256(get(name)).hexdigest()==expected,name
        else:
            file=ROOT.parents[2]/'work/full-game/PrismYard.Server/wwwroot'/name
            assert sha256(file.read_bytes()).hexdigest()==expected,name
    print('Verified both manifests, 24 world revisions and',len(release['changedFiles']),'client assets.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,help='Also check this loopback game port')
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid port.')
    check_lobby()
    check_play()
    check_build(args.port)
