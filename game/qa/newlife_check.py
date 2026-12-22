"""Check held actions and command boundaries at respawn and round changes."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import coldframe_respawn as scope
import gapreset_check as previous
import mapretry_check as package
import newlife_fire as fire
import newlife_round as restart
import relaykeys_check as suite

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/newlife'
GAME=Path(__file__).resolve().parents[1]/'work/full-game/PrismYard.Server'
FILES={'GameRoom.cs','GameRoom.Devices.cs','Player.cs','GameRoom.LongAmmo.cs',
       'Loadout.cs','FirearmProfile.cs','wwwroot/client.js','wwwroot/held-trigger.js'}


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def native(report,player):
    assert report['serverSha256']==player['serverSha256']
    assert report['boundary']==1000
    assert report['actions']==['input','jump','pulse','reload','ping','equip']
    expected=[dict(world=world,team=team,restart=reset,old=old,current=old+1,
                   peerDelta=int(reset),shots=2,slot=27)
              for world in player['worlds'] for reset in (False,True)
              for team,old in [('cyan',2),('amber',1)]]
    key=lambda row:(row['world'],row['team'],row['restart'])
    assert sorted(report['results'],key=key)==sorted(expected,key=key) and len(expected)==96
    # Compare each native profile with the same package's paired WSS room.
    trials=package.read('handoff')['trials']
    assert [r['slot'] for r in trials]==list(range(18,35))
    assert report['firearms']==[dict(slot=r['slot'],capacity=r['capacity'],cadenceMs=r['cadenceMs'],
                                     held=48,cleared=48) for r in trials]
    return dict(transitions=len(expected),sameSlot=len(trials)*len(expected))


def samples():
    for kind in ('scope','fire','round'):
        for row in read(kind+'/summary')['rows']:
            team=row['team']
            if kind=='scope':
                prefix=team+'-'+str(row['delay'])+'-'
                names=['scoped','respawn','fresh']
                ammo=[row[key][0][3:5] for key in ('before','held','back')]
                yield dict(team=team,mode=kind,ammo=ammo,paths=[kind+'/'+prefix+s+'.webp' for s in names])
            elif kind=='fire':
                ammo=row['magazines']
                yield dict(team=team,mode=kind,ammo=ammo,
                           paths=[kind+'/'+team+'-'+s+'.webp' for s in ('before','after','fresh')])
            else:
                for case in row['cases']:
                    key=case['mode']+'-'+str(case['slot'])
                    prefix=kind+'/'+team+'-'+key+'-'
                    ammo=[case[s]['ammo'][:2] for s in ('before','reset','fresh')]
                    yield dict(team=team,mode=key,ammo=ammo,paths=[prefix+s+'.webp' for s in ('before','after','fresh')])


def check(port=None):
    previous.check(port)
    player=package.read('player')
    sources=read('sources')
    assert sources['commit']==player['commit'] and set(sources['files'])==FILES
    for name,digest in sources['files'].items():
        assert sha256((GAME/name).read_bytes()).hexdigest()==digest
    assert suite.world_results(read('worlds'),player)==suite.world_results(package.read('worlds'),player)
    print('native',native(read('native'),player))
    browsers=set()
    for kind,module in [('round',restart),('fire',fire),('scope',scope)]:
        report=read(kind+'/summary')
        package.match(report,player)
        browsers.add(report['chrome'])
        if kind=='round':
            assert report['inventorySha256']==player['inventorySha256']
        if kind=='scope':
            assert all('cues' in r for r in report['rows'])
        assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token',json.dumps(report),re.I)
        print(kind,module.verify(report,ROOT/kind))
    assert len(browsers)==1
    html=(ROOT/'index.html').read_text('utf8')
    payload=re.search(r'<script id="samples" type="application/json">([^<]+)</script>',html)
    rows=list(samples())
    assert payload and json.loads(payload[1])==rows and len(rows)==12
    assert {path for r in rows for path in r['paths']}=={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*.webp')}
    print('Verified four combat respawns, eight round restarts and 17 firearm profiles across 24 maps.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
