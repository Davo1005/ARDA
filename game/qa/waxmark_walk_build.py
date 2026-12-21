"""Build a private Water tug camera with one eye offset per stance."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from dewlace_turn_build import WEB, build, TRANSITIONS

# Treat an unmodified story visit as a still frame. Blend a lens switch
# after walking or turning, without easing the body's movement or physics.
REPLACE = '''      if(detail?.detailYaw!=null){
        const distance=Math.hypot(pose.x-detail.x,pose.z-detail.z);
        const t=Math.min(1,distance/1.2);
        const zoom=inspectionArena.exploreMagnified;
        const leg=current.frontline.departure;
        const target=zoom?1:0;
        if(tugEye?.leg!==leg){
          tugEye={leg,now,weight:target,manual:false};
        }
        if(distance>1e-6 || pose.crouching || pose.y!==0 ||
           Math.abs(pose.yaw-(zoom?detail.detailYaw:detail.yaw))>1e-6)tugEye.manual=true;
        const step=Math.max(0,Math.min(32,now-tugEye.now))/160;
        tugEye.now=now;
        tugEye.weight=tugEye.manual
          ? tugEye.weight+Math.max(-step,Math.min(step,target-tugEye.weight))
          : target;
        if(!pose.crouching){
          const weight=tugEye.weight;
          view={...pose,y:pose.y+detail.detailHeight*(1-t*t*(3-2*t))*weight*weight*(3-2*weight)};
        }
      }else if(detail && inspectionArena.exploreMagnified && pose.x===detail.x && pose.z===detail.z && pose.y===0){'''


def update(text):
    old=TRANSITIONS[-1][1]
    header='    function renderPose(pose,now) {'
    assert text.count(old)==text.count(header)==1
    initial='if(stop?.detailYaw!=null && renderedPose.x===stop.x && renderedPose.z===stop.z)'
    assert text.count(initial)==1
    # A player who aimed away and returned to this bearing owns it, too.
    text=text.replace(initial,initial.replace(' && renderedPose.x',' && !tugEye?.manual && renderedPose.x'))
    return text.replace(old,REPLACE).replace(header,'    let tugEye;\n'+header)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    args=parser.parse_args()
    build(args.folder,True)
    target=args.folder/WEB/'client.js'
    target.write_bytes(update(target.read_text(encoding='utf8')).encode())
    print('Stance trial',sha256(target.read_bytes()).hexdigest())
