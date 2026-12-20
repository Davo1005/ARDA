"""Photograph the two Frostwheel workstation silhouettes with matching cameras."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from clasp_views import ART, SIZE, save, sha
from frontline_render_check import OPEN
from goldspoke_views import CANVAS, IDENTITY, PRIOR
from prismline_art import LOAD
from quillbend_views import measure

PREVIOUS=PRIOR.parents[1]/'goldspoke/views'
CHECK=(IDENTITY.replace("'goldspoke-repair','courier-yard'","'frostwheel-apron'")
       .replace('after?2:0','after?1:0'))
EXTRA={
    'straight':(20.98,8.39,atan2(-.48,1.96)),
    'side':(22.66,9.17,atan2(1.79,1.9)),
    'caddy':(24.02,8.72,atan2(.43,1.831)),
    'tool':(22.78,11.88,pi/2),
    'other':(24.08,14.20,atan2(.37,-2.32)),
}


def cameras():
    angles=json.loads((PRIOR/'workshop.json').read_text())['shots']
    poses={k:(v['x'],v['z'],v['yaw']) for k,v in angles.items()}
    poses.update(EXTRA)
    return {
        f"{tag}-{'c' if crouch else 's'}-{zoom}x": dict(
            tag=tag,x=x,y=0,z=z,yaw=yaw,zoom=zoom,crouch=crouch,active=False)
        for tag,(x,z,yaw) in poses.items()
        for crouch in (False,True) for zoom in (1,2)
    }


def capture(browser,url,folder,after,*,shots=None,identity=CHECK,photo=ART,software=CANVAS):
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'montreal')
    geometry=page.evaluate(identity,after)
    if shots is None: shots=cameras()
    photos=page.evaluate(photo,shots)
    sample={k:v for k,v in shots.items() if v['zoom']==1+v['crouch']}
    fallback=page.evaluate(software,sample)
    page.close()
    (folder/'canvas').mkdir(parents=True,exist_ok=True)
    for key,png in photos.items():
        save(folder,key,png,shots[key])
    for key,png in fallback.items():
        meta=shots[key]['canvas']={}
        save(folder/'canvas',key,png,meta)
    return dict(mapRevision=revision,geometry=geometry,shots=shots)


def difference(a,b):
    r,g,b=ImageChops.difference(a,b).split()
    return measure(ImageChops.lighter(ImageChops.lighter(r,g),b))


def read(path,meta):
    assert meta['sha256']==sha(path.read_bytes()),path
    with Image.open(path) as im:
        assert im.size==SIZE,path
        return im.convert('RGB')


def compare(out,editions,*,poses=None,previous=PREVIOUS,extra=EXTRA):
    original=json.loads((previous/'visibility.json').read_text())['editions']['after']
    old,new=editions['before'],editions['after']
    assert old['mapRevision']==original['mapRevision']!=new['mapRevision']
    assert old['geometry']['digest']==new['geometry']['digest']
    if poses is None: poses=cameras()
    sample={k for k,v in poses.items() if v['zoom']==1+v['crouch']}
    for name,edition in editions.items():
        assert set(poses)==set(edition['shots'])=={p.stem for p in (out/name).glob('*.webp')}
        assert sample=={p.stem for p in (out/name/'canvas').glob('*.webp')}
    changes={}
    for key,plan in poses.items():
        captures=[]
        backups=[]
        for name in ('before','after'):
            path=out/name/(key+'.webp')
            meta=editions[name]['shots'][key]
            assert {k:meta[k] for k in plan}==plan
            captures.append(read(path,meta))
            if key in sample:
                backups.append(read(path.parent/'canvas'/path.name,meta['canvas']))
        row=difference(*captures)
        if backups:
            row['canvas']=difference(*backups)
        if plan['tag'] not in extra:
            base=previous/'after'
            ref=original['shots'][key]
            row['reference']=difference(read(base/(key+'.webp'),ref),captures[0])
            assert not row['reference']['pixels'],key
            if backups:
                result=difference(read(base/'canvas'/(key+'.webp'),ref['canvas']),backups[0])
                assert not result['pixels'],key
                row['canvas']['reference']=result
        if extra is EXTRA and plan['tag'] in ('side','straight','entry','rear','bench','caddy') and key.endswith('-s-1x'):
            assert min(row['strong'],row['canvas']['strong'])>100,key
        if plan['tag']=='exit':
            assert row['pixels']==0 and not row.get('canvas',{}).get('pixels'),key
        changes[key]=row
    result=dict(views=list(poses),editions=editions,changes=changes)
    (out/'visibility.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(len(poses),'WebGL pairs,',sum(r['pixels']>0 for r in changes.values()),'changed')
    print(len(sample),'Canvas pairs,',sum(changes[k]['canvas']['pixels']>0 for k in sample),'changed')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    with sync_playwright() as p,p.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        editions={name:capture(browser,url,args.out/name,name=='after')
                  for name,url in [('before',args.before),('after',args.after)]}
    compare(args.out,editions)


if __name__=='__main__':
    main()
