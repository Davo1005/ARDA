"""Build the two Water tug trials in separate local project copies."""
from pathlib import Path
from argparse import ArgumentParser
from shutil import copyfile
from hashlib import sha256
import subprocess

from cobaltshift_frames import PATCH,OUTPUT

SOURCE=Path('game/work/full-game/PrismYard.Server')
WEB=SOURCE/'wwwroot'
TRANSITIONS=[
    ('        setMagnification(destination.overview ? false : closeUp);',
     '''        setMagnification(destination.overview ? false : closeUp);
        if(destination.detailYaw!=null && inspectionArena.exploreMagnified)
          current.camera.yaw=destination.detailYaw;'''),
    ('''      setMagnification(on);
      // Keep the camera''',
     '''      const stop=current.frontline?.departure?.destination;
      if(stop?.detailYaw!=null && renderedPose.x===stop.x && renderedPose.z===stop.z){
        // Only aim the alternate view while the player has kept the initial bearing.
        const previous=on?stop.yaw:stop.detailYaw;
        if(Math.abs(current.camera.yaw-previous)<1e-7){
          current.camera.yaw=on?stop.detailYaw:stop.yaw;
          renderedPose={...renderedPose,yaw:current.camera.yaw};
        }
      }
      setMagnification(on);
      // Keep the camera'''),
    ('''      if(detail && inspectionArena.exploreMagnified && pose.x===detail.x && pose.z===detail.z && pose.y===0){''',
     '''      if(detail?.detailYaw!=null && inspectionArena.exploreMagnified){
        // Let the eye return to standing height over the first 1.2 m of travel.
        const t=Math.min(1,Math.hypot(pose.x-detail.x,pose.z-detail.z)/1.2);
        view={...pose,y:pose.y+detail.detailHeight*(1-t*t*(3-2*t))};
      }else if(detail && inspectionArena.exploreMagnified && pose.x===detail.x && pose.z===detail.z && pose.y===0){''')
]


def client(body,fixed):
    edits=TRANSITIONS if fixed else [PATCH['client.js'],OUTPUT]
    for old,new in edits:
        assert body.count(old)==1
        body=body.replace(old,new)
    return body


def build(folder,fixed):
    root=Path(__file__).resolve().parents[2]
    folder.mkdir(parents=True,exist_ok=False)
    paths=subprocess.check_output(['git','ls-files','-z','--',str(SOURCE),'finance/shop-usd-v1.json',
                                   'tools/run_local.py','context/city-drafts/manifest.json'],cwd=root)
    for name in paths.decode().rstrip('\0').split('\0'):
        dest=folder/name
        dest.parent.mkdir(exist_ok=True,parents=True)
        copyfile(root/name,dest)
    for name in PATCH:
        dest=folder/WEB/name
        body=dest.read_text(encoding='utf8')
        if name=='client.js':
            body=client(body,fixed)
        else:
            assert body.count(PATCH[name][0])==1
            body=body.replace(*PATCH[name])
        dest.write_bytes(body.encode())
        print(dest.name,sha256(dest.read_bytes()).hexdigest())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--fixed',action='store_true')
    args=parser.parse_args()
    build(args.folder,args.fixed)
