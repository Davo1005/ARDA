"""Check sprint transitions in packaged ARDA matches, movement traces and Chrome captures."""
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
import runningfire_check as prior
from harborseal_check import multiplayer
import runningfire_pace as pace
import cornerrun_camera as camera
import cornerrun_wss as network
import relaykeys_check as suite

ROOT=prior.ROOT.parent/'cornerrun'
WEB=prior.WEB
REV='e85cd5d17d8834516a482bfe395564455d1d9db5'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def benchmark(stage, player):
    data = read(stage+'/bench')
    assert data['server'] == player['serverSha256'] and data['inventory'] == player['inventorySha256']
    assert data['frontlines'] == sha256((WEB/'assets/frontlines.json').read_bytes()).hexdigest()
    assert data['maps'] == {city:sha256((WEB/'assets/maps'/(city+'.json')).read_bytes()).hexdigest()
                            for city in network.SPAWNS}
    clocks = {'10':[100], '20':[50], 'mixed':[13,43,7,84,35,18], '60':[1000/60], '240':[1000/240]}
    assert data['clocksMs'] == clocks and data['repeats'] == 3
    expected = {(city, slot, action, hz) for city in network.SPAWNS for slot in (19,35)
                for action in ('brake','crouch','sprint','walk') for hz in clocks}
    groups, missed = {}, 0
    for row in data['contacts']:
        city, action, hz, slot = (row[k] for k in ('world','action','clock','slot'))
        key = city, slot, action
        expected.remove((*key,hz))
        assert (row['team'],row['seat']) == (('amber',0) if city=='yerevan' else ('cyan',6))
        trigger = (320 if slot==35 else 355) if city=='yerevan' else (245 if slot==35 else 270)
        assert row['changeMs'] == (1000 if action=='sprint' else trigger)
        record = row['sample']
        x,z,_ = network.SPAWNS[city]
        assert record['from'] == dict(xmm=x*1000,zmm=z*1000)
        assert record['count'] in (0,1) and (record['firstMs'] is None) == (record['count']==0)
        if record['firstMs'] is None:
            missed += 1
        else:
            assert 0 < record['firstMs'] <= 500
        counts = row['windowCounts']
        if action == 'sprint':
            assert counts == [] and record['count']==1 and record['change']==record['end']
        else:
            assert len(counts)==111 and set(counts)<={0,1} and counts[100]==record['count']
        groups.setdefault(key,{})[hz] = counts
    assert not expected
    different = sum(len(set(values))>1 for g in groups.values() for values in zip(*g.values()))
    assert (missed,different) == ((20,613) if stage=='prior' else (0,0))
    timings = data['timings']
    assert timings['tieredCompilation']=='0' and timings['warmups']==16 and timings['repeats']==100
    remaining = {(city,n,hz,kind) for city in network.SPAWNS for n in (10,16)
                 for hz in ('10','20','mixed') for kind in ('varied','allSprint')}
    for row in timings['rows']:
        remaining.remove(tuple(row[k] for k in ('world','seats','clock','pattern')))
        assert row['slots']==list(range(row['seats']//2))
        assert row['samples']=={'10':1000,'20':2000,'mixed':3000}[row['clock']]
        assert 0 < row['p50Us'] <= row['p95Us'] <= row['p99Us'] <= row['maxUs']
    assert not remaining
    print(stage, missed, 'misses in 80 cases,', different, 'disagreements in 1332 input times.')
    return [row for row in data['contacts'] if row['clock'] in ('60','240')]


def gallery():
    payload = {}
    for stage in ('prior','current'):
        for case in read(stage+'/bench')['contacts']:
            if case['action'] == 'sprint':
                continue
            key = f"{case['world']}-{case['slot']}-{case['action']}"
            row = payload.setdefault(key,dict(start=case['changeMs']-100,prior=[],current=[]))
            assert row['start'] == case['changeMs']-100
            row[stage].append([case['clock'], ''.join(map(str,case['windowCounts']))])
    return payload


def check_gallery():
    html = (ROOT/'index.html').read_text('utf8')
    data = html.split('<script type="application/json" id="contacts">')[1].split('</script>')[0]
    assert json.loads(data) == gallery()


def controls():
    check_gallery()
    high_rate = []
    for stage, source in [('prior',prior.read),('current',read)]:
        player, server = source('player'),source('internal-server')
        high_rate.append(benchmark(stage,player))
        for trial in ('load','serial'):
            report = read(stage+'/'+trial)
            assert report['checkpoint']==player['checkpoint']
            print(stage, trial, network.verify(report,server))
        photo = read(stage+'/summary')
        for field in ('inventorySha256','commit','serverSha256'):
            assert photo[field]==player[field]
        assert photo['archiveSha256']==player['sha256'] and photo['revision']==player['worlds']['yerevan']
        camera_result = camera.verify(photo,ROOT/stage)
        assert camera_result['contacts']==[1,1,1]
        print(stage, camera_result)
    assert high_rate[0]==high_rate[1]
    player = read('player')
    for city in pace.CITIES:
        data = read('pace/'+city+'/summary')
        assert data['world']==city and data['revision']==player['worlds'][city]
        assert data['inventory']==player['inventorySha256'] and data['client']==read('release')['changedFiles']['client.js']
        print(city, pace.verify(data,ROOT/'pace'/city))
    reference = prior.read('after')
    assert reference['server']==prior.read('player')['serverSha256']
    digest = sha256(json.dumps(reference['trials'],separators=(',',':')).encode()).hexdigest()
    assert read('starts')==dict(server=player['serverSha256'],comparedWith=prior.REV,trajectories=7680,sha256=digest)


def builds(refs):
    player=refs['player']
    assert player['checkpoint']=='cornerrun' and player['commit']==REV
    beacon_rebuild.verify(read('reproduced'),refs)
    anchor_rollback.verify(read('recovery'),('runningfire','cornerrun'))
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
    assert suite.world_results(read('worlds'),player)==suite.world_results(prior.read('worlds'),prior.read('player'))
    multiplayer(refs['internal-server'],checkpoint='cornerrun',reader=read)


def check(port=None):
    release=read('release')
    pins=release['changedFiles']
    old=prior.read('release')
    assert release['previousCommit']=='c447e018a13c9f682387252639ba5ef7ff20c867'
    assert release['serverChanges']=={'Player.cs':sha256((WEB.parent/'Player.cs').read_bytes()).hexdigest()}
    assert pins==old['changedFiles'] and len(pins)==67
    assert release['worlds']==old['worlds']==read('player')['worlds']
    builds({k:read(k) for k in ('player','internal-server')})
    controls()
    check_client(port, release)


def check_client(port, release):
    pins=release['changedFiles']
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
    print(f'Verified 24 maps, {len(pins)} client files, both teams in five modes and ten Ranked profiles.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
