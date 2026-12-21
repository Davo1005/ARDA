"""Private Water tug camera. Cancel the lens tap if a third contact joins."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

from dewlace_turn_build import WEB, build
from potsherd_touch_build import attach
from waxmark_walk_build import update

CANCEL="""// Another finger can land on the canvas or a control outside the lens.
document.addEventListener("touchstart",event=>{
  if(event.touches.length>2)tugTap=null;
},{capture:true,passive:true});
"""


def interrupt(text):
    anchor='let tugTap;\n'
    assert text.count(anchor)==1
    return text.replace(anchor,anchor+CANCEL)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    args=parser.parse_args()
    build(args.folder,True)
    target=args.folder/WEB/'client.js'
    target.write_bytes(interrupt(attach(update(target.read_text(encoding='utf8')))).encode())
    print('Three contacts',sha256(target.read_bytes()).hexdigest())
