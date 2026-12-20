"""Springseal • native occupied shelf windows at 640 × 360."""
import argparse
import gzip
import json
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

import brassline_edges as b
from drawell_sight import FRAME, GAIT, VIEWS, image, start

NAV = Path('.local-check/springseal-nav/sealed')
WORK = Path('.local-check/springseal-edges')
POLICIES = {'contact':268,'release':313,'parked':314}
MODES = ('webgl','canvas')
MOTION = GAIT.replace('tick>=310','tick>=0')


def inputs(page, ledger):
    for policy, opening in POLICIES.items():
        snaps = ledger['policies'][policy]['samples'][:opening+1]
        assert all(i == row['tick'] for i,row in enumerate(snaps))
        gait = page.evaluate(MOTION,[dict(tick=r['tick'],players=r['players']) for r in snaps])
        for frame in snaps:
            t = frame['tick']
            people = gait[str(t)]
            assert len(people) == 16
            assert all(p['modelId']=='fitter' and p['activeSlot']==19 for p in people.values())
            for seat in VIEWS:
                q = dict(camera=dict(people[seat],yaw=frame['aim'][seat]),
                         actors=[p for k,p in people.items() if k!=seat],timeMs=4500+1000*t/60)
                yield f'{policy}-{seat}-{t}',q


def prepare(stage, nav):
    path = nav/f'{stage}-poses.json'
    if path.is_file():
        data = b.read(path)
    else:
        publication = b.read(nav/'comparison.json')['publications'][int(stage=='after')]
        poses = json.loads(gzip.decompress((nav/'poses.json.gz').read_bytes()))
        data = dict(poses, mapRevision=publication['mapRevision'],
                    serverSha256=publication['serverSha256'])
    assert data['key']=='salt-archive' and data['tickRate']==60
    return data


def bbox(box):
    if box:
        x,y,x1,y1 = box
        return [x,y,x1-x,y1-y]


def photos(url,stage,nav,work,output):
    folder = work/stage
    folder.mkdir(parents=True,exist_ok=True)
    out = output/'photos'/stage
    out.mkdir(parents=True,exist_ok=True)
    ledger = prepare(stage,nav)
    shots = {}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page,rev = start(browser,url,False)
        assert rev==ledger['mapRevision']
        poses = dict(inputs(page,ledger))
        for probe in (False,True):
            if probe:
                page,rev2 = start(browser,url,True)
                assert rev2==rev
            for key,pose in poses.items():
                policy,seat,tick = key.split('-')
                tick = int(tick)
                if tick < POLICIES[policy]-1:
                    continue
                frame = ledger['policies'][policy]['samples'][tick]
                field = ('cyan' if seat=='c5' else 'amber')+'Recipient'
                for mode in MODES:
                    cfg = dict(q=pose,targets=VIEWS[seat],width=640,height=360,gpu=mode=='webgl',probe=probe)
                    result = page.evaluate(FRAME,cfg)
                    rendered = image(result)
                    name = f'{key}-{mode}.webp'
                    path = out/name
                    if not probe:
                        rendered.save(path,lossless=True,method=1)
                        shots[name] = dict(key=key,seat=seat,tick=tick,policy=policy,
                            victim=frame['occupied'][field],duel=frame['duel'][field],
                            eastMarginMm=frame['eastMarginMm'],sha256=b.sha(path))
                    else:
                        actors = shots[name]['actors'] = result['result']
                        for actor in actors.values():
                            actor['bbox'] = bbox(actor.pop('box'))
                            actor['bodyBox'] = bbox(actor['bodyBox'])
                            actor.pop('bodyMask',None)
                            actor.pop('fullMask',None)
                    assert rendered.tobytes() == Image.open(path).convert('RGB').tobytes(),name
            page.close()
            print(stage,rev[:12],'probe' if probe else 'frames',len(shots),flush=True)
    b.write(folder/'images.json',dict(revision=rev,server=ledger['serverSha256'],photos=shots))


