"""Verify first-shot reloads on keyboard, mouse and touch and both ARDA archives."""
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
import focusreturn_check as prior
from harborseal_check import multiplayer
import volleydelay_keys as keys
import volleydelay_touch as taps
import volleydelay_dispatch as dispatch
import volleydelay_cancel as cancel
import relaykeys_check as suite

ROOT=prior.ROOT.parent/'volleydelay'
WEB=prior.WEB
REV='c38933ac76b29a20f02e47d1c205f78adf005ac6'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def controls():
    for stage,source in [('old',prior.read),('new',read)]:
        fixed=stage=='new'
        player=source('player')
        client=source('release')['changedFiles']['client.js']
        for name,verify in [('keys',keys.verify),('mouse',keys.verify_click),('touch',taps.verify)]:
            path=stage+'/'+name
            data=read(path+'/summary')
            if name=='touch':
                assert data['inventorySha256']==player['inventorySha256']
                assert data['revision']==player['worlds']['depot']
            else:
                assert data['inventory']==player['inventorySha256'] and data['client']==client
            assert data['chrome']==prior.read('new/lobby')['chrome']
            print(stage,name,verify(data,ROOT/path,fixed))
        trial=read(stage+'/dispatch/summary')
        assert trial['commit']==player['commit'] and trial['playerSha256']==player['sha256']
        assert trial['archiveSha256']==source('internal-server')['sha256']
        assert trial['serverSha256']==player['serverSha256']
        assert trial['dispatchMailSha256']==sha256(Path(__file__).with_name('dispatch_mail.py').read_bytes()).hexdigest()
        print(stage,'mail',dispatch.verify(trial,ROOT/stage/'dispatch'))

    player=read('player')
    client=read('release')['changedFiles']['client.js']
    negative=read('cancel/summary')
    assert negative['inventory']==player['inventorySha256'] and negative['client']==client
    cancel.verify(negative,ROOT/'cancel')
    print('Verified two dropped shots, equipment changes and recovery.')
    panel=read('return/buttons/summary')
    assert panel['inventory']==player['inventorySha256'] and not panel['reference']
    buttons.verify(panel,candidate=client)
    for mode in modes.MODES:
        path='return/modes/'+mode
        result=read(path+'/summary')
        assert result['mode']==mode
        assert modes.verify(result,ROOT/path,player,client,False)==0
    for name,check in [('touch',touch),('scope',scope)]:
        path='return/'+name
        report=read(path+'/summary')
        assert report['commit']==player['commit'] and report['archiveSha256']==player['sha256']
        assert report.get('revision',report.get('worldRevision'))==player['worlds'][report['world']]
        print('Return',name,check.verify(report,ROOT/path))


def builds(refs):
    player=refs['player']
    assert player['checkpoint']=='volleydelay' and player['commit']==REV
    beacon_rebuild.verify(read('reproduced'),refs)
    anchor_rollback.verify(read('recovery'),('focusreturn','volleydelay'))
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
    multiplayer(refs['internal-server'],checkpoint='volleydelay',reader=read)


def check(port=None):
    release=read('release')
    pins=release['changedFiles']
    old=prior.read('release')
    assert release['previousCommit']=='fba75398dec7ff75d3f6fbb9ae99137d86c14588' and not release['serverChanges']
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
