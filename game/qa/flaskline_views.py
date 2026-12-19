"""Compare the float crew, machine and sluice on two Tideglass Works publications."""
import argparse
from pathlib import Path

from PIL import ImageChops
from playwright.sync_api import sync_playwright

from eastwind_views import photograph
from equipment_comparison import CAPTURE, LOAD, OPEN, write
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


def check_materials(page, poses):
    # Adjacent ropes blend at antialiased edges. Tint just one material at
    # a time so two adjacent colours cannot register as a third feature.
    checks = {}
    for renderer in ('webgl', 'canvas'):
        rows = {}
        for tag, material in MATERIALS.items():
            capture = CAPTURE.replace('/* TAGS */', f"const tags=['{tag}'];")
            capture = capture.replace('/* SELECT */', SELECT.replace('MATERIAL', material))
            data = page.evaluate(capture, dict(world=WORLD, poses=poses, canvas=renderer == 'canvas', updated=True))
            for item in data['features']:
                key = item['name'], item['zoom'], item['tier']
                row = rows.setdefault(key, dict(name=key[0], zoom=key[1], tier=key[2]))
                row[tag] = item[tag]
        checks[renderer] = list(rows.values())
        assert len(rows) == len(poses) * 6
    return checks


def compare(before_url, after_url, output):
    output.mkdir(parents=True, exist_ok=True)
    setup = LOAD.replace('/* CAMERAS */', CAMERAS).replace('/* GEOMETRY */', GEOMETRY)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        pages = [browser.new_page(), browser.new_page()]
        builds = []
        for page, url in zip(pages, (before_url, after_url)):
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(OPEN)
            builds.append(page.evaluate(setup, dict(world=WORLD, weather='rain')))
        old, new = builds
        assert old['revision'] != new['revision']
        for key in ('blocks', 'surfaces', 'cover'):
            assert old[key] == new[key], key
        report = []
        for tag, pose in new['poses'].items():
            assert all(old['poses'][tag][k] == pose[k] for k in ('x', 'y', 'z', 'yaw', 'closeup'))
            for zoom in (1, 2):
                files = [f'{edition}-{tag}-{zoom}.png' for edition in ('eastwind', 'flaskline')]
                a, b = [photograph(page, pose, zoom, output / file) for page, file in zip(pages, files)]
                diff = ImageChops.difference(a, b)
                r, g, blue = diff.split()
                changed = a.width * a.height - ImageChops.lighter(ImageChops.lighter(r, g), blue).histogram()[0]
                report.append(dict(camera=tag, zoom=zoom, files=files, changed=changed, bounds=diff.getbbox()))
                print(tag, zoom, changed)
        materials = check_materials(pages[1], new['poses'])
        write(output/'flaskline-views.json', dict(before=old['revision'], after=new['revision'],
              cameras=new['poses'], previous=old['poses'], priorModels=old['shapes'], models=new['shapes'],
              photos=report, materials=materials, browser=browser.version))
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
