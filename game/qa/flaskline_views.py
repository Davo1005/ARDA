"""Compare the float crew, machine and sluice on two Tideglass Works publications."""
import argparse
from pathlib import Path

from paired_inspection import inspect_views
from tideglass_flasks_check import GEOMETRY


WORLD = 'tideglass-works'
CAMERAS = """
  const crew=t.crewView(k,s),machine=t.machineLog(k,s);
  const poses={crew:{...crew,lowPanel:true},machine:{...machine,lowPanel:true},
    flasks:crew.alternate,gate:machine.alternate,wheel:t.coverView(k,s),bridge:st[1]};
  if(poses.gate.name!=='Half-raised gate'||poses.flasks.name!=='Sealed flasks')
    throw Error('Missing sluice detour');
  for(const p of Object.values(poses)){
    p.closeup={crouching:!!p.lowPanel,y:p.detailHeight??p.y??0};
  }
"""
MATERIALS = {'sling': 'twSling', 'splice': 'twSplice', 'jaw': 'twJaw',
             'tally': 'twTally', 'seal': 'twSeal', 'pause': 'twAlarm'}
SELECT = """
    if(!['tideglass-pump','tideglass-arm','tideglass-passage'].includes(m.id))return m;
    const faces=m.faces.map(f=>f.material==='MATERIAL' ? {...f,material:'mask'+tags[0]} : f);
"""


def compare(before_url, after_url, output):
    report, materials, _, _ = inspect_views(
        before_url, after_url, output, world=WORLD, weather='rain', cameras=CAMERAS,
        geometry=GEOMETRY, shaders=MATERIALS, selection=SELECT, editions=('eastwind', 'flaskline'))
    for row in report:
        if row['camera'] in ('crew', 'machine', 'flasks'):
            assert row['changed'] > 0, row
    for rows in materials.values():
        for row in rows:
            if row['name'] in ('crew', 'flasks', 'gate'):
                assert min(row['sling'], row['splice'], row['seal']) > 0, row
            if row['name'] == 'machine':
                assert min(row['jaw'], row['tally'], row['pause']) > 0, row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    compare(args.before_url, args.after_url, args.output)
