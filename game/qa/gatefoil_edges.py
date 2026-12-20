"""Gatefoil: first-person gap photos and independent Rosevault corner replay."""
import argparse
import base64
import gzip
import io
import json
from pathlib import Path
import subprocess

from PIL import Image
from playwright.sync_api import sync_playwright
import brassline_edges as b
from prismline_art import LOAD, FRAME

WORK = Path('.local-check/gatefoil-art')
SOURCE = b.ARCHIVE / 'nutfall'
TAGS = {
    'beam': 'gap/2/amber/SS/0/107',
    'beam-low': 'gap/3/amber/CC/0/107',
    'beam-edge': 'gap/4/amber/SS/0/0',
    'rim': 'gap/5/amber/CS/0/2',
    'rim-low': 'gap/6/amber/CC/0/4',
    'rim-85': 'gap/11/amber/CC/0/42',
    'rim-90': 'gap/12/amber/CC/0/44',
    'rim-95': 'gap/13/amber/CC/0/44',
    'lip': 'gap/5/amber/SC/0/43',
    'lip-edge': 'gap/11/amber/SC/0/44',
    'gap-clear': 'gap/0/amber/SS/0/18',
    'lane-return': 'lane/7/cyan/SS/0/8'
}


def source():
    base = SOURCE / 'checks/coil.json.gz'
    assert b.sha(base) == b.read(SOURCE / 'slot.json')['archive']
    entries = json.loads(gzip.decompress(base.read_bytes()))['traces']
    assert all(entries[k]['native']['recipient']==entries[k]['native']['target'] for k in TAGS.values())
    return {k: entries[k]['native'] for k in TAGS.values()}


def photos(url, stage, work, output):
    folder = work / stage
    output = output / 'photos' / stage
    folder.mkdir(exist_ok=True, parents=True)
    output.mkdir(exist_ok=True, parents=True)
    rows=source()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=640,height=360))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(b.OPEN)
        rev=page.evaluate(LOAD,b.COIL)
        if stage=='before':
            assert rev==b.read(SOURCE/'slot.json')['revision']
        images={}
        for label,key in TAGS.items():
            r=rows[key]
            cfg=b.configure(key,r)
            common=dict(y=0, modelId='wayfinder', grounded=True, activeSlot=19,
                        activeSkinId='m4a4-base',walkAmount=0,walkPhase=0)
            origin=dict(common,**{k:v for k,v in cfg['camera'].items() if k not in ('y','id')},
                        id=r['shooter'],team='amber' if r['shooter']=='a1' else 'cyan')
            rival=dict(common,**cfg['targets'][0],yaw=r['heading'],team=cfg['targetTeam'],id=r['target'])
            pose=dict(camera=origin,actors=[rival],active=True,timeMs=4500)
            for mode in ('webgl','canvas'):
                shot=page.evaluate(FRAME,dict(q=pose,gpu=mode=='webgl'))
                image=Image.open(io.BytesIO(base64.b64decode(shot['pixels']))).convert('RGB')
                assert image.size == (640,360)
                path=output/f'{label}-{mode}.webp'
                image.save(path,lossless=True,method=1)
                assert image.tobytes()==Image.open(path).convert('RGB').tobytes()
                bbox=None
                if shot['support']:
                    ys,xs=zip(*(divmod(i,640) for i in shot['support']))
                    bbox=[min(xs),min(ys),max(xs)-min(xs)+1,max(ys)-min(ys)+1]
                images[path.name]=dict(key=key,rgb=len(shot['support']),high=len(shot['salient']),
                                       bbox=bbox,sha256=b.sha(path))
        page.close()
        b.write(folder/'images.json',dict(revision=rev,photos=images))
        print(stage,rev,len(images),'photos')


def native(package, work):
    package=package.resolve()
    work=work.resolve()
    work.mkdir(exist_ok=True, parents=True)
    command=['dotnet','build',str(b.QA/'gatefoil_edges.csproj'),'-c','Release',
             '-p:Publication='+str(package),'--artifacts-path',str(work/'obj'),
             '-o',str(work/'build'),'-v:q']
    subprocess.run(command,check=True)
    subprocess.run(['dotnet',str(work/'build/BotNavigationChecks.dll'),
                    str(package),str(work/'room.json')],check=True)
    r=b.read(work/'room.json')
    assert len(r['rows'])==120 and r['radius']==.45
    return r


TIMES = [3800,4500,5200]


