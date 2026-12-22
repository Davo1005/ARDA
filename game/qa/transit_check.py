"""Replay the isolated launcher, original Lisbon house and two-seat return evidence."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import mapretry_check as package
import relaykeys_check as suite
import reloadcut_check as previous
import transit_launch as trial
import transit_return

REPO=Path(__file__).resolve().parents[2]
ROOT=REPO/'game/verification/arda-worlds/transit'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def environment():
    from unittest.mock import patch
    from city_draft_previews import launcher
    data=Path('Separate data')
    simulate={'Ranked__StorePath':'outside','Moderation:StorePath':'outside',
              'Identity__Mail__AllowedRecipient':'outside','Identity__Mail__RestrictedOrigin':'outside',
              'ASPNETCORE_MODERATION__OWNERPROFILEID':'outside','DOTNET_Kestrel__Endpoints__Web__Url':'outside',
              'CheckoutPricingFile':'outside','WebRoot':'outside','DOTNET_ENVIRONMENT':'outside',
              'ContentRoot':'outside','Kestrel:Endpoints:Extra:Url':'outside','DOTNET_STARTUP_HOOKS':'outside',
              'Identity__Mail__Mode':'Smtp','ECONOMY_DB_PATH':'outside','SOCIAL_DB_PATH':'outside'}
    from types import SimpleNamespace
    original=dict(PATH='game-tools',HOME='home',**simulate)
    with patch.object(launcher,'os',SimpleNamespace(environ=original.copy())):
        child=launcher.local_environment(data,True)
        assert child['PATH']==original['PATH']
        assert all(value!='outside' for value in child.values())
        assert child['ECONOMY_DB_PATH']==str(data/'economy.sqlite3')
        assert child['SOCIAL_DB_PATH']==str(data/'social.json')
        assert child['Identity__Mail__Mode']=='Loopback' and launcher.os.environ==original
        ordinary=launcher.local_environment(data,False)
        assert ordinary=={**child,'Ranked__StorePath':'outside','Moderation:StorePath':'outside'}


def transfer(data,player,folder):
    versions=player['worlds']
    assert data['defaultWorlds']==versions
    assert data['launches']['before']['image']==data['launches']['after']['image']!=data['launches']['preview']['image']
    assert len(versions)==24 and set(data['launches'])=={'before','preview','after'}
    # The recorded transfer predates the default-launcher isolation fix.
    expected={path.as_posix():trial.digest(REPO/path) for path in (trial.PRICES,trial.PROJECT/trial.SCENE)}
    expected[trial.LAUNCHER.as_posix()]='6b5748d81f32df67000bec535f7b3bac5b4bdea8cd04decb204efbb5a2e0fdac'
    assert data['hashes']==expected
    assert data['stores']==trial.DATABASES and data['externalWrites']==0
    assert data['otherProfileUnchanged'] is True and data['clean'] is True
    manifest=json.loads((REPO/'context/city-drafts/manifest.json').read_bytes())
    checks=manifest['drafts']['lisbon']['files'][trial.SCENE.as_posix()]
    draft=previous.read('previews/summary')['previews']['lisbon']['revision']
    assert draft!=versions['lisbon']
    for key,row in data['launches'].items():
        if key=='preview':
            assert row['worlds']==dict(versions,lisbon=draft)
            assert row['scene']==checks['preview'] and row['saved']==checks['draft']
        else:
            assert row['worlds']==versions and row['scene']==checks['release'] and 'saved' not in row
        image=(folder/(key+'.jpg')).read_bytes()
        assert image.startswith(b'\xff\xd8') and len(image)>2500 and sha256(image).hexdigest()==row['image']
    assert data['room']['revision']==versions['yerevan']
    return transit_return.verify(data['room'],folder)


def check(port=None):
    environment()
    previous.check(port)
    player=package.read('player')
    assert suite.world_results(read('worlds'),player)==suite.world_results(package.read('worlds'),player)
    size=read('size')
    data=read('transfer')
    assert size['revision']==data['source']=='c24d9afc73b2be02102bdc1adea7ec557461949f'
    assert size['filter']=='blob:none'
    assert size['directories']==['context','finance',trial.PROJECT.as_posix(),'tools']
    assert (size['selectedFiles'],size['selectedBytes'])==(1398,77497592)
    assert (size['fullFiles'],size['fullBytes'])==(102970,12467291989)
    print('Yerevan',transfer(data,player,ROOT))
    images=set(re.findall('<img src="([^"]+)"',(ROOT/'index.html').read_text('utf8')))
    assert images=={file.name for file in ROOT.iterdir() if file.suffix in ('.jpg','.webp')} and len(images)==7
    print('Verified the smaller Git checkout, isolated stores and all 24 maps before and after Lisbon.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
