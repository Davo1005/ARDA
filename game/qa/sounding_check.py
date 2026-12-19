"""Find the fork-tail pennant, stitched eye and the machine's barbed copy."""
import argparse
from pathlib import Path

from breakwater_check import GEOMETRY as ORIGINAL_GEOMETRY
from equipment_comparison import compare_equipment
from watchglass_check import CAMERAS as WATCH_CAMERAS


CAMERAS = WATCH_CAMERAS + """
  poses.tank={...poses.feed,yaw:-1.01,detailHeight:3.13};
"""
GEOMETRY = ORIGINAL_GEOMETRY + """
  if(s.materials.snFish){
    for(const [id,materials] of [['frontline-salvage',['snFish','snEye']],
      ['frontline-screen-1',['snFish','snEye']],['frontline-foundry',['snHook','snBarb']]]){
      const m=s.meshes.find(m=>m.id===id);
      for(const side of [-1,1])for(const material of materials)
        if(!m.faces.some(f=>f.material===material&&m.vertices[f.indices[0]][2]*side>0))
          throw Error('Missing '+material+' '+id+' '+side);
    }
    const folio=s.meshes.find(m=>m.id==='frontline-folio');
    for(const [material,z] of [['snFish',-18.462],['snHook',0]])
      for(const side of [-1,1])
        if(!folio.faces.some(f=>f.material===material&&(folio.vertices[f.indices[0]][2]-z)*side>0))
          throw Error('Missing wheelhouse or roof counterpart');
  }
"""
TAGS = """const tags=['fish','eye','locker','wheelhouse','hook','barb','tank'];"""
SELECT = """const labels={
  'frontline-salvage':{snFish:'fish',snEye:'eye'},
  'frontline-screen-1':{snFish:'locker'},'frontline-folio':{snFish:'wheelhouse',snHook:'tank'},
  'frontline-foundry':{snHook:'hook',snBarb:'barb'}
}[m.id];
if(!labels)return m;
const faces=m.faces.map(f=>labels[f.material]?{...f,material:'mask'+labels[f.material]}:f);"""
REQUIRED = {'crew':('fish','eye'),'back':('fish','eye'),'pump':('wheelhouse',),
            'locker':('locker',),'rear':('locker',),'reserve':('hook','barb'),
            'south':('hook','barb'),'feed':('tank',),'tank':('tank',)}


def validate(mode,row,issues):
    for key in REQUIRED[row['name']]:
        # On the far reverse the sewn dark eye is only a few pixels wide at
        # native scale. Its two-pixel centre and both gold tail tips are tested.
        minimum = 2 if key == 'eye' and row['name'] == 'back' and row['zoom'] == 1 else 4
        if row[key] < minimum:
            issues.append(f"{mode} {row['name']} {row['zoom']}x tier {row['tier']} missing {key}")


def check(before,after,out):
    compare_equipment(before,after,out,world='harbor',title='Sounding',weather='rain',
                      cameras=CAMERAS,geometry=GEOMETRY,tags=TAGS,select=SELECT,
                      pairs=[('crew','back'),('reserve','south'),(),('locker','rear')],edges={},
                      validate=validate,filename='sounding.json',
                      method='Isolate the gold fish, its sewn eye and the magenta hook on their '
                             'own fixtures. Include original and story roof views.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    check(args.before,args.after,args.out)