# Camera with the selected weapon, one opponent at the native target point.
# Each timestamp is an independent animation phase, including the empty frame.
RUN = """gpu=>{
  const {canvas,depot}=view;
  const w=640,h=360;
  const copy=document.createElement('canvas');
  copy.width=w;copy.height=h;
  const reader=copy.getContext('2d',{willReadFrequently:true});
  reader.globalCompositeOperation='copy';
  view.software=null;
  view.depot=gpu?depot:null;
  function frame(q,time,mode){
    window.omitProp=mode===2?q.rival.id:null;
    window.omitBoot=window.omitProp;
    view.movement.reset();depot.lastView=null;
    view.heldDevice.observe(null,time);
    view.render(q.camera,mode?[q.rival]:[],q.camera.yaw,time,true,[],[],[],null);
    if(canvas.width!==w || canvas.height!==h || depot.gl.getError() ||
       (gpu ? view.software : !view.software))throw Error('Unexpected renderer');
    reader.drawImage(canvas,0,0);
    return reader.getImageData(0,0,w,h).data;
  }
  function metric(base,image){
    let rgb=0,high=0,square=false;
    const marked=new Uint8Array(w*h);
    for(let i=0;i<image.length;i+=4){
      const level=Math.max(Math.abs(image[i]-base[i]),Math.abs(image[i+1]-base[i+1]),Math.abs(image[i+2]-base[i+2]));
      if(!level)continue;
      rgb++;
      if(level<32)continue;
      high++;
      const j=i>>2;marked[j]=1;
      if(j%w&&marked[j-1]&&marked[j-w]&&marked[j-w-1])square=true;
    }
    return [rgb,high,square];
  }
  window.probe=(q,time)=>{
    const empty=frame(q,time,0),normal=frame(q,time,1),body=frame(q,time,2);
    return {full:metric(empty,normal),body:metric(empty,body)};
  };
}"""


def pose(row):
    common=dict(modelId='wayfinder',grounded=True,activeSlot=19,
                activeSkinId='m4a4-base',walkAmount=0,walkPhase=0)
    def seat(ident,low,x,y,z,yaw):
        return dict(common,id=ident,team='cyan' if ident=='c1' else 'amber',
                    crouching=low=='C',x=x,y=y,z=z,yaw=yaw)
    return dict(camera=seat(row['id'],row['stance'][0],row['x'],row['y'],row['z'],row['yaw']),
                rival=seat(row['subject'],row['stance'][1],row['tx'],row['ty'],row['tz'],row['heading']))


def corners(url,work):
    from underleaf_sight import allow_omissions
    data=b.read(work/'room.json')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in ('webgl','canvas'):
            page=browser.new_page(viewport=dict(width=640,height=360))
            page.route('**/world-renderer.js*',allow_omissions)
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(b.OPEN)
            assert page.evaluate(LOAD,b.ROSE)==data['mapRevision']
            page.evaluate(RUN,mode=='webgl')
            page.evaluate('q=>probe(q,4500)', pose(data['rows']['north/SS/0']))
            result={}
            for key,row in data['rows'].items():
                result[key]=page.evaluate('([q,times])=>times.map(t=>probe(q,t))',[pose(row),TIMES])
                if row['step']==12:
                    b.write(work/f'{mode}.json',result)
                    print(mode,key,len(result),flush=True)
            page.close()

def first_steps(room, modes):
    # Tie the new tick zero back to the exact two Nutfall headings.
    historic = json.loads(gzip.decompress((SOURCE / 'edges/traces.json.gz').read_bytes()))['poses']
    steps = [-5, -1, *range(13)]
    summary = {}
    for site in ('north', 'shelf'):
        for stance in ('SS', 'SC', 'CS', 'CC'):
            name = f'{site}/{stance}'
            anchor = f'north/12/cyan/{stance}/0/105' if site == 'north' else f'fired/7/amber/{stance}/0/101'
            saved = historic[anchor]['room']
            rows = {t:room[f'{name}/{t}'] for t in steps}
            origin = rows[0]
            assert (origin['x'],origin['z']) == tuple(saved['source'][::2])
            assert (origin['tx'],origin['tz']) == tuple(saved['goal'][::2])
            assert (origin['yaw'],origin['heading'],origin['subject']) == (
                saved['yaw'],saved['heading'],saved['recipient'])
            assert all(rows[t]['contacts']==0 for t in steps)
            def first(field):
                return next(t for t in steps if rows[t][field] == origin['subject'])
            native = dict(offset=first('victim'), centre=first('centreVictim'))
            assert origin['victim']==origin['subject'] and origin['centreVictim'] is None
            measure = {}
            for engine, values in modes.items():
                def seen(index, test):
                    return next(t for t in steps if test(values[f'{name}/{t}'][index]))
                firsts = []
                for i in range(len(TIMES)):
                    assert values[f'{name}/0'][i]['full'][0]==0
                    firsts.append(dict(equipped=seen(i,lambda r:r['full'][0]),
                                       body=seen(i,lambda r:r['body'][0]),
                                       patch=seen(i,lambda r:r['body'][2]),
                                       signal=seen(i,lambda r:r['body'][2] and r['body'][1]>=32)))
                measure[engine] = firsts
            # First position with at least 32 high-contrast body pixels and a
            # 2 x 2 patch on both renderers at all three idle phases.
            controls = {limit: next(t for t in steps if all(
                frame['body'][1] >= limit and frame['body'][2]
                for values in modes.values() for frame in values[f'{name}/{t}']))
                for limit in (16, 32, 64)}
            signal = controls[32]
            summary[name] = dict(anchor=anchor, native=native, first=measure, signal=signal,
                                 atLeastHighPixelsWithPatch=controls,
                                 signalMm=round(rows[signal]['shiftMm'],3),
                                 centreMm=round(rows[native['centre']]['shiftMm'],3))
    return summary


