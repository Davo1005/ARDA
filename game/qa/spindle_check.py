"""Compare the two signal spindles against the signed Switchyard ticket benches."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from twinfare_check import CAMERAS as TICKET_CAMERAS, GEOMETRY as TICKET_GEOMETRY


CAMERAS = TICKET_CAMERAS + """
const drums=['crew-signal-spindle','seized-signal-spindle'];
const mounted=drums.some(id=>s.meshes.some(m=>m.id===id));
for(const name of ['lever','reader','locker','scan'])delete poses[name];
"""
GEOMETRY = TICKET_GEOMETRY + """
if(mounted)for(const [i,id] of drums.entries()){
  const bench=s.instances.find(p=>p.mesh==='service-bench'&&p.position[0]===-10.5&&p.position[2]===(i?5:-5));
  const mounts=s.instances.filter(p=>p.mesh===id),model=s.meshes.find(m=>m.id===id);
  if(!bench || mounts.length!==1 || !model || JSON.stringify(mounts[0])!==JSON.stringify({...bench,mesh:id}))
    throw Error('Unmatched spindle '+id);
  if(model.vertices.some(([x,y,d])=>Math.abs(x)>1.5 || y<.95 || y>1.5 || d*(i?-1:1)<.77 || Math.abs(d)>.8045))
    throw Error('Spindle outside upper panel '+id);
  shapes[id]={position:bench.position,triangles:model.faces.reduce((n,f)=>n+f.indices.length-2,0)};
}
"""
TAGS = "const tags=['drum','turns','crank','loops','jaws','beam','stops'];"
SELECT = """
      if(!['crew-signal-spindle','seized-signal-spindle'].includes(m.id))return m;
      const crew=m.id==='crew-signal-spindle';
      const faces=m.faces.map(f=>{
        const ds=f.indices.map(i=>Math.abs(m.vertices[i][2])),mat=f.material;
        const at=d=>ds.every(v=>Math.abs(v-d)<1e-6);
        let tag;
        if(crew){
          if(mat==='semRails'&&at(.798)&&f.indices.length===4)tag='drum';
          if(mat==='yardLead'&&at(.790))tag='turns';
          if(mat==='semArm'&&at(.802))tag='crank';
        }else{
          if(mat==='flAluminium'&&at(.799))tag='jaws';
          if(mat==='flGlow'&&at(.801))tag='beam';
          if(mat==='semArm'&&at(.798))tag='stops';
        }
        if(mat===(crew?'foIvory':'flSteel')&&ds.includes(.785)&&ds.includes(.794))tag='loops';
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    required = {'punch': ('drum', 'turns', 'crank', 'loops'),
                'fare': ('jaws', 'beam', 'stops', 'loops')}
    for tag in required[row['name']]:
        if row[tag] < 4 or row['groups'][tag] < (2 if tag in ('loops', 'jaws', 'stops') else 1):
            issues.append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    compare_equipment(args.before_url, args.after_url, args.output, world='depot', title='Switchyard',
                      weather='ash', cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT, pairs=[],
                      walls={(-10.5, -5): ('punch',), (-10.5, 5): ('fare',)}, edges={},
                      validate=validate, filename='spindle.json',
                      method='Inspect both loops of the conductor’s cord on the two faces of the ticket benches.')
