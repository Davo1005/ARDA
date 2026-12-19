"""Compare the five Dyer's Cut story stops and two close-ups at both zoom levels."""
import argparse
from pathlib import Path

from dyer_census_check import GEOMETRY
from paired_inspection import inspect_views


CAMERAS = """
  const crew=t.crewView(k,s),machine=t.machineLog(k,s);
  const poses={
    crew:{...crew,lowPanel:true},jars:crew.alternate,cloth:t.coverView(k,s),
    meter:{...machine,lowPanel:true},lens:machine.alternate,
    original:{x:8.233,y:0,z:-16.7,yaw:Math.PI,detailHeight:-.76},
    copy:{x:1,y:0,z:18.6,yaw:Math.PI,lowPanel:true}
  };
  for(const p of Object.values(poses)){
    p.closeup={crouching:!!p.lowPanel,y:p.detailHeight??p.y??0};
  }
"""
MATERIALS = {"barb": "qlBarb", "copy": "qlCopy"}
SELECT = """
    if(!m.id.startsWith('frontline-'))return m;
    const faces=m.faces.map(f=>f.material==='MATERIAL' ? {...f,material:'mask'+tags[0]} : f);
"""


def compare(before_url, after_url, output):
    photos, materials, old, new = inspect_views(
        before_url, after_url, output, world="marrakesh", weather="dust", cameras=CAMERAS,
        geometry=GEOMETRY, shaders=MATERIALS, selection=SELECT, editions=("watchglass", "quill"))
    assert old.keys() == new.keys()
    for mesh in old:
        assert old[mesh]["bounds"] == new[mesh]["bounds"], mesh
    for photo in photos:
        assert photo["changed"] > 0, photo
    for rows in materials.values():
        for row in rows:
            material = "barb" if row["name"] in ("crew", "jars", "cloth", "original") else "copy"
            assert row[material] > 0, row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before_url")
    parser.add_argument("after_url")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compare(args.before_url, args.after_url, args.output)
