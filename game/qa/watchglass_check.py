"""Check the crew's sandglass, its three mounts and the machine's diverted flow."""
import argparse
from pathlib import Path

from breakwater_check import GEOMETRY
from equipment_comparison import compare_equipment


CAMERAS = """const crew=t.crewView(k,s),reserve=t.machineLog(k,s);
  const poses={
    crew:{...crew,lowPanel:true},pump:crew.alternate,
    locker:t.coverView(k,s),reserve:{...reserve,lowPanel:true},feed:reserve.alternate,
    back:{x:-2.19,z:-1.16,yaw:Math.atan2(-.546,-3.84),lowPanel:true},
    south:{x:-3.5,z:-.61,yaw:0,lowPanel:true},
    rear:{x:-4.85,z:.6,yaw:Math.PI}
  };"""

# Assign separate channels to the boat, tank and locker. A gauge on another
# object in the same frame cannot satisfy that subject's test.
TAGS = """const tags=['brass','sand','pickup','stream','stern','tank','clasp'];"""
SELECT = """const labels={
  'frontline-salvage':{wgBrass:'brass',wgSand:'sand'},
  'frontline-foundry':{wgTap:'pickup',wgFlow:'stream'},
  'frontline-folio':{wgSand:'stern',wgFlow:'tank'},
  'frontline-screen-1':{wgSand:'clasp'}
}[m.id];
if(!labels)return m;
const faces=m.faces.map(f=>labels[f.material]?{...f,material:'mask'+labels[f.material]}:f);"""

REQUIRED = {
    'crew': ('brass', 'sand'), 'back': ('brass', 'sand'),
    'pump': ('stern',), 'locker': ('clasp',), 'rear': ('clasp',),
    'reserve': ('pickup', 'stream'), 'south': ('pickup', 'stream'), 'feed': ('tank',),
}


def validate(mode, row, issues):
    for tag in REQUIRED[row['name']]:
        if row[tag] < 4:
            issues.append(f"{mode} {row['name']} {row['zoom']}× tier {row['tier']} lost {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='harbor', title='Watchglass',
                      weather='rain', cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS,
                      select=SELECT, pairs=[('crew','back'), ('reserve','south'), (), ('locker','rear')],
                      edges={}, validate=validate, filename='watchglass.json',
                      method='Read the sand under the neck on the tug, hose and locker. '
                             'Check the diverted flow on the charge bank and roof tank.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
