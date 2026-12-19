"""Replay all five Watchglass story cameras and the wider Battery feed detour."""
import argparse
from pathlib import Path

from breakwater_check import GEOMETRY
from paired_inspection import inspect_views

CAMERAS = """
  const crew=t.crewView(k,s),machine=t.machineLog(k,s);
  const poses={
    crew:{...crew,lowPanel:true},pump:crew.alternate,locker:t.coverView(k,s),
    reserve:{...machine,lowPanel:true},feed:machine.alternate,
    roof:{...machine.alternate,yaw:-1.01,detailHeight:3.13}
  };
  for(const p of Object.values(poses)){
    p.closeup={crouching:!!p.lowPanel,y:p.detailHeight??p.y??0};
  }
"""
MATERIALS = {"sand": "wgSand", "stream": "wgFlow"}
SELECT = """
    if(!m.id.startsWith('frontline-'))return m;
    const faces=m.faces.map(f=>f.material==='MATERIAL' ? {...f,material:'mask'+tags[0]} : f);
"""


def compare(before_url, after_url, output):
    photos, materials, old, new = inspect_views(
        before_url, after_url, output, world="harbor", weather="rain", cameras=CAMERAS,
        geometry=GEOMETRY, shaders=MATERIALS, selection=SELECT, editions=("watermark", "watchglass"))
    assert old.keys() == new.keys()
    for mesh in old:
        assert old[mesh]["bounds"] == new[mesh]["bounds"], mesh
    for photo in photos:
        assert photo["changed"] > 0, photo
    for rows in materials.values():
        for row in rows:
            material = "sand" if row["name"] in ("crew", "pump", "locker") else "stream"
            assert row[material] > 0, row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before_url")
    parser.add_argument("after_url")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compare(args.before_url, args.after_url, args.output)
