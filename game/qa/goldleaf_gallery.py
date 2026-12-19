"""Compare the five new Glaze Circuit details at both zoom levels."""
import argparse
from pathlib import Path

from goldleaf_check import GEOMETRY
from paired_inspection import inspect_views


CAMERAS = """
  const crew=t.crewView(k,s),machine=t.machineLog(k,s);
  const poses={
    reject:{...machine,lowPanel:true},belt:machine.alternate,vents:t.coverView(k,s),
    tray:crew.alternate,sprout:{...crew,lowPanel:true}
  };
  for(const p of Object.values(poses)){
    p.closeup={crouching:!!p.lowPanel,y:p.detailHeight??p.y??0};
  }
"""
MATERIALS = {"leaf": "glLeaf", "stamp": "glVent", "clamp": "glClamp"}
SELECT = """
    const faces=m.faces.map(f=>f.material==='MATERIAL' ? {...f,material:'mask'+tags[0]} : f);
"""


def compare(before_url, after_url, output):
    photos, materials, old, new = inspect_views(
        before_url, after_url, output, world="seoul", weather="ash", cameras=CAMERAS,
        geometry=GEOMETRY, shaders=MATERIALS, selection=SELECT, editions=("downbeat", "goldleaf"))
    assert old.keys() == new.keys()
    for mesh in old:
        assert old[mesh]["bounds"] == new[mesh]["bounds"], mesh
    for photo in photos:
        assert photo["changed"] > 0, photo
    for rows in materials.values():
        for row in rows:
            material = {"reject": "clamp", "belt": "clamp", "vents": "stamp"}.get(row["name"], "leaf")
            assert row[material] > 0, row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before_url")
    parser.add_argument("after_url")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compare(args.before_url, args.after_url, args.output)
