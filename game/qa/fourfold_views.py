"""Trace the porters' key from the field radio to the station sorter."""
import argparse
from pathlib import Path

from paired_inspection import inspect_views
from rosevault_signal_check import GEOMETRY


CAMERAS = """
  const crew=t.crewView(k,s),machine=t.machineLog(k,s);
  const poses={crew:{...crew,lowPanel:true},machine:{...machine,lowPanel:true},
    radio:crew.alternate,sorter:machine.alternate,relay:t.coverView(k,s),bridge:st[1]};
  if(poses.radio.name!=='Radio link'||poses.sorter.name!=='Sorter pause')
    throw Error('Missing radio or sorter detour');
  for(const p of Object.values(poses)){
    p.closeup={crouching:!!p.lowPanel,y:p.detailHeight??p.y??0};
  }
"""
MATERIALS = {'brass': 'ffBrass', 'ivory': 'ffIvory', 'jaw': 'ffJaw', 'cut': 'ffCut'}
SELECT = """
    if(!['rosevault-radio','rosevault-sorter','frontline-screen-4'].includes(m.id))return m;
    const faces=m.faces.map(f=>f.material==='MATERIAL' ? {...f,material:'mask'+tags[0]} : f);
"""


def compare(before_url, after_url, output):
    report, materials, old, new = inspect_views(
        before_url, after_url, output, world='yerevan', weather='dust', cameras=CAMERAS,
        geometry=GEOMETRY, shaders=MATERIALS, selection=SELECT, editions=('broadsheet', 'fourfold'))
    assert len(old) == 3 and old.keys() == new.keys()
    for mesh in old:
        assert old[mesh]['bounds'] == new[mesh]['bounds'], mesh
    for row in report:
        if row['camera'] != 'bridge':
            assert row['changed'] > 0, row
    for rows in materials.values():
        for row in rows:
            if row['name'] in ('crew', 'radio', 'relay'):
                assert min(row['brass'], row['ivory']) > 0, row
            if row['name'] in ('machine', 'sorter'):
                assert min(row['jaw'], row['cut']) > 0, row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    compare(args.before_url, args.after_url, args.output)
