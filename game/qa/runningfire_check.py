"""Verify corner contacts and matches with delayed movement and shot updates."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import build_opener, ProxyHandler

sys.path.insert(0,str(Path(__file__).resolve().parent))
import anchor_rollback
import beacon_rebuild
import focusreturn_modes as modes
import volleydelay_check as prior
from harborseal_check import multiplayer
import runningfire_pace as pace
import runningfire_jump as jump
import runningfire_scope as scope
import runningfire_touch as touch
import relaykeys_check as suite

ROOT=prior.ROOT.parent/'runningfire'
WEB=prior.WEB
REV='2cc82dbc10458c17fa31b0bcb37538c8513b944b'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def contacts(name,player):
    report=read(name)
    assert report['server']==player['serverSha256']
    assert report['schedules']=='10 20 30 45 60 90 120 144 240 mixed'.split()
    assert report['weapons']==[19,35]
    expected={(world,team,slot) for world in player['worlds'] for team in ('cyan','amber') for slot in range(8)}
    results={}
    for row in report['trials']:
        key=row['world'],row['team'],row['slot']
        expected.remove(key)
        assert len(row['runs'])==20
        for time,count,mm in row['runs']:
            assert 0<=mm<=8525 and (count==0 and time==-1 or count>0 and 0<time<=1000)
        for i,weapon in enumerate(report['weapons']):
            results[key+(weapon,)]=row['runs'][i::2]
    assert not expected and len(results)==768
    return results


def movement():
    old=contacts('before',prior.read('player'))
    new=contacts('after',read('player'))
    def stats(traces):
        spread=[]
        variable=set()
        for key,runs in traces.items():
            values=[run[2] for run in runs]
            spread.append(max(values)-min(values))
            if len({bool(run[1]) for run in runs})>1:
                variable.add(key)
        return max(spread),sum(delta>500 for delta in spread),variable
    assert stats(old)==(1380,5,{('yerevan','amber',0,35),('melbourne','cyan',6,35),('melbourne','cyan',6,19)})
    assert stats(new)==(124,0,set())
    for key,runs in new.items():
        assert runs[4:9]==old[key][4:9]  # Through 240 Hz, including the 60 Hz reference.
    print('Checked 7680 starts per build, worst spread 1380 to 124 mm, inconsistent contacts 3 to 0.')


def controls():
    movement()
    for stage,source in [('old',prior.read),('new',read)]:
        player=source('player')
        client=source('release')['changedFiles']['client.js']
        for name,module in [('jump',jump),('scope',scope),('touch',touch),*((k,pace) for k in pace.CITIES)]:
            folder=ROOT/stage/name
            data=read(stage+'/'+name+'/summary')
            assert data.get('inventory',data.get('inventorySha256'))==player['inventorySha256']
            assert data['chrome']==prior.read('old/keys/summary')['chrome']
            if module in (pace,jump):
                assert data['client']==client
            if module in (touch,pace):
                assert data['world']==('cape-town' if module==touch else name)
                assert data['revision']==player['worlds'][data['world']]
            if module==scope:
                assert data['worlds']=={k:player['worlds'][k] for k in pace.CITIES}
            print(stage,name,module.verify(data,folder))


def builds(refs):
    player=refs['player']
    assert player['checkpoint']=='runningfire' and player['commit']==REV
    beacon_rebuild.verify(read('reproduced'),refs)
    anchor_rollback.verify(read('recovery'),('volleydelay','runningfire'))
    comparison=read('comparison')
    outputs=read('pair')
    for key,data in refs.items():
        changed=['PrismYard.Server.dll','PrismYard.Server.staticwebassets.endpoints.json','SHA256SUMS']
        if key=='player':
            changed.append('README.txt')
        assert comparison[key]==dict(before=prior.read(key)['sha256'],after=data['sha256'],changed=sorted(changed),
                                     identicalWebFiles=data['servedAssets']+2*data['compressedPairs'])
        assert outputs[key]==dict(commit=REV,archive=data['sha256'],inventory=data['inventorySha256'],
                                  server=data['serverSha256'],files=data['files'],
                                  output=sha256((ROOT/'native.json').read_text('utf8').encode()).hexdigest())
    for name in ('native','lives'):
        assert read(name)==dict(prior.read(name),serverSha256=player['serverSha256'])
    baseline=suite.world_results(read('previous-worlds'),prior.read('player'))
    assert suite.world_results(read('worlds'),player)==baseline==suite.world_results(prior.read('worlds'),prior.read('player'))
    multiplayer(refs['internal-server'],checkpoint='runningfire',reader=read)


def check(port=None):
    release=read('release')
    pins=release['changedFiles']
    old=prior.read('release')
    assert release['previousCommit']=='e3958150fb751f354db44086b1a285ace08d0c0d'
    assert release['serverChanges']=={'Player.cs':sha256((WEB.parent/'Player.cs').read_bytes()).hexdigest()}
    assert pins==old['changedFiles'] and len(pins)==67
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
