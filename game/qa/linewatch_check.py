"""Check the MP7, lighting memory, contact replay and both release archives."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lightpass_check as previous
import lightpass_start
import lightpass_touch
import linewatch_contact
import linewatch_heap
import linewatch_peer
import linewatch_pose
import linewatch_revisit
import linewatch_touch
import mixedfire_art as art
import playagain_check as suite

ROOT = previous.ROOT.parent / 'linewatch'
REV = 'a84a0ad0c4851a9746dcb7ad4c092466a4b28d26'
BASE = '48dcb47bb11ea572389ed1bb9c7a01d1c42cce7e'
MODULES = ('assets/arda/devices/bases/mp7.js', 'assets/arda/devices/firearm-studio.js',
           'assets/arda/devices/reload-worker.js',
           'long-emitter-view.js', 'world-surfaces.js')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def profile(stage, receipt, pins, *, read=read, root=ROOT):
    path = 'line/' + stage + '/'
    model = read(path+'art/summary')
    old = stage == 'prior'
    assert model['model'] == pins[MODULES[0]]
    print(stage,'MP7',art.verify(model,root/path/'art',receipt,slot=28,weapon='mp7',
                                 magazine=0 if old else 86))
    heap = read(path+'heap/summary')
    print(stage,'lighting',linewatch_heap.verify(heap,root/path/'heap',receipt,pins))
    for name,test in [('contact',linewatch_contact),('peer',linewatch_peer),('touch',linewatch_touch)]:
        previous.capture_check(test,path+name,receipt,read=read,root=root)
    if not old:
        opening = previous.capture_check(lightpass_start,path+'start',receipt,read=read,root=root)
        assert opening['moduleSha256'] == pins['depot-renderer.js']
        assert opening['replay']['capture'] == previous.read('light/quiet/start/summary')['replay']['capture']
        print('MP7 reload poses',linewatch_pose.verify(read(path+'poses'),receipt,model))
        touch = previous.capture_check(lightpass_touch,path+'mp7',receipt,read=read,root=root)
        assert touch['weapon'] == 'mp7'
    return model,heap


def compare(old,new):
    for a,b in zip(old[0]['looks'],new[0]['looks'],strict=True):
        assert all(a[k]==b[k] for k in ('id','index','name','grip','tip'))
        assert a['side']!=b['side'] and b['faces']-a['faces']==462
        for u,v in zip(a['hands'],b['hands'],strict=True):
            assert u['tip']==v['tip'] and u['actual']!=v['actual']
    for a,b in zip(old[1]['rows'],new[1]['rows'],strict=True):
        assert a['world']==b['world'] and a['hashes']==b['hashes']
    assert old[1]['chrome']==new[1]['chrome'] and old[1]['images']==new[1]['images']
    for i in (23,47):
        assert new[1]['rows'][i]['collected'][0] < old[1]['rows'][i]['collected'][0]


def stalled_touch():
    # Preserve a trial with a missed shot frame separately from the strict
    # passing run. Reject attempts to replace it with a passing result.
    folder=ROOT/'line/stalled'
    raw=(folder/'summary.json').read_bytes()
    assert sha256(raw).hexdigest()=='cdeaa0c11a0644eac8f8372d1018a4c5edc5023cbd27f3b3e8a9cb0ec0abb3ba'
    data=json.loads(raw)
    assert data['commit']==previous.REV
    for row in data['rows']:
        for name,h in row['images'].items():
            assert sha256((folder/name).read_bytes()).hexdigest()==h
    try:
        linewatch_touch.verify(data,folder)
    except AssertionError:
        pass
    else:
        raise AssertionError('Expected a missing Fired frame')
    timing=data['rows'][1]['timing']
    frames=timing['frames']
    i=next(i for i,f in enumerate(frames) if f[0]==11)
    assert frames[i][1]-frames[i-1][1]==288400
    assert frames[i][1]-timing['windows'][2][2]==234300
    assert frames[i][4]=='Ready' and not any(f[0]==11 and f[4]=='Fired' for f in frames)


def gallery_data():
    stages=['line/prior/','line/current/']
    names=[r['name'] for r in read(stages[1]+'art/summary')['looks']]
    laps=[]
    for base in stages:
        rows=read(base+'heap/summary')['rows']
        laps.append([[r['world'],round(r['collected'][0]/1048576,1),len(r['live']),
                      round(r['elapsed']/1000,1),r['uploads'][1][1]/1000] for r in rows])
    return [json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in (names,laps)]


def check(port=None):
    release,old=read('release'),previous.read('release')
    assert release['previousCommit']==BASE and release['serverChanges']=={}
    pins=release['changedFiles']
    assert pins.keys()==old['changedFiles'].keys() and len(pins)==68
    assert {k for k in pins if pins[k]!=old['changedFiles'][k]}==set(MODULES)
    player,internal=read('player'),read('internal-server')
    assert release['worlds']==player['worlds']==internal['worlds']==old['worlds']
    suite.client.check_client(port,release)
    prior=profile('prior',previous.read('player'),old['changedFiles'])
    current=profile('current',player,pins)
    compare(prior,current)
    isolated=previous.capture_check(lightpass_start,'line/isolated',player,read=read,root=ROOT)
    assert isolated['moduleSha256']==pins['depot-renderer.js']
    assert isolated['replay']['capture']==read('line/current/start/summary')['replay']['capture']
    print('Timed returns',linewatch_revisit.verify(read('revisit'),[previous.read('player'),player]))
    stalled_touch()
    names,laps=gallery_data()
    assert f'const names={names}, laps={laps};' in (ROOT/'index.html').read_text('utf8')
    ump=read('light/current/art/summary')
    assert ump['model']==pins['assets/arda/devices/bases/ump-45.js']
    print('UMP-45',art.verify(ump,ROOT/'light/current/art',player,slot=26,weapon='ump-45',magazine=112))
    assert ump['looks']==previous.read('light/current/art/summary')['looks']
    trial=previous.capture_check(lightpass_touch,'light/current/touch',player,read=read,root=ROOT)
    assert trial['weapon']=='ump-45'
    print('Gesture and edge checks',previous.lockstep_inputs.verify(read('actions'),player,include_famas=True,
          include_galil=True,include_mp5=True,include_ump=True,include_mp7=True))
    mp5 = previous.previous.entry('current', player, pins, root=ROOT, read=read)
    assert mp5['looks'] == previous.read('entry/current/art/summary')['looks']
    galil = previous.clock_checks.timing('current', player, pins, root=ROOT, read=read)
    assert galil['looks'] == previous.read('timing/current/art/summary')['looks']
    famas = previous.opening_checks.opening('current', player, pins, root=ROOT, read=read)
    assert famas['looks'] == previous.read('opening/current/art/summary')['looks']
    awp = previous.scope_checks.scope('current', player, internal, pins, read=read, root=ROOT)
    assert awp['looks'] == previous.read('scope/current/art/summary')['looks']
    aug = previous.reload_checks.reloading('current', player, pins, awp, read=read, root=ROOT,
                                      famas=famas, galil=galil, mp5=mp5, ump=ump, mp7=current[0])
    assert aug['looks'] == previous.read('reload/current/art/summary')['looks']
    m4 = previous.handling_checks.handling('current', player, pins, read=read, root=ROOT)
    assert m4['looks'] == previous.read('carbine/current/summary')['looks']
    ak = previous.mixed.effects('current', player, pins, read=read, root=ROOT)
    assert ak['looks'] == previous.read('art/current/summary')['looks']
    assert all(r['motion']['boundary'] == [[229.75, 8], [230, 0], [230.25, 0]]
               for r in read('ending/current/motion/summary')['rows'])
    previous.mixed.previous.endgames('current', player, read=read, root=ROOT)
    previous.mixed.promotions.promotions('current', player, read=read, root=ROOT)
    previous.mixed.controls.controls(player, pins, read=read, root=ROOT)
    suite.gameplay(player, internal, read=read, root=ROOT, previous=previous, revision=REV, modules=MODULES)
    suite.order.ordered('orders-repeat', internal, checkpoint=ROOT.name, reader=read)
    print('Verified both Linewatch archives, MP7, lighting, movement and network checks.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and select a valid loopback port.')
    check(args.port)
