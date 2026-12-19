"""Trace the notched water token to the census die using the actual guided cameras."""
import argparse
from pathlib import Path

from dyer_census_check import GEOMETRY as CENSUS_GEOMETRY
from equipment_comparison import compare_equipment


CAMERAS = """const crew=t.crewView(k,s),machine=t.machineLog(k,s);
  const poses={
    crew:{...crew,lowPanel:true},back:{x:-10.5,z:-15.1,yaw:Math.PI-.174},
    jars:crew.alternate,cover:t.coverView(k,s),
    jarDetail:{x:8.233,z:-16.7,yaw:Math.PI,detailHeight:-.76},
    dieDetail:{x:1,z:18.6,yaw:Math.PI,lowPanel:true},
    rear:{x:4,z:-15.2,yaw:Math.atan2(3.4,-4),lowPanel:true},
    machine:{...machine,lowPanel:true},opposite:{x:1,z:11.3,yaw:0},
    lens:machine.alternate
  };"""

# Check the token against the original twelve-sided throwing in metres.
# A polygon spanning a change of slope can sink through the jar between its vertices.
GEOMETRY = CENSUS_GEOMETRY + """
  const cabinet=s.meshes.find(m=>m.id==='frontline-screen-0');
  const tags=new Set(['qlQuill','qlBarb','qlEdge']);
  const token=cabinet.faces.filter(f=>tags.has(f.material) && cabinet.vertices[f.indices[0]][2]>0);
  if(s.materials.qlBarb){
    if(!token.length)throw Error('Missing jar token');
    let nearest=Infinity,furthest=-Infinity;
    for(const f of token){
      const heights=[];
      for(const i of f.indices){
        const [x,y,z]=cabinet.vertices[i],h=(y*1.85-.278)/.871;
        const radius=h<.326?.197+(h-.116)*.083/.21:h<.442?.28+(h-.326)*.012/.116:.292;
        if(Math.abs(x*3.5-.833)>radius*Math.sin(Math.PI/12)+1e-6)
          throw Error('Jar token exceeds its mounting facet');
        const gap=z*.72-radius*Math.cos(Math.PI/12);
        if(gap<0 || gap>.003)throw Error('Unseated jar token');
        heights.push(h);nearest=Math.min(nearest,gap);furthest=Math.max(furthest,gap);
      }
      for(const h of [.326,.442])
        if(Math.min(...heights)<h-1e-6 && Math.max(...heights)>h+1e-6)
          throw Error('Jar token bridges profile break');
    }
    shapes['frontline-screen-0'].quill={faces:token.length,nearest,furthest};
  }"""

# Separate the cloth and jar even though they occupy opposite faces of one prop.
TAGS = """const tags=['gold','barbs','jar','cloth','die','comb','lens'];"""
SELECT = """const faces=m.faces.map(f=>{
  let tag;
  if(m.id==='frontline-salvage')tag=({qlQuill:'gold',qlBarb:'barbs'})[f.material];
  if(m.id==='frontline-screen-0' && f.material==='qlBarb')
    tag=m.vertices[f.indices[0]][2]>0?'jar':'cloth';
  if(m.id==='frontline-foundry')tag=({qlCopy:'die',qlComb:'comb'})[f.material];
  if(m.id==='frontline-canopy' && f.material==='qlCopy')tag='lens';
  return tag?{...f,material:'mask'+tag}:f;
});"""

REQUIRED = {'crew': ('gold','barbs'), 'back': ('gold','barbs'), 'jars': ('jar',),
            'jarDetail': ('jar',), 'dieDetail': ('die','comb'),
            'cover': ('cloth',), 'rear': ('jar',), 'machine': ('die','comb'),
            'opposite': ('die','comb'), 'lens': ('lens',)}


def validate(mode, row, issues):
    for tag in REQUIRED[row['name']]:
        if row[tag] < 4:
            issues.append(f"{mode} {row['name']} {row['zoom']}Ãƒâ€” tier {row['tier']} lost {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='marrakesh', title='Quill',
                      weather='dust', cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS,
                      select=SELECT, pairs=[('crew','back'),('machine','opposite'),('cover','rear')],
                      edges={'back':-.5}, validate=validate, filename='quill.json',
                      method='Inspect the absent vane on the crew token, hidden jug and street binding. '
                             'Check the smooth census replica between its two combs.')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    check(args.before_url,args.after_url,args.output)
