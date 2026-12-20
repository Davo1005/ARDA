"""Photograph the two protected ramps, the tide gauge and the original approaches."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from math import atan2
import json
import struct
import math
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
    def add(name,x,z,tx,tz,y=0,zoom=1):
        poses[name]=dict(x=x,z=z,y=y,ground=y,zoom=zoom,yaw=atan2(tx-x,tz-z))
    add('west',-22.2,-23.4,-20.24,-23)
    add('port',-22.05,-25.75,-19.78,-22.72)
    add('quay',-19,-27.4,-19,-21)
    add('east',-13.2,-7.102,-16.80,-8.898)
    add('street',-13.46,-6.18,-15,-7.86)
    add('back',-16.8,-8.898,-13.2,-7.102,2.6/3)
    add('market',-12.04,-8.9,-17,-9.12)
    add('gallery',-14.86,-8.9,-15,-7.86,.22)
    add('beacon',-22,-20.23,-20.24,-20.19)
    add('low',-16.53,-20.12,-17.76,-20.21)
    add('lantern',-19,-22.89,-20.24,-20.14,1.11*1.6/6)
    add('stern',-16.03,-26.25,-18.11,-22.12)
    add('sill',-17.38,-13.551,-14.74,-13.5125,1.6)
    add('lane',-10.04,-13.55,-14.74,-13.5125)
    return poses


AUDIT=SHAPES[:SHAPES.index('  if(!model)')]+"""
  const parts={};
  for(const id of ['quay-tide-guards','quay-tide-gauge']){
    const m=view.scene.meshes.find(item=>item.id===id);
    if(!m)continue;
    const instances=view.scene.instances.filter(i=>i.mesh===id);
    if(instances.length!==1||instances[0].position.some(n=>n)||instances[0].rotationY||
      instances[0].scale.some(n=>n!==1)||m.decoration)throw Error("Unexpected placement");
    const {vertices,faces}=m,palette={};
    for(const f of faces)palette[f.material]=view.scene.materials[f.material].color;
    parts[id]={vertices,faces,palette};
  }
  const loft=view.scene.meshes.find(m=>m.id==='cape-quay-sail-loft');
  return {found,parts,loft:{vertices:loft.vertices,faces:loft.faces}};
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
    assert set(b['found'])-set(a['found'])=={'quay-tide-guards','quay-tide-gauge'}
    assert all(b['found'][k]==v for k,v in a['found'].items() if k!='cape-quay-sail-loft')
    assert a['loft']['faces']==b['loft']['faces']
    cuts=[]
    for index,(v,w) in enumerate(zip(a['loft']['vertices'],b['loft']['vertices'],strict=True)):
        if v==w or struct.pack('3f',*v)==struct.pack('3f',*w) and math.dist(v,w)<1e-12:
            continue
        assert v[:2]==w[:2] and round(v[2],3) in (-24.051,-24.058) and abs(w[2]+24)<1e-10
        cuts.append(dict(index=index,before=v,after=w))
    assert len(cuts)==16
    assert not a['parts'] and len(b['parts'])==2
    for part in b['parts'].values():
        assert all(part['palette'].values())
    write(output/'panels.json',b['parts'])
    crops={}
    for name in one['files']:
        first,second=(Image.open(output/f/name).convert('RGB') for f in ('before','after'))
        delta=ImageChops.difference(first,second)
        r,g,b1=delta.split()
        hist=ImageChops.lighter(r,ImageChops.lighter(g,b1)).histogram()
        crops[name]=dict(bounds=delta.getbbox(),pixels=sum(hist[1:]),contrast32=sum(hist[32:]))
        print(name,crops[name]['contrast32'],crops[name]['bounds'])
    write(output/'comparison.json',dict(poses=poses,editions=dict(before=one,after=two),crops=crops,
          unchanged=len(a['found'])-1,cuts=cuts,added={k:b['found'][k] for k in b['parts']},
          drawing=hashlib.sha256((output/'panels.json').read_bytes()).hexdigest()))
    for key in poses:
        assert all(crops[f'{key}-{mode}.webp']['contrast32']>5 for mode in ('webgl','canvas')),key


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    run(args.before,args.after,args.output)
