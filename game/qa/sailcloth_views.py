"""Photograph the sail repair room, capture the display geometry and check the two entrances."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from math import atan2
import json
import base64
import io
from PIL import Image, ImageChops
import argparse
import hashlib
from bluewire_views import LOAD, OPEN, DRAW as previous, SHAPES, write

WORLD='cape-town'
W,H=960,540

DRAW=previous.replace('(view.floorAt.heightAt.supportAt(x,z)??0)!==0','Math.abs((view.floorAt.heightAt.supportAt(x,z)??0)-(p.ground??y))>.0001')


def cameras():
    poses={}
    def add(name,x,z,tx,tz,y=1.6,lift=0,zoom=1):
        poses[name]=dict(x=x,z=z,y=y+lift,ground=y,zoom=zoom,yaw=atan2(tx-x,tz-z))
    add('floor',-18.05,-14.55,-16.95,-10.65)
    add('loft',-17,-16.2,-16.95,-10.65)
    add('quay',-19,-20.4,-16.73,-10.7,.96)
    add('door',-19,-17.55,-16.94,-10.7)
    add('bench',-16.8,-12.5,-16.91,-10.58)
    add('market',-13.3,-8.9,-18.6,-9.48,0)
    add('ramp',-17.5,-8.9,-18.8,-9.96,1.1)
    add('landing',-20.12,-8.85,-17.05,-9.97)
    add('turn',-18.8,-8.9,-21.36,-8.9,(-14.2+18.8)/3)
    add('patch',-16.24,-12.7,-16.24,-10.78,1.6,1.413,2)
    add('roll',-16.21,-12.74,-16.25,-10.87,1.6,-.26,2)
    for code,xx in zip(['eye','boat','drop'],[-15.59,-16.825,-18.06]):
        add(code,xx,-8.52,xx,-9.99,(-14.2-xx)/3)
    return poses


AUDIT=SHAPES[:SHAPES.index('  if(!model)')]+"""
  const signs=view.scene.meshes.find(m=>m.id==='quay-sailmakers');
  if(!signs)return {found};
  const instances=view.scene.instances.filter(i=>i.mesh===signs.id);
  if(instances.length!==1||instances[0].position.some(n=>n)||instances[0].rotationY||
    instances[0].scale.some(n=>n!==1)||!signs.decoration)throw Error("Unexpected placement");
  const {vertices,faces,groups}=signs;
  const palette={};
  for(const f of faces)palette[f.material]=view.scene.materials[f.material].color;
  return {found,print:{vertices,faces,groups,palette}};
}"""


def capture(browser,url,folder,poses):
    page=browser.new_page(viewport=dict(width=W,height=H))
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    folder.mkdir(parents=True,exist_ok=True)
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    rev=page.evaluate(LOAD.replace('640px;height:360px','960px;height:540px').replace(
        'view.art.skyline','view.art?.skyline'),WORLD)
    audit=page.evaluate(AUDIT)
    files={}
    for mode in ('webgl','canvas'):
        for name,p in poses.items():
            img=Image.open(io.BytesIO(base64.b64decode(page.evaluate(DRAW,dict(p=p,mode=mode))))).convert('RGB')
            assert img.size==(W,H)
            file=folder/f'{name}-{mode}.webp'
            img.save(file,lossless=True,method=1)
            assert Image.open(file).convert('RGB').tobytes()==img.tobytes()
            files[file.name]=hashlib.sha256(file.read_bytes()).hexdigest()
        print(mode,rev[:12],flush=True)
    page.close()
    assert not errors,errors
    return dict(mapRevision=rev,files=files),audit


def run(before,after,output):
    poses=cameras()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        one,a=capture(browser,before,output/'before',poses)
        two,b=capture(browser,after,output/'after',poses)
    assert set(b['found'])-set(a['found'])=={'quay-sailmakers'}
    assert all(b['found'][k]==v for k,v in a['found'].items())
    art=b['print']
    assert list(art['groups'])==['patch','bench','market','turn']
    assert art['groups']['turn']==len(art['faces']) and all(art['palette'].values())
    write(output/'print.json',art)
    crops={}
    for name in one['files']:
        first,second=(Image.open(output/f/name).convert('RGB') for f in ('before','after'))
        delta=ImageChops.difference(first,second)
        r,g,b1=delta.split()
        hist=ImageChops.lighter(r,ImageChops.lighter(g,b1)).histogram()
        crops[name]=dict(bounds=delta.getbbox(),pixels=sum(hist[1:]),contrast32=sum(hist[32:]))
        print(name,crops[name]['contrast32'],crops[name]['bounds'])
    for key in ('quay','door','loft','bench','patch','eye','boat','drop','turn','market','landing'):
        assert all(crops[f'{key}-{mode}.webp']['contrast32']>5 for mode in ('webgl','canvas')),key
    write(output/'comparison.json',dict(poses=poses,editions=dict(before=one,after=two),crops=crops,
          unchanged=len(a['found']),added=b['found']['quay-sailmakers'],groups=art['groups'],
          drawing=hashlib.sha256((output/'print.json').read_bytes()).hexdigest()))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    run(args.before,args.after,args.output)
