"""Compare the five named Coalclay clues on a fixed camera and the same renderer."""
import argparse
from pathlib import Path

from paired_inspection import inspect_views
from rekindle_check import GEOMETRY

CAMERAS = """
  const crew=t.crewView(k,s),machine=t.machineLog(k,s);
  const poses={jars:crew,yard:crew.alternate,charger:t.coverView(k,s),
    reel:machine,kilns:machine.alternate};
  for(const p of Object.values(poses)){
    p.closeup={crouching:!!p.lowPanel||p===crew||p===machine,y:p.y??0};
  }
"""
SELECT = """
    const faces=m.faces.map(f=>f.material==='MATERIAL' ? {...f,material:'mask'+tags[0]} : f);
"""


def compare(before_url, after_url, output):
    photos, materials, old, new = inspect_views(
        before_url, after_url, output, world="gyumri", weather="snow", cameras=CAMERAS,
        geometry=GEOMETRY, shaders={"feather": "rkFeather", "jaw": "rkJaw"},
        selection=SELECT, editions=("sounding", "rekindle"))
    for mesh in old:
        assert old[mesh]["bounds"] == new[mesh]["bounds"], mesh
    assert len(photos) == 10
    for photo in photos:
        assert photo["changed"] > 0, photo
    for rows in materials.values():
        for row in rows:
            material = "feather" if row["name"] in ("jars", "yard", "kilns") else "jaw"
            assert row[material] > 0, row



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before_url")
    parser.add_argument("after_url")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compare(args.before_url, args.after_url, args.output)
