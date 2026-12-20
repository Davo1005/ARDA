"""Photograph three case joints in the two shipped arenas from fixed, reachable positions."""
import argparse
import base64
import hashlib
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from glint_capture import LOAD


# Approach each corner from the lane, then from the narrow end of the cabinet.
SITES = [
    ('cinder-library','book',19,2.1,-18.625,-1,1),
    ('saffron-tideworks','south',20,4.1,-22.625,-1,1),
    ('saffron-tideworks','north',19,7.9,-16.875,1,-1),
]
FRAME = """async ({pose,zoom,software})=>{
  const {x,z,yaw}=pose;
  const clearance=Math.min(...view.layout.blocks.map(b=>
    Math.max(Math.abs(x-b.x)-b.w/2,Math.abs(z-b.z)-b.d/2)));
  if(clearance<.45)throw Error('Inside a blocker at '+[x,z]);
  const camera={...pose,id:'field-camera',y:0};
  const canvas=view.canvas;
  view.exploreMagnified=zoom===2;
  const gpu=view.depot;
  if(software)view.depot=null;
  try{
    for(let i=0;i<2;i++){
      view.movement?.reset();
      gpu.lastView=null;
      view.render(camera,[],yaw,4500,false,[],[],[],null);
      await new Promise(requestAnimationFrame);
    }
    if(canvas.width!==960||canvas.height!==540||gpu.gl.getError())throw Error('Invalid viewport');
    return [canvas.toDataURL('image/png').split(',')[1],clearance];
  }finally{view.depot=gpu}
}"""


def cameras():
    for key,tag,index,cx,cz,sx,sz in SITES:
        for name,dx,dz,zoom in [('lane',1.36,1.38,1),('corner',1.36,1.38,2),
                                ('end',1.48,.48,2),('face',.48,1.48,2)]:
            x,z = cx+dx*sx,cz+dz*sz
            yield key, f'{tag}-{name}', dict(pose=dict(x=x,z=z,yaw=math.atan2(cx-x,cz-z)),zoom=zoom),index


def capture(browser,url,output,edition):
    folder=output/edition
    folder.mkdir(parents=True,exist_ok=True)
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    rows={}
    world=None
    for key,tag,pose,index in cameras():
        if key!=world:
            revision=page.evaluate(LOAD.replace('width:640px;height:360px','width:960px;height:540px')
                                   .replace('view.art.skyline','view.art?.skyline'),key)
            world=key
        for software in (False,True):
            mode='canvas' if software else 'webgl'
            image,clearance=page.evaluate(FRAME,dict(**pose,software=software))
            data=base64.b64decode(image)
            name=f'{tag}-{mode}.png'
            (folder/name).write_bytes(data)
            rows[name]=dict(world=key,revision=revision,block=index,clearance=clearance,
                            sha256=hashlib.sha256(data).hexdigest(),**pose)
    page.close()
    return rows


def check(output,photos):
    changes={}
    for name,photo in photos['before'].items():
        new=photos['after'][name]
        assert photo['revision']!=new['revision']
        for k in ('pose','zoom','world','block','clearance'):
            assert photo[k]==new[k]
        first,last=[Image.open(output/edition/name).convert('RGB') for edition in ('before','after')]
        diff=ImageChops.difference(last,first)
        pixels=sum(first.width*first.height-diff.histogram()[i] for i in [0,256,512])
        changes[name]=dict(bounds=diff.getbbox(),changedChannels=pixels)
    print(changes,flush=True)
    write(output/'corners.json',dict(photos=photos,changes=changes))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('previous')
    parser.add_argument('current')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        shots={edition:capture(browser,url,args.output,edition)
               for edition,url in [('before',args.previous),('after',args.current)]}
    check(args.output,shots)
