"""Compare the inspectors' route with the projected line in Opal Viaduct."""
import argparse
from pathlib import Path

from opal_span_check import GEOMETRY
from paired_inspection import inspect_views


CAMERAS = """
  const crew=t.crewView(k,s),machine=t.machineLog(k,s);
  const poses={crew:{...crew,lowPanel:true},panels:t.coverView(k,s),machine:{...machine,lowPanel:true},
    chart:crew.alternate,car:machine.alternate,bridge:st[1]};
  if(poses.chart.name!=='Footpath chart'||poses.car.name!=='Stranded car')
    throw Error('Missing detour');
  for(const p of Object.values(poses)){
    p.closeup={crouching:!!p.lowPanel,y:p.detailHeight??p.y??0};
  }
"""
MATERIALS = {'rail': 'spRail', 'boots': 'spBoot', 'beam': 'spBeam', 'outline': 'spGhost'}
SELECT = """
    if(!['survey-van','survey-scanner','survey-splice-panels'].includes(m.id))return m;
    const faces=m.faces.map(f=>f.material==='MATERIAL' ? {...f,material:'mask'+tags[0]} : f);
"""


def compare(before_url, after_url, output):
    report, materials, old, new = inspect_views(
        before_url, after_url, output, world='opal-viaduct', weather='dust', cameras=CAMERAS,
        geometry=GEOMETRY, shaders=MATERIALS, selection=SELECT, editions=('fourfold', 'splice'))
    assert old.keys() == new.keys()
    for mesh in old:
        assert old[mesh]['bounds'] == new[mesh]['bounds'], mesh
    for row in report:
        if row['camera'] in ('crew', 'panels', 'machine'):
            assert row['changed'] > 0, row
    for rows in materials.values():
        for row in rows:
            if row['name'] in ('crew', 'panels'):
                assert min(row['rail'], row['boots']) > 0, row
            if row['name'] in ('machine', 'panels'):
                assert min(row['beam'], row['outline']) > 0, row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    compare(args.before_url, args.after_url, args.output)
