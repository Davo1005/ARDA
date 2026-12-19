"""Compare the Switchyard east reader and both ends of the crew's bypass."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from switchyard_tram_check import LOCK_GEOMETRY, PLATES

CAMERAS = """const poses={
    reader:{x:10.47,z:0,yaw:-Math.PI/2,lowPanel:true},
    bypass:{x:9.8,z:1.29,yaw:Math.atan2(-2.65,-.56),lowPanel:true},
    north:{x:7.105,z:3.24,yaw:Math.PI,lowPanel:true},
    south:{x:7.105,z:-3.24,yaw:0,lowPanel:true},
    northRun:{x:8.74,z:3.58,yaw:Math.atan2(-1.665,-3.58)},
    southRun:{x:8.74,z:-3.58,yaw:Math.atan2(-1.665,3.58)},
    lever:{x:-10.47,z:0,yaw:Math.PI/2,lowPanel:true},
    crank:{x:-7.96,z:-1.67,yaw:Math.atan2(.67,-2.08),lowPanel:true}
};"""
TAGS = "const tags=['eye','lead','ferrule','stop','band','lever','crank'];"
SELECT = """
      const labels={
        'frontline-screen-6':{yardSensor:'masklever'},
        'frontline-screen-7':{flGlow:'maskeye',semRails:'masklead',yardLead:'maskferrule',yardSensor:'maskstop'},
        'frontline-screen-9':{yardSensor:'maskcrank'}
      }[m.id];
      if(!labels)return m;
      const faces=m.faces.map(f=>{
        const end=m.id==='frontline-screen-7'&&f.indices.every(i=>Math.abs(m.vertices[i][0])===.5);
        const id=end&&f.material==='yardSensor'?'maskband':labels[f.material];
        return id?{...f,material:id}:f;
      });
"""


def validate(mode, row, issues):
    required = {
        'reader': ['eye', 'stop', 'lead', 'ferrule'],
        'bypass': ['lead', 'ferrule'],
        'north': ['band'], 'south': ['band'],
        'northRun': ['eye'], 'southRun': ['eye'],
        'lever': ['lever'], 'crank': ['crank']
    }
    for tag in required[row['name']]:
        if row[tag] < 4:
            issues.append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")


def check(before, after, output):
    # Build the depth reference from only the three added strips. The old
    # plate and the gantry remain in place for the actor silhouettes.
    east = dict(PLATES[1], x=7.075, w=.15)
    south = dict(east, z=-.025, d=3.05)
    both = dict(east, d=3.1)
    compare_equipment(before, after, output, world='depot', title='Switchyard', weather='ash',
                      cameras=CAMERAS, geometry=LOCK_GEOMETRY, tags=TAGS, select=SELECT,
                      east_extensions=[(PLATES[1], east)], south_extensions=[(east, south)],
                      north_extensions=[(south, both)], pairs=[], walls={(6, 0): ('reader',)},
                      edges={'reader': .535}, validate=validate, filename='reader.json',
                      method='Stand on the siding and sight past the gantry. Compare both end caps, '
                             'the two leads and the unchanged manual switch and crank.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
