"""Build the private Water tug trial with a second touch on the lens control."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import waxmark_walk_build as prior
from dewlace_turn_build import WEB, build

TOUCH="""// A secondary touch over the lens does not synthesize a button click.
let tugTap;
magnifyButton.addEventListener("touchstart",event=>{
  tugTap=null;
  const stop=inspection?.frontline?.departure?.destination;
  if(stop?.detailYaw==null || event.touches.length!==2 || event.targetTouches.length!==1)return;
  if(!["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].some(code=>exploreTouch.has(code)))return;
  event.preventDefault();
  const {identifier,clientX,clientY}=event.targetTouches[0];
  tugTap={identifier,clientX,clientY,stop};
},{passive:false});
magnifyButton.addEventListener("touchmove",event=>{
  if(!tugTap)return;
  const t=Array.from(event.targetTouches).find(v=>v.identifier===tugTap.identifier);
  if(!t || Math.hypot(t.clientX-tugTap.clientX,t.clientY-tugTap.clientY)>12)tugTap=null;
});
magnifyButton.addEventListener("touchend",event=>{
  const tap=tugTap;
  tugTap=null;
  if(!tap || tap.stop!==inspection?.frontline?.departure?.destination)return;
  const t=Array.from(event.changedTouches).find(v=>v.identifier===tap.identifier);
  if(t && magnifyButton.contains(document.elementFromPoint(t.clientX,t.clientY))){
    event.preventDefault();
    magnifyButton.click();
  }
},{passive:false});
magnifyButton.addEventListener("touchcancel",()=>{tugTap=null;});
"""


def attach(text):
    mark='const magnifyButton=element("inspect-magnify");'
    assert text.count(mark)==1
    return text.replace(mark,mark+'\n'+TOUCH).replace('function clearExploreInput() {',
        'function clearExploreInput() {\n  tugTap=null;')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    args=parser.parse_args()
    build(args.folder,True)
    target=args.folder/WEB/'client.js'
    target.write_bytes(attach(prior.update(target.read_text(encoding='utf8'))).encode())
    print('Second touch',sha256(target.read_bytes()).hexdigest())
