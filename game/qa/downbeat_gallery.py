"""Compare the five Resonance story stops at both zoom levels."""
import argparse
from pathlib import Path

from downbeat_check import GEOMETRY
from paired_inspection import inspect_views


CAMERAS = """
  const crew=t.crewView(k,s),machine=t.machineLog(k,s);
  const poses={
    crew:{...crew,x:-3.896,yaw:0,detailHeight:-.50},lane:crew.alternate,
    bank:t.coverView(k,s),machine:{...machine,lowPanel:true},strip:machine.alternate
  };
  for(const p of Object.values(poses)){
    p.closeup={crouching:!!p.lowPanel,y:p.detailHeight??p.y??0};
  }
"""
MATERIALS = {"pins": "dbPeg", "teeth": "dbTooth"}
SELECT = """
    const faces=m.faces.map(f=>f.material==='MATERIAL' ? {...f,material:'mask'+tags[0]} : f);
"""


def compare(before_url, after_url, output):
    photos, materials, old, new = inspect_views(
        before_url, after_url, output, world="rio-de-janeiro", weather="pollen", cameras=CAMERAS,
        geometry=GEOMETRY, shaders=MATERIALS, selection=SELECT, editions=("quill", "downbeat"))
    assert old.keys() == new.keys()
    for mesh in old:
        assert old[mesh]["bounds"] == new[mesh]["bounds"], mesh
    for photo in photos:
        assert photo["changed"] > 0, photo
    for rows in materials.values():
        for row in rows:
            material = "pins" if row["name"] in ("crew", "lane") else "teeth"
            assert row[material] > 0, row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before_url")
    parser.add_argument("after_url")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compare(args.before_url, args.after_url, args.output)