# The production rig draws with active weapons. For the extra body probe, omit
# only the target's attached prop. The depth buffer retains all fifteen peers
# or their first-person observer. Mirror the Drawell mask procedure without
# expensive readbacks of the textured backgrounds on every intermediate tick.
SCAN = """gpu=>{
  const {depot:r}=view,gl=r.gl,rig=r.mechanics,draw=rig.draw;
  const width=640,height=360;
  view.depot=gpu?r:null;
  view.software=null;
  function render(q,id,empty) {
    window.omitProp=id;
    view.movement.reset();view.heldDevice.observe(null,q.timeMs);r.lastView=null;
    view.render(q.camera,empty?q.actors.filter(p=>p.id!==id):q.actors,
                q.camera.yaw,q.timeMs,true,[],[],[],null);
    if(view.canvas.width!==width||view.canvas.height!==height||gl.getError()||
       Boolean(view.software)===gpu)throw Error("Wrong render path");
  }
  function count(q,id) {
    if(!gpu){
      render(q,id,true);
      const other=view.software.depth.slice();
      render(q,id,false);
      const {depth,focus:f,w}=view.software;
      const set=new Set();
      for(let i=0;i<depth.length;i++)if(depth[i]>other[i]){
        const at=i-f.first;
        set.add(at<0?i:(f.top+Math.floor(at/f.stride))*w+f.left+at%f.width);
      }
      return set.size;
    }
    let n=-1;
    rig.draw=function(p,peers,t,h){
      draw.call(this,p,peers.filter(a=>a.id!==id),t,h);
      gl.clear(gl.COLOR_BUFFER_BIT);
      draw.call(this,p,peers.filter(a=>a.id===id),t,h);
      const rgba=new Uint8Array(width*height*4);
      gl.readPixels(0,0,width,height,gl.RGBA,gl.UNSIGNED_BYTE,rgba);
      n=0;
      for(let i=3;i<rgba.length;i+=4)if(rgba[i])n++;
      return [];
    };
    try{render(q,id,false)}finally{rig.draw=draw}
    if(n<0)throw Error('No actor pass');
    return n;
  }
  window.scan=(q,ids)=>Object.fromEntries(ids.map(id=>[id,count(q,id)]));
}"""


def covers(url,stage,nav,work,approach=False):
    folder = work/stage
    folder.mkdir(parents=True,exist_ok=True)
    ledger = prepare(stage,nav)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in MODES:
            page,rev = start(browser,url,True)
            assert rev == ledger['mapRevision']
            queries = dict(inputs(page,ledger))
            page.evaluate(SCAN,mode=='webgl')
            seen = {}
            file = f'common-{mode}.json' if approach else f'{mode}.json'
            for policy in (('contact',) if approach else POLICIES):
                data = [(key,pose,VIEWS[key.split('-')[1]]) for key,pose in queries.items()
                        if key.startswith(policy+'-') and (int(key.split('-')[2])<230)==approach]
                for start_at in range(0,len(data),16):
                    results = page.evaluate('rows=>rows.map(([k,q,ids])=>[k,scan(q,ids)])',
                                            data[start_at:start_at+16])
                    seen.update(results)
                b.write(folder/file,seen)
                print(stage,mode,policy,len(seen),flush=True)
            page.close()


def first_contact(url,stage,nav,work):
    ledger = prepare(stage,nav)
    values = {}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in MODES:
            page,rev = start(browser,url,True)
            assert rev == ledger['mapRevision']
            page.evaluate(SCAN,mode=='webgl')
            rows = {}
            for key,q in inputs(page,ledger):
                if key == 'contact-a2-20':
                    break
                if key.startswith('contact-a2-'):
                    rows[key] = page.evaluate("q=>scan(q,['c2'])",q)['c2']
            assert len(rows)==20
            values[mode]=rows
            print(stage,mode,'C2',list(rows.values()),flush=True)
            page.close()
    b.write(work/stage/'c2.json',values)


def opening_probe(url,stage,nav,work):
    ledger = prepare(stage,nav)
    values = {}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page,rev = start(browser,url,True)
        assert rev == ledger['mapRevision']
        for key,q in inputs(page,ledger):
            if key == 'contact-a2-16':
                break
            if key not in (f'contact-a2-{tick}' for tick in range(12,16)):
                continue
            for mode in MODES:
                cfg = dict(q=q,targets=['c2','c5','c7'],width=640,height=360,gpu=mode=='webgl',probe=True)
                actors = page.evaluate(FRAME,cfg)['result']
                for actor in actors.values():
                    actor.pop('bodyMask',None)
                    actor.pop('fullMask',None)
                    actor['bbox'] = bbox(actor.pop('box'))
                    actor['bodyBox'] = bbox(actor['bodyBox'])
                print(key,mode,[(i,a['body'],a['full'],a['rgb']) for i,a in actors.items()],flush=True)
                values[f'{key}-{mode}']=actors
        page.close()
    b.write(work/stage/'opener.json',values)


