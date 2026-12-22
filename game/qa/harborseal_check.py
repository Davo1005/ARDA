"""Verify ARDA's local launcher fix, profile continuity, both packages and room trials."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import anchor_rollback
import beacon_rebuild
import harborseal_linux
import harborseal_run as trial
import mapretry_check as prior
import relaykeys_check as suite
import remainder_handoff as handoff
import remainder_rooms as rooms
import transit_check
import transit_return
import verify_web_package as packaging

REPO=Path(__file__).resolve().parents[2]
ROOT=REPO/'game/verification/arda-worlds/harborseal'
REV='a60262055980e15e95ccb27607201f49debaffe0'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def launchers(report,player):
    assert report['sourceLauncher']==trial.digest(REPO/'tools/run_local.py')
    assert report['scripts']=={
        'Start-ARDA.cmd':sha256(packaging.WINDOWS.replace('\n','\r\n').encode('ascii')).hexdigest(),
        'Start-ARDA.py':sha256(packaging.LINUX.encode()).hexdigest()}
    assert report['installationsUnchanged'] and report['source']['customStores']
    for kind,names in [('source',trial.NORMAL),('zip',trial.PORTABLE)]:
        case=report[kind]
        assert case['before']==dict(expectedPort=False,letter=False,stores=names,worlds=player['worlds'])
        assert case['launches']==[dict(stage=stage,expectedPort=True,stores=names,original=True,second=i>0)
                                  for i,stage in enumerate(('baseline','upgrade','restart','rollback'))]
    for stage in ('baseline','upgrade'):
        room=report['zip'][stage]
        assert room['revision']==player['worlds']['yerevan']
        transit_return.verify(room,ROOT/stage)
    assert harborseal_linux.verify(packaging.LINUX)==read('linux')
    print('Verified source and ZIP launches, local registration, restarts, rollback and Linux simulation.')


def package_pair(refs):
    player=refs['player']
    assert player['checkpoint']=='harborseal' and player['commit']==REV
    assert player['worlds']==prior.read('player')['worlds']
    assert read('release')==dict(prior.read('release'),previousCommit=prior.REV)
    beacon_rebuild.verify(read('reproduced'),refs)
    anchor_rollback.verify(read('recovery'),('mapretry','harborseal'))
    diff=read('comparison')
    outputs=read('pair')
    for key,data in refs.items():
        assert data['commit']==REV and data['worlds']==player['worlds']
        changed=['PrismYard.Server.dll','PrismYard.Server.staticwebassets.endpoints.json','SHA256SUMS']
        if key=='player':
            changed+=['README.txt','Start-ARDA.cmd','Start-ARDA.py']
        assert diff[key]==dict(before=prior.read(key)['sha256'],after=data['sha256'],
                               changed=sorted(changed),identicalWebFiles=data['servedAssets']+2*data['compressedPairs'])
        assert outputs[key]==dict(commit=REV,archive=data['sha256'],inventory=data['inventorySha256'],
                                  server=data['serverSha256'],files=data['files'],
                                  output=sha256((ROOT/'native.json').read_text('utf8').encode()).hexdigest())
    for name,origin in [('native','reloadcut'),('lives','newlife')]:
        original=json.loads((ROOT.parent/origin/'native.json').read_bytes())
        assert read(name)==dict(original,serverSha256=player['serverSha256'])
    baseline=suite.world_results(read('previous-worlds'),prior.read('player'))
    assert suite.world_results(read('worlds'),player)==baseline==suite.world_results(prior.read('worlds'),prior.read('player'))
    print('Verified repeat builds, 24 maps, both teams and ten Ranked profiles.')


def multiplayer(server, *, checkpoint='harborseal', reader=read):
    samples=reader('rooms')
    assert samples['checkpoint']==checkpoint
    totals=rooms.verify(samples)
    assert totals['shots']==1332 and totals['partialReloads']==34
    result=reader('handoff')
    assert result['commit']==server['commit'] and result['sha256']==server['sha256']
    handoff.verify(result)
    for direct,returned in zip(samples['rows'],result['trials'],strict=True):
        assert direct['weapon']==returned['weapon'] and direct['timeline'][-1][5:8]==returned['timeline'][-1][5:8]
    wss=reader('wss')
    assert wss['commit']==server['commit'] and wss['archiveSha256']==server['sha256']
    assert wss['loopbackOnly'] and wss['installationUnchanged'] and wss['returnLogins']==2
    assert wss['servedAssets']==server['servedAssets'] and wss['missingFilms']==20
    assert [m['world'] for m in wss['matches']]==['gyumri','yerevan']
    for match in wss['matches']:
        assert match['heldReturn'] and match['sameRound'] and match['knifeSprintAndStop'] and match['crouch']
        assert match['acceptedShots']==1 and match['interruptedMagazine']==[11,24] and match['freshReload']==[12,23]
        assert len(match['upgradeMs'])==len(match['welcomeMs'])==3
        assert all(0<=a<=b and a<8000 for a,b in zip(match['upgradeMs'],match['welcomeMs']))
    for size,room in zip((5,8),wss['fullRooms'],strict=True):
        assert room['perTeam']==size and room['matchingSnapshots']==2
        assert room['clients']==room['acceptedShots']==2*size
    print('Verified 17 firearm rooms, 68 seat returns and local 5v5 and 8v8.')


def check(port=None):
    transit_check.check(port)
    refs={k:read(k) for k in ('player','internal-server')}
    launchers(read('launches'),refs['player'])
    package_pair(refs)
    multiplayer(refs['internal-server'])
    html=(ROOT/'index.html').read_text('utf8')
    images=set(re.findall(r'<img src="([^"]+)"',html))
    assert images=={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*.webp')} and len(images)==8


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
