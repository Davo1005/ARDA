"""Check Sightline's packaged gameplay records, native contact replays and live client files."""
from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import urlopen

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
from CoalclayContact import run as contact

ROOT=QA.parent/'verification/arda-worlds/sightline'
WEB=QA.parent/'work/full-game/PrismYard.Server/wwwroot'
REV='5ca5b6c84df314c982f6fe7708511744aeda9bf3'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_motion(player):
    old,new=[read(f'{side}/checks') for side in ('before','after')]
    for side,report,receipt,release in [('before',old,read('../threshold/player'),read('../threshold/release')),
                                       ('after',new,player,read('release'))]:
        assert report['server']==receipt['serverSha256']
        assert report['client']==release['changedFiles']['loadout-view.js']
        assert report['mapRevision']==player['worlds']['gyumri']
        for mode in ['no-preference','reduce']:
            result=report[mode]
            count=7 if side=='after' and mode=='no-preference' else 1
            assert result['poses']=={str(i):count for i in range(18,39)}
            assert result['launches']==68 and result['maxTipErrorPx']<.001
        for key,value in report['captures'].items():
            assert digest(ROOT/side/(key+'.webp'))==value
    assert old['captures'].keys()==new['captures'].keys() and len(new['captures'])==9
    for key,d in new['captures'].items():
        assert (old['captures'][key]==d)==(key in ('19-idle','19-settled'))
    assert new['captures']['19-idle']==new['captures']['19-settled']
    r=new['room']
    assert r['sprintKnife']['sprinting'] and r['sprintKnife']['moveScale']==1.18
    assert r['crouchWins']['crouching'] and not r['crouchWins']['sprinting']
    assert r['touchdown']['landingSequence']==r['jump']['landingSequence']+1
    assert r['cancelled']['loaded']==11 and not r['cancelled']['reloading']
    assert r['loaded']['loaded']==12 and r['loaded']['reserve']==23
    clip=read('room')
    assert clip['server']==player['serverSha256'] and clip['audioTracks']==0
    assert digest(ROOT/'room.webm')==clip['sha256']
    marks=clip['observedMs']
    assert list(marks)==['ready','sprint','crouch','jump','land','shot','reload','readyAgain','knife','rifle','end']
    assert list(marks.values())==sorted(marks.values())
    print('Verified 21 slots, reduced motion, 136 new launches, nine image pairs and a silent match recording.')


def check_contacts(player):
    first,again,views=[read('coalclay/'+n) for n in ['summary','replay','views']]
    raw=gzip.decompress((ROOT/'coalclay/contact.json.gz').read_bytes())
    assert sha256(raw).hexdigest()==first['rawSha256']
    assert first['serverSha256']==views['serverSha256']==read('../threshold/player')['serverSha256']
    assert first['mapRevision']==views['mapRevision']==player['worlds']['gyumri']
    assert raw.count(first['serverSha256'].encode())==1
    rebuilt=raw.replace(first['serverSha256'].encode(),player['serverSha256'].encode())
    assert again==dict(first,serverSha256=player['serverSha256'],commit=REV,rawSha256=sha256(rebuilt).hexdigest())
    rows=json.loads(raw)['rows']
    assert len(rows)==first['rooms']==first['repeated']==1120
    original=[r for r in rows if not r['trial']['swap']]
    assert len(original)==first['mirroredPairs']==first['sameFirstVisibility']==560
    assert all(r['c']['sight']==r['a']['sight'] for r in rows)
    def key(row):
        return tuple(row['trial'][k] for k in ('variant','c','a','mark','lead','swap'))
    paired={key(row):row for row in rows}
    assert len(paired)==len(rows)
    for row in original:
        mirror=paired[(*key(row)[:-1],True)]
        assert all(row[k]==mirror[k] for k in ('c','a','tick','retry','hz'))
    for v in contact.VARIANTS:
        matches=[r for r in original if r['trial']['variant']==v and r['trial']['a']==r['trial']['c']]
        assert first['matchedWindows'][v]==contact.stats(matches)
    cases=[r for r in original if r['trial']['variant']=='crossing']
    assert contact.stats(cases)==first['independentWindows'] and len(cases)==256
    assert first['independentWindows']['amber']==256
    assert first['matchedWindows']['react']['tie']==26 and first['matchedWindows']['cold']['amber']==0
    rays=[s for r in cases for s in (r['c']['shot'],*r['c']['additional'])]
    assert len(rays)==first['cyanOpeningRays']==450
    assert all(r['c']['shot']['centred'] for r in cases)
    assert all(not s['spread'] and s['reflected'] and (s['phaseMask'] & 1) for s in rays)
    blocks=json.loads((WEB/'assets/maps/gyumri.json').read_bytes())['blocks']
    walls=[blocks[s['blocker']['id']]['id'] for s in rays]
    assert {k:walls.count(k) for k in set(walls)}==first['blockedBy']=={'pottery-east':382,'pottery-street-east':68}
    assert views['checkedViews']==32 and views['matchedCrossingRooms']==4
    assert len(views['images'])==4 and len(views['visibility'])==4
    for group in views['visibility'].values():
        assert [row[0] for row in group]==[640,800,1280,1440]
        for width,_,shot,cyan,amber in group:
            assert amber<=shot<cyan<=width/2
    for name,value in views['images'].items():
        assert digest(ROOT/'coalclay'/name)==value
    print('Verified 1,120 Coalclay first contacts across both builds, 560 mirrored pairs and 32 visual checks.')


