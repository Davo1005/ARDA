"""Matched workshop views and occupied pairs at both sides of a shot boundary."""
import argparse
import json
from math import atan2, hypot
from pathlib import Path

from playwright.sync_api import sync_playwright

import spokeguard_views as prior
from goldspoke_checks_masks import PAIRS

BASE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/spokeguard'
REFERENCE = ('rear','entry','straight','turn','side','bench','other','exit')
# At the stand +108 mm stops and +162 mm passes. At the worktop the order reverses.
AIMS = {
    'rim': ('stand/3/a',10), 'rim-open': ('stand/3/a',11),
    'lip': ('bench/2/a',11), 'lip-open': ('bench/2/a',10),
    'back': ('stand/11/c',11), 'back-open': ('stand/11/c',10)
}
CHECK = prior.CHECK.replace('frostwheel-apron','frostwheel-ferrule')


def cameras():
    views = {k:v for k,v in prior.cameras().items() if v['tag'] in REFERENCE}
    offsets = json.loads((BASE/'checks/angles.json').read_bytes())['offsets']
    for tag,(prefix,index) in AIMS.items():
        group,number,side = prefix.split('/')
        points=PAIRS[group+'/'+number]
        (x,z),(tx,tz) = points if side=='a' else points[::-1]
        yaw=atan2(tx-x,tz-z)+atan2(offsets[index],hypot(tx-x,tz-z))
        for low in (False,True):
            key=prefix+('/CC/' if low else '/SS/')+str(index)
            for zoom in (1,2):
                name=f"{tag}-{'c' if low else 's'}-{zoom}x"
                views[name]=dict(tag=tag,x=x,y=0,z=z,yaw=yaw,zoom=zoom,crouch=low,
                    active=False,shot=key,tx=tx,tz=tz,observer='c1' if side=='a' else 'a1',
                    offset=offsets[index],clear=tag.endswith('-open'))
    return views


def occupied(script):
    line="v.render({id:'observer',x,y:0,z,crouching:crouch},[],yaw,4500,false);"
    assert script.count(line)==1
    return script.replace('poses=>{',"""async poses=>{
      const {spawns}=await (await fetch('/assets/maps/montreal.json')).json();
    """).replace(line,"""if(p.shot){
      const players=Object.entries(spawns).flatMap(([team,starts])=>starts.map((s,i)=>({
        ...s,id:team[0]+(i+1),team,modelId:'wayfinder',grounded:true,crouching:false,
        y:0,walkAmount:0,walkPhase:0,activeSlot:19
      })));
      const camera=players.find(row=>row.id===p.observer);
      const rival=players.find(row=>row.id===(p.observer==='c1'?'a1':'c1'));
      Object.assign(rival,{x:p.tx,z:p.tz,crouching:crouch});
      Object.assign(camera,{x,z,yaw,crouching:crouch});
      v.render(camera,players.filter(actor=>actor!==camera),yaw,4500,false);
    }else{"""+line+"}")


def capture(browser,url,folder,after):
    return prior.capture(browser,url,folder,after,shots=cameras(),identity=CHECK,
                         photo=occupied(prior.ART),software=occupied(prior.CANVAS))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        editions={name:capture(browser,url,args.out/name,name=='after')
                  for name,url in [('before',args.before),('after',args.after)]}
    prior.compare(args.out,editions,poses=cameras(),previous=BASE/'views',extra=AIMS)
