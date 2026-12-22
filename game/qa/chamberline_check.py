"""Verify both ARDA magazines, rendered weapons, scope, room tests and running assets."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from urllib.request import build_opener, ProxyHandler

sys.path.insert(0,str(Path(__file__).resolve().parent))
import chamberline_magazines as magazines
import chamberline_reserve as reserve
import chamberline_scope as scope
import chamberline_switch as switch
import chamberline_viewer as viewer
from harborseal_check import multiplayer
from relaykeys_check import world_results
import focusreturn_check as reference
import volleydelay_check as previous

ROOT=previous.ROOT.parent/'chamberline'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def controls():
    accepted=[]
    pictures=set()
    for label,source in [('old',reference),('new',previous)]:
        receipt=source.read('player')
        client=source.read('release')['changedFiles']['client.js']
        count=0
        for world in magazines.WORLDS:
            path=ROOT/label/world
            report=read(f'{label}/{world}/summary')
            assert report['world']==world and report['client']==client
            assert report['chrome']==read('viewer')['chrome']
            count+=magazines.verify(report,path,receipt,label=='old')
            for row in report['rows']:
                for pose,w,h,stamp in row['pictures'].values():
                    assert stamp not in pictures
                    pictures.add(stamp)
        accepted.append(count)
    assert accepted==[0,34] and len(pictures)==68
    assert sorted(s for slots in magazines.WORLDS.values() for s in slots)==list(magazines.PROFILES)
    receipt=previous.read('player')
    client=previous.read('release')['changedFiles']['client.js']
    for name,trial in [('switch',switch),('reserve',reserve),('scope',scope)]:
        data=read(name+'/summary')
        assert data['chrome']==read('viewer')['chrome']
        if name=='scope':
            assert data['revision']==receipt['worlds'][data['world']]
            assert data['inventorySha256']==receipt['inventorySha256']
        else:
            assert data['inventory']==receipt['inventorySha256'] and data['client']==client
        trial.verify(data,ROOT/name)
    print('First-press reloads across 17 profiles on both teams',accepted)
    print('Verified scope, fast switches, cooldown, final reserve transfer and empty magazines.')


def gallery(port):
    viewer.check(read('viewer'))
    html=(ROOT/'index.html').read_text('utf8')
    rows=json.loads(re.search(r'const items=(.+);',html)[1])
    assert len(rows)==18 and rows[-1]==[27,'scope','AWP 3×','depot',5,1780]
    assert sorted(r[0] for r in rows[:-1])==list(magazines.PROFILES)
    assert (ROOT.parent/'remainder/index.html').is_file()
    catalog={18:'Five-SeveN',19:'M4A4'}
    source=(previous.WEB/'assets/arda/devices/catalog.js').read_text('utf8')
    for slot,title in re.findall(r'slot: (\d+), name: "([^"]+)"',source):
        catalog[int(slot)]=title
    hashes=read('tiles')
    assert sorted(hashes)==sorted(k+'.png' for k,*_ in magazines.PROFILES.values())
    http=build_opener(ProxyHandler({}))
    for slot,key,title,world,cap,duration in rows[:-1]:
        assert slot in magazines.WORLDS[world] and title==catalog[slot]
        assert (key,cap,duration)==magazines.PROFILES[slot][:3]
        file=key+'.png'
        rel='assets/loadout/ui/'+file
        assert sha256((previous.WEB/rel).read_bytes()).hexdigest()==hashes[file]
        if port:
            with http.open(f'http://127.0.0.1:{port}/'+rel,timeout=8) as result:
                assert sha256(result.read()).hexdigest()==hashes[file]
    print('Verified 17 game thumbnails and 108 gallery views.')


def check(port=None):
    previous.check(port)
    player=previous.read('player')
    assert player['commit']=='c38933ac76b29a20f02e47d1c205f78adf005ac6'
    assert world_results(read('worlds'),player)==world_results(previous.read('worlds'),player)
    multiplayer(previous.read('internal-server'),checkpoint='volleydelay',reader=read)
    controls()
    gallery(port)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
