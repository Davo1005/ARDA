"""Verify held inputs during room loss, player recovery and both ARDA archives."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import build_opener, ProxyHandler

sys.path.insert(0,str(Path(__file__).resolve().parent))
import anchor_rollback
import beacon_rebuild
import focusreturn_buttons as buttons
import focusreturn_modes as modes
import focusreturn_scope as scope
import focusreturn_touch as touch
import harborseal_check as prior
import relaykeys_check as suite

ROOT=prior.ROOT.parent/'focusreturn'
WEB=prior.REPO/'game/work/full-game/PrismYard.Server/wwwroot'
REV='ec49cc5e5da0e3533836c56dffff0e9f402168ea'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def lobby(report):
    assert report['reference'] is False and set(report['devices'])=={'320','390','1280'}
    for width,device in report['devices'].items():
        assert device['touch']==(width!='1280') and 'Base finish' in device['gear']
        assert set(device['modes'])==set(modes.MODES)
        for mode,entry in device['modes'].items():
            assert entry['preferred']==entry['recovered']
            assert entry['visible']==entry['restored']
            assert entry['visible']['mode']==mode
    for mode in modes.MODES:
        room=report['rooms'][mode]
        n=5 if mode=='ranked' else 1
        assert room['phase']=='playing' and room['teamSize']==n and room['active']==2*n
        assert room['teams'].count('cyan')==room['teams'].count('amber')==n


def controls():
    assert read('old/lobby')==read('new/lobby')
    lobby(read('new/lobby'))
    chrome=read('new/lobby')['chrome']
    for stage,source in [('old',prior.read),('new',read)]:
        player=source('player')
        client=source('release')['changedFiles']['client.js']
        panel=read(stage+'/buttons/summary')
        assert panel['inventory']==player['inventorySha256'] and panel['client']==client
        assert panel['reference']==(stage=='old') and panel['chrome']==chrome
        buttons.verify(panel)
        clicks=0
        for mode in modes.MODES:
            name=stage+'/modes/'+mode
            report=read(name+'/summary')
            assert report['mode']==mode and report['chrome']==chrome
            clicks+=modes.verify(report,ROOT/name,player,client,stage=='old')
        assert clicks==(10 if stage=='old' else 0)
        print(stage,'unintended room returns',clicks)
        for name,check in [('touch',touch),('scope',scope)]:
            path=stage+'/'+name
            report=read(path+'/summary')
            assert report['chrome']==chrome and report['commit']==player['commit']
            assert report['archiveSha256']==player['sha256']
            assert report.get('revision',report.get('worldRevision'))==player['worlds'][report['world']]
            print(stage,name,check.verify(report,ROOT/path))


def builds(refs):
    player=refs['player']
    assert player['checkpoint']=='focusreturn' and player['commit']==REV
    beacon_rebuild.verify(read('reproduced'),refs)
    anchor_rollback.verify(read('recovery'),('harborseal','focusreturn'))
    comparison=read('comparison')
    outputs=read('pair')
    for key,data in refs.items():
        changed=['PrismYard.Server.dll','PrismYard.Server.staticwebassets.endpoints.json','SHA256SUMS',
                 'wwwroot/client.js','wwwroot/client.js.br','wwwroot/client.js.gz']
        if key=='player':
            changed.append('README.txt')
        assert comparison[key]==dict(before=prior.read(key)['sha256'],after=data['sha256'],changed=sorted(changed),
                                     identicalWebFiles=data['servedAssets']+2*data['compressedPairs']-3)
        assert outputs[key]==dict(commit=REV,archive=data['sha256'],inventory=data['inventorySha256'],
                                  server=data['serverSha256'],files=data['files'],
                                  output=sha256((ROOT/'native.json').read_text('utf8').encode()).hexdigest())
    for name in ('native','lives'):
        assert read(name)==dict(prior.read(name),serverSha256=player['serverSha256'])
    baseline=suite.world_results(read('previous-worlds'),prior.read('player'))
    assert suite.world_results(read('worlds'),player)==baseline==suite.world_results(prior.read('worlds'),prior.read('player'))
    gap=read('reload-gap')
    assert gap['inventory']==player['inventorySha256'] and gap['simulated'] and gap['pending']>0
    assert gap['peerLoaded']==11 and gap['early']==[12,'true',0] and gap['enabled']==[11,'false',0]
    assert gap['completed']==[12,'true',1] and gap['reserve']==23
    reruns=read('mail-repeats')
    server=refs['internal-server']
    assert reruns['commit']==REV and reruns['sha256']==server['sha256'] and len(reruns['trials'])==2
    for trial in reruns['trials']:
        assert trial==dict(server['browser'],photos=trial['photos'])
    prior.multiplayer(server,checkpoint='focusreturn',reader=read)


def check(port=None):
    release=read('release')
    pins=release['changedFiles']
    old=prior.read('release')
    assert release['previousCommit']=='a1f7c4f83e306809eff2b5fdbeb94dc0d3d5058f' and not release['serverChanges']
    assert pins.keys()==old['changedFiles'].keys() and len(pins)==67
    assert [k for k in pins if pins[k]!=old['changedFiles'][k]]==['client.js']
    assert release['worlds']==old['worlds']==read('player')['worlds']
    builds({k:read(k) for k in ('player','internal-server')})
    controls()
    http=build_opener(ProxyHandler({}))
    def get(name):
        with http.open(f'http://127.0.0.1:{port}/'+name,timeout=8) as result:
            return result.read()
    if port:
        assert json.loads(get('health'))=={'status':'ok'}
        assert {w['key']:w['mapRevision'] for w in json.loads(get('api/worlds'))['worlds']}==release['worlds']
        assert {m['key'] for m in json.loads(get('api/modes'))['modes']}==set(modes.MODES)
    for name,digest in pins.items():
        assert (WEB/name).resolve().is_relative_to(WEB.resolve())
        assert sha256((WEB/name).read_bytes()).hexdigest()==digest,name
        if port:
            assert sha256(get(name)).hexdigest()==digest,name
    print('Verified 24 maps, 67 client files, both teams in five modes and ten Ranked profiles.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