def capture(url,stage,nav,work,output):
    photos(url,stage,nav,work,output)
    covers(url,stage,nav,work)
    first_contact(url,stage,nav,work)
    opening_probe(url,stage,nav,work)
    covers(url,stage,nav,work,True)


def room_source(nav, stage, name):
    specific = nav / f'{stage}-{name}.json'
    return b.read(specific) if specific.is_file() else b.read(nav/f'{name}.json')


def extract(nav,stage):
    ledger = prepare(stage,nav)
    records = {k:{} for k in POLICIES}
    for source in ('approach','early','reopening'):
        for entry in room_source(nav,stage,source)['samples']:
            if (entry['cyan'],entry['amber'],entry['marks'])!=(5,2,'BA'):
                continue
            t,policy = entry['tick'],entry['policy']
            frame = ledger['policies'][policy]['samples'][t]
            point = frame['players']['a2']
            assert all(abs(point[d]-entry['amber'+d.upper()])<1e-6 for d in 'xyz')
            outcome = dict(occupied=entry['occupied'],duel=entry['duel'])
            if frame['occupied'] is not None:
                assert all(outcome[field]==frame[field] for field in outcome)
            assert records[policy].setdefault(t,outcome)==outcome
    for policy in POLICIES:
        assert ledger['policies'][policy]['samples'][:230] == ledger['policies']['contact']['samples'][:230]
        for tick in range(230):
            result = records['contact'][tick]
            assert records[policy].setdefault(tick,result)==result
        assert set(records[policy]) == set(range(321))
    return ledger,records


def verify_photos(work,output):
    photos = {}
    for stage in ('before','after'):
        report = b.read(work/stage/'images.json')
        shots = photos[stage] = report['photos']
        folder = output/'photos'/stage
        expected = {f'{p}-{seat}-{t}-{mode}.webp' for p,opening in POLICIES.items()
                    for seat in VIEWS for t in (opening-1,opening) for mode in MODES}
        assert set(shots)==expected=={path.name for path in folder.glob('*.webp')}
        for name,row in shots.items():
            path = folder/name
            assert row['sha256']==b.sha(path)
            with Image.open(path) as img:
                assert img.size==(640,360)
            for a in row['actors'].values():
                assert 0<a['onFull']<=a['full'] and 0<a['onBody']<=a['body']
                for key in ('bbox','bodyBox'):
                    x,y,w,h=a[key]
                    assert 0<=x<x+w<=640 and 0<=y<y+h<=360
    return photos


def series(d):
    sections = []
    for tick,positive in enumerate(d):
        if not positive:
            continue
        if sections and sections[-1][1]==tick-1:
            sections[-1][1]=tick
        else:
            sections.append([tick,tick])
    return sections


def coverage(work,stage,images):
    folder = work/stage
    c2 = b.read(folder/'c2.json')
    opener = b.read(folder/'opener.json')
    modes = {}
    windows = {}
    for mode in MODES:
        pre = b.read(folder/f'common-{mode}.json')
        shelf = b.read(folder/f'{mode}.json')
        assert len(pre)==460 and len(shelf)==416
        rows = modes[mode] = {**pre,**shelf}
        assert len(rows)==876
        for key,n in c2[mode].items():
            rows[key]['c2'] = n
        assert len(c2[mode])==20
        for key,actors in opener.items():
            if key.endswith('-'+mode):
                row = rows[key.rsplit('-',1)[0]]
                assert {k:v['body'] for k,v in actors.items()} == row
                if key.split('-')[2] == '15':
                    assert actors['c2']['body'] > 0
                else:
                    assert actors['c2']['full'] == 0
        for name,shot in images.items():
            if name.endswith(f'-{mode}.webp'):
                assert rows[shot['key']]=={k:v['body'] for k,v in shot['actors'].items()}
        visible = windows[mode] = {}
        for policy,opening in POLICIES.items():
            for seat,targets in VIEWS.items():
                for target in targets:
                    key = f'{policy}/{seat}/{target}'
                    values = []
                    for t in range(opening+1):
                        label = 'contact' if t<230 else policy
                        values.append(rows[f'{label}-{seat}-{t}'][target])
                    visible[key] = series(values)
        visible['approach/a2/c2'] = series([rows[f'contact-a2-{t}']['c2'] for t in range(20)])
    return dict(bodyPixels=modes,opener=opener,windows=windows)


