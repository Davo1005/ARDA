"""Track the rescue signal from the passenger's shutter to the survey lens."""
import argparse
from pathlib import Path

from kestrel_lamp_check import GEOMETRY
from paired_inspection import inspect_views


CAMERAS = """
  const crew=t.crewView(k,s),lens=t.machineLog(k,s);
  const poses={crew:{...crew,lowPanel:true},lens:{...lens,lowPanel:true},
    watch:crew.alternate,flash:lens.alternate,cases:t.coverView(k,s),bridge:st[1]};
  if(poses.watch.name!=='Rescue watch'||poses.flash.name!=='Return flash')
    throw Error('Missing inspection of the stalled car');
  for(const p of Object.values(poses)){
    p.closeup={crouching:!!p.lowPanel,y:p.detailHeight??p.y??0};
  }
"""
MATERIALS = {'shutter': 'llShutter', 'ivory': 'llIvory', 'copper': 'llCopper', 'trace': 'llTrace'}
SELECT = """
    if(!['frontline-salvage','frontline-foundry','frontline-screen-1','frontline-relay'].includes(m.id))return m;
    const faces=m.faces.map(f=>f.material==='MATERIAL' ? {...f,material:'mask'+tags[0]} : f);
"""


def compare(before_url, after_url, output):
    report, materials, old, new = inspect_views(
        before_url, after_url, output, world='kestrel-cableway', weather='snow', cameras=CAMERAS,
        geometry=GEOMETRY, shaders=MATERIALS, selection=SELECT, editions=('flaskline', 'lampline'))
    assert len(old) == 4 and old.keys() == new.keys()
    for mesh in old:
        assert old[mesh]['bounds'] == new[mesh]['bounds'], mesh
    for row in report:
        if row['camera'] != 'bridge':
            assert row['changed'] > 0, row
    for rows in materials.values():
        for row in rows:
            if row['name'] in ('crew', 'watch', 'flash', 'cases'):
                assert min(row['shutter'], row['ivory']) > 0, row
            if row['name'] == 'lens':
                assert min(row['copper'], row['trace']) > 0, row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    compare(args.before_url, args.after_url, args.output)