def seal(work, output):
    output.mkdir(parents=True,exist_ok=True)
    shots, builds = {}, {}
    rooms = {}
    for stage in ('before','after'):
        data = b.read(work/stage/'images.json')
        images = shots[stage] = data['photos']
        root = output/'photos'/stage
        expected = {f'{tag}-{mode}.webp' for tag in TAGS for mode in ('webgl','canvas')}
        assert expected == set(images) == {p.name for p in root.glob('*.webp')}
        for name, item in images.items():
            assert item['sha256']==b.sha(root/name)
            assert item['key']==TAGS[name.rsplit('-',1)[0]]
            x,y,w,h = item['bbox']
            assert 0<=x<x+w<=640 and 0<=y<y+h<=360 and 0<item['high']<=item['rgb']<=w*h
            with Image.open(root/name) as f:
                assert f.size==(640,360)
        r = rooms[stage] = b.read(work/stage/'room.json')
        builds[stage] = dict(server=r['server'],rosevault=r['mapRevision'],coil=data['revision'])
    for field in ('rows','mapRevision','radius'):
        assert rooms['before'][field] == rooms['after'][field], field
    assert builds['before']['coil'] != builds['after']['coil']
    assert all(shots['after'][name]['rgb']>=old['rgb'] for name,old in shots['before'].items())
    raw = source()
    contacts = b.read(SOURCE/'slot.json')['trials']['control']['contacts']
    labels = {tag:dict(key=k,intercept=contacts.get(k),origin=raw[k]['source'],
                       goal=raw[k]['goal'],stance=k.split('/')[3]) for tag,k in TAGS.items()}
    assert sum(bool(x['intercept']) for x in labels.values()) == 10
    room = rooms['before']['rows']
    modes = {mode:b.read(work/'before'/f'{mode}.json') for mode in ('webgl','canvas')}
    assert all(set(rows)==set(room) and all(len(v)==len(TIMES) for v in rows.values())
               for rows in modes.values())
    first = first_steps(room,modes)
    hits = {field: sum(bool(r[field]) for r in room.values())
            for field in ('centreVictim', 'victim')}
    assert hits == {'centreVictim': 34, 'victim': 108}
    assert all(x['native']['centre'] > x['signal'] for x in first.values())
    traces = dict(builds=builds,coil=raw,rosevault=room,timesMs=TIMES,modes=modes)
    path = output/'traces.json.gz'
    path.write_bytes(gzip.compress(json.dumps(traces, separators=(',',':')).encode(),mtime=0))
    receipt = dict(builds=builds,photos=shots,labels=labels,sha256=b.sha(path),
                   rosevault=dict(poses=len(room),shotsPerBuild=2*len(room),sameRoomResults=True,
                                  hitsPerBuild=hits,radius=rooms['before']['radius'],
                                  renderSource='before',timesMs=TIMES,first=first))
    b.write(output/'receipt.json',receipt)
    print('Verified',len(shots['after']),'pairs and',len(room),'corner samples.')
    for k,v in first.items():
        print(k,v['signal'],v['signalMm'],v['centreMm'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['before','after','seal'])
    parser.add_argument('package',type=Path,nargs='?')
    parser.add_argument('url',nargs='?')
    parser.add_argument('--work',type=Path,default=WORK)
    parser.add_argument('--out',type=Path,default=WORK/'verified')
    args = parser.parse_args()
    if args.stage=='seal':
        seal(args.work,args.out)
    else:
        if args.package is None or not args.url:
            parser.error('Supply the published folder and local URL.')
        native(args.package,args.work/args.stage)
        photos(args.url,args.stage,args.work,args.out)
        if args.stage=='before':
            corners(args.url,args.work/args.stage)