def seal(nav,work,output):
    images = verify_photos(work,output)
    controls = {}
    builds = {}
    tests = {}
    original = None
    for stage in ('before','after'):
        ledger,records = extract(nav,stage)
        if original is None:
            original = ledger['policies']
        assert ledger['policies']==original
        if (work/'observed'/f'{stage}-poses.json').exists():
            assert prepare(stage,work/'observed') == ledger
        manifest = b.read(work/stage/'images.json')
        assert manifest['revision']==ledger['mapRevision']
        assert manifest['server']==ledger['serverSha256']
        builds[stage] = dict(mapRevision=manifest['revision'],serverSha256=manifest['server'])
        controls[stage] = records
        tests[stage] = coverage(work,stage,images[stage])
    assert builds['before']['mapRevision']!=builds['after']['mapRevision']
    assert controls['before']==controls['after']
    assert tests['before']==tests['after']
    assert all(shot['actors']==images['after'][k]['actors'] for k,shot in images['before'].items())
    windows = tests['after']['windows']
    assert windows['webgl']==windows['canvas']
    primary = {}
    for policy,opening in POLICIES.items():
        rec = controls['after'][policy]
        for seat,field in (('a2','amberRecipient'),('c5','cyanRecipient')):
            vals = [rec[t]['occupied'][field] for t in range(321)]
            direct = VIEWS[seat][0]
            assert next(t for t in range(230,321) if vals[t]==direct) == opening
            primary[f'{policy}/{seat}'] = {who:series([x==who for x in vals])
                                            for who in sorted(set(vals)-{None})}
    assert all(v['approach/a2/c2']==[[15,19]] for v in windows.values())
    for policy,tick in POLICIES.items():
        assert windows['webgl'][policy+'/a2/c5'] == [[10,67],[230,tick]]
        assert windows['webgl'][policy+'/a2/c7'] == [[6,17],[227,tick]]
        assert windows['webgl'][policy+'/c5/a2'] == [[6,67],[233,tick]]
        assert primary[policy+'/a2']['c2'] == [[12,14]]
    changed_pixels = {}
    for name in images['before']:
        old,new = (Image.open(output/'photos'/stage/name).convert('RGB')
                   for stage in ('before','after'))
        delta = ImageChops.difference(old,new)
        changed_pixels[name] = sum(n for n,rgb in delta.getcolors(640*360) if rgb!=(0,0,0))
    changed = sum(n>0 for n in changed_pixels.values())
    details = dict(samples=controls['after'],**tests['after'])
    path = output/'traces.json.gz'
    path.write_bytes(gzip.compress(json.dumps(details,separators=(',',':')).encode(),mtime=0))
    by_engine = {mode:sum(len(data) for data in rows.values())
                 for mode,rows in details['bodyPixels'].items()}
    b.write(output/'receipt.json',dict(photos=images,builds=builds,bodyWindows=windows['webgl'],
            recipients=primary,changedImages=changed,changedPixels=changed_pixels,sameActorCounts=True,
            perBuild=by_engine,traceSha256=b.sha(path)))
    print('Body samples per build',by_engine,'changed photos',changed)
    print(windows['webgl'])
    print(primary)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['before','after','seal'])
    parser.add_argument('url',nargs='?')
    parser.add_argument('--nav',type=Path,default=b.ARCHIVE/'springseal/routes')
    parser.add_argument('--work',type=Path,default=WORK)
    parser.add_argument('--out',type=Path,default=WORK/'verified')
    options = parser.parse_args()
    if options.stage=='seal':
        seal(options.nav,options.work,options.out)
    elif not options.url:
        parser.error('Supply the published local URL.')
    else:
        capture(options.url,options.stage,options.nav,options.work,options.out)