def regressions(player,server):
    weapons=read('weapons')
    for key in ('normal','reduced'):
        assert weapons[key]==read('../threshold/weapons')[key]
    assert weapons['room']['paired']==34 and weapons['room']['profiles']==17
    assert read('cover')==dict(read('../threshold/after/checks'),server=player['serverSha256'])
    ordinary=read('ordinary')
    assert ordinary['audio']==read('../threshold/ordinary')['audio']
    assert all(a==b for a,b in ordinary['matches'].values())
    lobby=read('matches')
    assert lobby['rooms']==read('../threshold/matches')['rooms'] and lobby['returns']==15
    assert all(set(m)==set(player['modes']) for m in lobby['sizes'].values())
    worlds=read('worlds')
    r=worlds['result']
    assert r['archive']==player['sha256'] and r['server']==player['serverSha256']
    assert worlds['extractedFilesMatched']==player['files'] and worlds['spawnSeatsExposed']==0
    assert {row[0] for row in worlds['perWorld']}==set(player['worlds'])
    assert r['starts']==r['botPursuits']==384 and r['cover']==150 and r['rooms']==30
    assert r['races']==3072 and worlds['movingSight']['samples']==2211840
    assert r['paces']==read('../crossing/worlds')['result']['paces']
    trials=read('wss')['trials']
    assert len(trials)==2
    for trial in trials:
        assert trial['commit']==REV and trial['archiveSha256']==server['sha256']
        assert trial['loopbackOnly'] and trial['installationUnchanged'] and trial['returnLogins']==2
        assert trial['servedAssets']==server['servedAssets'] and trial['missingFilms']==20
        assert [m['world'] for m in trial['matches']]==['gyumri','yerevan']
        for m in trial['matches']:
            assert m['heldReturn'] and m['sameRound'] and m['crouch'] and m['knifeSprintAndStop']
            assert m['acceptedShots']==1 and m['interruptedMagazine']==[11,24] and m['freshReload']==[12,23]
        for size,room in zip([5,8],trial['fullRooms'],strict=True):
            assert room['perTeam']==size and room['matchingSnapshots']==2
            assert room['clients']==room['acceptedShots']==size*2
    print('Verified 24 maps, bot and audio records, 364 cover views, five modes and two local WSS trials.')


def packages(port):
    release=read('release')
    player,server=read('player'),read('internal-server')
    assert player['commit']==server['commit']==REV
    assert player['worlds']==server['worlds']==release['worlds'] and len(release['worlds'])==24
    assert player['serverSha256']==server['serverSha256'] and server['internalOnly']
    assert player['servedAssets']==1249 and server['servedAssets']==1244 and server['installationUnchanged']
    media=read('media')
    assert media['recheck']['sha256']==server['sha256']
    assert media['recheck']['changedWebFiles']==['loadout-view.js']
    assert media['recheck']['imageManifestSha256']==media['art']['imageManifestSha256']
    assert media['recheck']['wavManifestSha256']==media['audio']['wavManifestSha256']
    def get(path):
        with urlopen(f'http://127.0.0.1:{port}/'+path,timeout=10) as response:
            return response.read()
    if port:
        assert json.loads(get('health'))['status']=='ok'
        assert {w['key']:w['mapRevision'] for w in json.loads(get('api/worlds'))['worlds']}==release['worlds']
        assert {m['key'] for m in json.loads(get('api/modes'))['modes']}==set(player['modes'])
    assert len(release['changedFiles'])==50
    for path,value in release['changedFiles'].items():
        assert (WEB/path).resolve().is_relative_to(WEB.resolve())
        assert digest(WEB/path)==value,path
        if port:
            assert sha256(get(path)).hexdigest()==value,path
    print('Verified both package records and 50 client assets.')
    return player,server


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    player,server=packages(args.port)
    check_motion(player)
    check_contacts(player)
    regressions(player,server)
