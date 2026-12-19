"""Compare the rescue cradle on the signed chart and under the last carriage."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from opal_span_check import GEOMETRY


CAMERAS = """const poses={
    chart:{x:4.602,z:-20.26,yaw:0},span:{x:14.45,z:22,yaw:Math.PI+.095,detailHeight:11.5},
    crew:t.crewView(k,s),back:{x:-10,z:-8.4,yaw:Math.PI},
    machine:t.machineLog(k,s),opposite:{x:5.27,z:6.28,yaw:Math.atan2(-2.27,3.22),lowPanel:true},
    rear:{x:4.602,z:-8.05,yaw:Math.PI},
    start:{x:-5,z:-19.25,yaw:0},old:{x:0,z:-20,yaw:0},
    van:st[0],approach:st[1],scanner:st[2],return:t.returnCrossing(k,s),
    plan:{x:2.7,z:-18.92,yaw:Math.atan2(1.9,4.65)}};"""

TAGS = """const tags=['bucket','cord','stripe','wheel'];"""
SELECT = """const names={hoistRed:'bucket',hoistCord:'cord',hoistLight:'stripe',hoistWheel:'wheel'};
      const faces=m.faces.map(f=>names[f.material]?{...f,material:'mask'+names[f.material]}:f);"""


def validate(mode, row, issues):
    if row['name'] not in ('chart', 'span', 'plan'):
        return
    tags = ['bucket', 'stripe', 'cord']
    if row['zoom'] == 2:
        tags.append('wheel')
    for tag in tags:
        if row[tag] < 4:
            issues.append(f"{mode} {row['name']} {row['zoom']}× tier {row['tier']} lost {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='opal-viaduct',
                      title='Opal Viaduct', weather='dust',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'opposite')],
                      walls={(4, -14): ('chart', 'rear')},
                      edges={'chart': -.5, 'rear': -.5, 'opposite': -.665}, validate=validate, filename='winch.json',
                      method='Check the striped rescue cradle on the station drawing and below the car. '
                             'Read the pulley wheels at 2× and sample the old and new viewpoint.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
