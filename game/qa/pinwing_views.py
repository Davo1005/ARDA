"""Paired photographs of the market outfit and a warm swap through a second sector."""
import argparse
import base64
import hashlib
import io
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from prismline_art import FRAME, LOAD, OPEN
from frontline_render_check import write

MARKET = 'tokyo'
SIZE = (960, 540)
LOAD_VIEW = LOAD.replace('view.art.skyline','view.art?.skyline').replace('640px;height:360px','960px;height:540px')
PHOTO = FRAME.replace('w=640,h=360','w=960,h=540').replace('return {pixels:', 'return {rgb:support.length,strong:salient.length,pixels:').replace(',support,salient};','};')


def player(team, model, x, z, yaw, low=False):
    return dict(id=team[0]+'1', team=team, grounded=True, modelId=model, x=x, z=z, y=0,
                walkPhase=0, walkAmount=0, yaw=yaw, activeSlot=19, activeSkinId='m4a4-base',
                crouching=low)


def pose(team, model, x, z, u, v, angle=0, low=False):
    yaw = atan2(u-x, v-z)
    eye = player('cyan' if team=='amber' else 'amber', 'wayfinder', x, z, yaw, low)
    rival = player(team, model, u, v, yaw+pi+angle, low)
    return dict(camera=eye, actors=[rival], active=False, timeMs=4500)


VIEWS = {
    'kingfisher': pose('cyan', 'wayfinder', 48.75,-11.36, 47.06,-11.36, -.30),
    'letter': pose('amber', 'wayfinder', 52.44,-3.66, 50.74,-3.66, pi+.38),
    'rain': pose('cyan', 'fitter', 44.71,-11.36, 46.83,-11.36,.24,True),
    'seal': pose('amber', 'signal', 49.29,-4.19, 51.04,-3.66, .42),
    'west': pose('cyan', 'wayfinder', 48.75,-11.36,44.71,-12.4),
    'east': pose('amber', 'wayfinder', 48.75,-5.05,53.075,-3.66,0,True),
}
CONTROL = 'depot'


def capture(browser, url, root, equipped):
    pg = browser.new_page(viewport=dict(width=SIZE[0], height=SIZE[1]))
    errors = []
    pg.on('pageerror', lambda err: errors.append(str(err)))
    pg.goto(url.rstrip('/')+'/health')
    pg.evaluate(OPEN)
    photos = {}
    root.mkdir(exist_ok=True,parents=True)

    def snap(key, state):
        for mode in ('webgl','canvas'):
            row = pg.evaluate(PHOTO, dict(q=state,gpu=mode=='webgl'))
            image = Image.open(io.BytesIO(base64.b64decode(row['pixels']))).convert('RGB')
            assert image.size == SIZE and row['strong']>100
            name = key+'-'+mode+'.webp'
            f = root/name
            image.save(f,lossless=True,method=1)
            assert image.tobytes()==Image.open(f).convert('RGB').tobytes()
            photos[name]=dict(sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                              support=row['rgb'],contrast32=row['strong'])

    test = VIEWS['kingfisher']
    for world in (MARKET, CONTROL, MARKET):
        rev = pg.evaluate(LOAD_VIEW, world)
        assert pg.evaluate("typeof view.scene.crewOutfit==='function'")==bool(equipped and world==MARKET)
        if world==CONTROL:
            # Keep the identical visible rival and loadout in the rig cache across the switch.
            rec = pg.evaluate("""()=>{
                const free=(x,z)=>!view.layout.blocks.some(b=>Math.abs(x-b.x)<b.w/2+.46 &&
                    Math.abs(z-b.z)<b.d/2+.46)&&!(view.floorAt.heightAt.supportAt(x,z)??0);
                for(let z=-4;z<=4;z++)for(let x=-5;x<=5;x++){
                  if([0,.5,1,1.5,2].every(d=>free(x-d,z)))return [x,z];
                }
                throw Error('No flat crossing');
            }""")
            x,z=rec
            snap('control',pose('cyan','wayfinder',x,z,x-2,z,-.30))
        elif not photos:
            revision=rev
            for key, state in VIEWS.items():
                pg.evaluate("""q=>{for(const p of [q.camera,...q.actors]){
                  const b=view.layout.blocks.find(b=>Math.abs(p.x-b.x)<b.w/2+.45 &&
                       Math.abs(p.z-b.z)<b.d/2+.45);
                  if(b || (view.floorAt.heightAt.supportAt(p.x,p.z)??0))throw Error(JSON.stringify([p,b]));
                }}""",state)
                snap(key,state)
        else:
            assert revision==rev
            snap('repeat',test)
            for mode in ('webgl','canvas'):
                assert photos['repeat-'+mode+'.webp']==photos['kingfisher-'+mode+'.webp']
    pg.close()
    assert not errors,errors
    return dict(mapRevision=revision, shots=photos)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('before')
    p.add_argument('after')
    p.add_argument('output',type=Path)
    args=p.parse_args()
    editions={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for side in ('before','after'):
            editions[side]=capture(browser,getattr(args,side),args.output/side,side=='after')
    changes={}
    for name in editions['before']['shots']:
        a,b=(Image.open(args.output/phase/name).convert('RGB') for phase in ('before','after'))
        dif=ImageChops.difference(a,b)
        changed=sum(v!=(0,0,0) for v in (dif.get_flattened_data() if hasattr(dif,'get_flattened_data') else dif.getdata()))
        assert bool(changed) != name.startswith('control-'),(name,changed)
        changes[name]=dict(count=changed,box=dif.getbbox())
    write(args.output/'comparison.json',dict(views=VIEWS,editions=editions,changes=changes))
    print({k:v['count'] for k,v in changes.items()})


if __name__=='__main__':
    main()
