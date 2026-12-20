"""Measure the nose of the Coalclay van using the rendered walk and room cameras."""
import argparse
import base64
import gzip
import hashlib
import io
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from afterrain_visibility import isolate
from drawell_sight import FRAME
from frontline_render_check import OPEN
from prismline_art import LOAD

WORLD = 'gyumri'
SIZE = (640, 360)
TAGS = ('approach', 'return', 'display', 'far-side', 'north-east', 'north-west',
        'south-east', 'south-west', 'nose', 'graze-west', 'graze-east')
ROUTE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/sunplume/routes/walk.json.gz'

ART = """poses=>{
  const result={},v=view;
  for(const [id,p] of Object.entries(poses)){
    const {x,z,crouch,zoom,yaw}=p;
    if(Math.max(Math.abs(x),Math.abs(z))>v.layout.halfSize-.45||
       v.layout.blocks.some(b=>Math.abs(x-b.x)<b.w*.5+.45&&Math.abs(z-b.z)<b.d*.5+.45)||
       (v.floorAt.heightAt.supportAt(x,z)??0)!==0)throw Error('Outside walking area '+id);
    v.exploreMagnified=zoom===2;
    v.movement.reset();
    v.depot.lastView=null;
    v.depot.stillReady=false;
    v.render({id:'observer',x,y:0,z,crouching:crouch},[],yaw,4500,false);
    result[id]=v.canvas.toDataURL().split(',')[1];
    if(v.software||v.depot.gl.getError()||v.canvas.width!==640||v.canvas.height!==360)
      throw Error('Unexpected rendering at '+id);
  }
  v.exploreMagnified=false;
  return result;
}"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def cameras():
    tracks = json.loads(gzip.decompress(ROUTE.read_bytes()))['tracks']
    views = {}
    for crouch in (False, True):
        def add(tag, x, z, tx=None, tz=None, heading=None, tick=None):
            yaw = math.atan2(tx-x, tz-z) if heading is None else heading
            for zoom in (1, 2):
                key = f"{tag}-{'c' if crouch else 's'}-{zoom}x"
                views[key] = dict(tag=tag, x=x, y=0, z=z, yaw=yaw, crouch=crouch, zoom=zoom, tick=tick, active=False)

        for phase, tag, at in [('out','approach',-17),('back','return',-24.982)]:
            track = next(t for t in tracks if t['team']=='cyan' and t['direction']==phase and t['crouch']==crouch)
            frame = min((f for f in track['frames'] if f['leg']==6), key=lambda f: abs(f['x']-at))
            add(tag, frame['x'], frame['z'], heading=frame['yaw'], tick=frame['tick'])
        add('display', -24.982, -22.459, heading=math.pi/2)
        add('far-side', -19.82, -22.459, heading=-math.pi/2)
        add('north-east', -18.95, -20.48, -21.7, -22.58)
        add('north-west', -25.24, -20.44, -22.3, -22.58)
        add('south-east', -19.83, -25.48, -21.55, -24.45)
        add('south-west', -24.85, -25.48, -22.45, -24.45)
        add('nose', -22, -25.53, heading=0)
        add('graze-west', -24.3, -24.73819, heading=math.pi/2)
        add('graze-east', -19.8, -24.73819, heading=-math.pi/2)
    assert len(views)==4*len(TAGS)
    return views


def start(browser,url,mask=False):
    page=browser.new_page()
    if mask:
        page.route('**/world-renderer.js*',isolate)
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
    return page,revision


def save(folder,key,png,meta):
    path=folder/(key+'.webp')
    img=Image.open(io.BytesIO(base64.b64decode(png))).convert('RGB')
    assert img.size==SIZE
    img.save(path,lossless=True,method=1)
    assert Image.open(path).convert('RGB').tobytes()==img.tobytes()
    meta['sha256']=sha(path.read_bytes())


def environment(browser,url,folder):
    folder.mkdir(parents=True,exist_ok=True)
    page,revision=start(browser,url)
    rows=cameras()
    photos=page.evaluate(ART,rows)
    page.close()
    for key,png in photos.items():
        save(folder,key,png,rows[key])
    return dict(mapRevision=revision,shots=rows)


def room_poses():
    probes = json.loads(gzip.decompress(ROUTE.with_name('probes.json.gz').read_bytes()))['shots']
    for index in (0, 1, 2, 3, 20, 21, 22, 23):
        s=probes[index]
        assert s['index']==47 and s['clear']==(s['victim']==s['to'])
        stance='c' if s['low'] else 's'
        edge='open' if s['clear'] else 'blocked'
        side='west' if s['origin']['x'] < -22 else 'east'
        tag=f'line-{edge}-{side}'
        key=f'{tag}-{stance}-1x'
        def seat(name, point, yaw):
            return dict(id=name, team='cyan' if name[0]=='c' else 'amber',
                        modelId='wayfinder', activeSlot=19, deviceKey='m4a4', activeSkinId='m4a4-base',
                        **point, y=0, yaw=yaw, crouching=s['low'], grounded=True,
                        isMoving=False, spawnSequence=1)
        camera=seat(s['from'],s['origin'],s['yaw'])
        opponent=seat(s['to'],s['target'],s['yaw']+math.pi)
        meta=dict(tag=tag,**s['origin'],y=0,yaw=s['yaw'],crouch=s['low'],zoom=1,active=True,
                  tick=None,probe=index,clear=s['clear'],origin=s['from'],target=s['to'],victim=s['victim'])
        yield key, meta, dict(camera=camera, actors=[opponent], timeMs=4500)


def actors(browser,url,folder,report):
    for probe in (False,True):
        page,revision=start(browser,url,probe)
        assert revision==report['mapRevision']
        for key,meta,q in room_poses():
            output=page.evaluate(FRAME,dict(q=q,targets=[meta['target']],width=640,height=360,gpu=True,probe=probe))
            if not probe:
                save(folder,key,output['png'],meta)
                report['shots'][key]=meta
                continue
            replay=Image.open(io.BytesIO(base64.b64decode(output['png']))).convert('RGB')
            assert replay.tobytes()==Image.open(folder/(key+'.webp')).convert('RGB').tobytes()
            actor=output['result'][meta['target']]
            assert actor['full']>=actor['body']>0
            for field in ('bodyMask','fullMask'):
                actor[field+'Sha256']=sha(json.dumps(actor.pop(field),separators=(',',':')).encode())
            report['shots'][key]['actor']=actor
        page.close()
    assert len(report['shots'])==52


def seal(folder,editions):
    a,b=editions['before'],editions['after']
    assert a['mapRevision']!=b['mapRevision']
    views=[f'{tag}-{stance}-{zoom}x' for tag in TAGS for stance in ('s','c') for zoom in (1,2)]
    views.extend(k for k,_,_ in room_poses())
    changes={}
    for name,edition in editions.items():
        assert set(views)==set(edition['shots'])=={p.stem for p in (folder/name).glob('*.webp')}
    for key in views:
        prev,post=a['shots'][key],b['shots'][key]
        def pose(shot):
            return {k:v for k,v in shot.items() if k not in ('sha256','actor')}
        assert pose(prev)==pose(post)
        def image(name):
            path=folder/name/(key+'.webp')
            assert sha(path.read_bytes())==editions[name]['shots'][key]['sha256']
            return Image.open(path).convert('RGB')
        diff=ImageChops.difference(image('before'),image('after'))
        red,green,blue=diff.split()
        maximum=ImageChops.lighter(ImageChops.lighter(red,green),blue)
        levels=maximum.histogram()
        changes[key]=dict(pixels=sum(levels[1:]),strong=sum(levels[32:]),boundsLTRB=maximum.getbbox(),
                          maxDelta=maximum.getextrema()[1])
        if 'actor' in prev:
            changes[key].update(bodyDelta=post['actor']['body']-prev['actor']['body'],
                                fullDelta=post['actor']['full']-prev['actor']['full'])
    assert any(x['strong'] for key,x in changes.items() if key.startswith('graze-'))
    result=dict(views=views,editions=editions,changes=changes)
    (folder/'visibility.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(len(views),'views,',sum(r['pixels']>0 for r in changes.values()),'differ')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    editions={}
    with sync_playwright() as p,p.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for name,url in [('before',args.before),('after',args.after)]:
            folder=args.out/name
            record=environment(browser,url,folder)
            actors(browser,url,folder,record)
            editions[name]=record
    seal(args.out,editions)


if __name__=='__main__':
    main()
