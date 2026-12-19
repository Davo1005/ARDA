"""Compare the five new Cerulean Lift details at both zoom levels."""
import argparse
from pathlib import Path

from handline_check import GEOMETRY
from paired_inspection import inspect_views


CAMERAS = """
  const crew=t.crewView(k,s),machine=t.machineLog(k,s);
  const poses={
    chest:t.coverView(k,s),brake:{...machine,lowPanel:true},drum:machine.alternate,
    steps:{...crew,lowPanel:false},pulleys:crew.alternate
  };
  for(const p of Object.values(poses)){
    p.closeup={crouching:!!p.lowPanel,y:p.detailHeight??p.y??0};
  }
"""
MATERIALS = {"knot": "hlKnot", "paper": "hlParcel", "lock": "hlLock"}
SELECT = """
    const faces=m.faces.map(f=>f.material==='MATERIAL' ? {...f,material:'mask'+tags[0]} : f);
"""


def compare(before_url, after_url, output):
    photos, materials, old, new = inspect_views(
        before_url, after_url, output, world="lisbon", weather="rain", cameras=CAMERAS,
        geometry=GEOMETRY, shaders=MATERIALS, selection=SELECT, editions=("goldleaf", "handline"))
    assert old.keys() == new.keys()
    for mesh in old:
        assert old[mesh]["bounds"] == new[mesh]["bounds"], mesh
    for photo in photos:
        assert photo["changed"] > 0, photo
    for rows in materials.values():
        for row in rows:
            material = {"brake": "lock", "drum": "lock", "pulleys": "paper"}.get(row["name"], "knot")
            assert row[material] > 0, row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before_url")
    parser.add_argument("after_url")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compare(args.before_url, args.after_url, args.output)
