"""Photograph two releases and isolate small materials one at a time in both renderers."""
from PIL import ImageChops
from playwright.sync_api import sync_playwright

from eastwind_views import photograph
from equipment_comparison import CAPTURE, LOAD, OPEN, write


def check_materials(page, poses, world, shaders, selection):
    # Adjacent features blend at antialiased edges. Tint just one material at
    # a time so two adjacent colours cannot register as a third feature.
    checks = {}
    for renderer in ('webgl', 'canvas'):
        rows = {}
        for tag, material in shaders.items():
            capture = CAPTURE.replace('/* TAGS */', f"const tags=['{tag}'];")
            capture = capture.replace('/* SELECT */', selection.replace('MATERIAL', material))
            data = page.evaluate(capture, dict(world=world, poses=poses, canvas=renderer == 'canvas', updated=True))
            for item in data['features']:
                key = item['name'], item['zoom'], item['tier']
                row = rows.setdefault(key, dict(name=key[0], zoom=key[1], tier=key[2]))
                row[tag] = item[tag]
        checks[renderer] = list(rows.values())
        assert len(rows) == len(poses) * 6
    return checks


def inspect_views(before_url, after_url, output, *, world, weather, cameras, geometry,
                  shaders, selection, editions):
    output.mkdir(parents=True, exist_ok=True)
    setup = LOAD.replace('/* CAMERAS */', cameras).replace('/* GEOMETRY */', geometry)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        pages = [browser.new_page(), browser.new_page()]
        builds = []
        for page, url in zip(pages, (before_url, after_url)):
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(OPEN)
            builds.append(page.evaluate(setup, dict(world=world, weather=weather)))
        old, new = builds
        assert old['revision'] != new['revision']
        for key in ('blocks', 'surfaces', 'cover'):
            assert old[key] == new[key], key
        report = []
        for tag, pose in new['poses'].items():
            assert all(old['poses'][tag][k] == pose[k] for k in ('x', 'y', 'z', 'yaw', 'closeup'))
            for zoom in (1, 2):
                files = [f'{edition}-{tag}-{zoom}.png' for edition in editions]
                a, b = [photograph(page, pose, zoom, output / file) for page, file in zip(pages, files)]
                diff = ImageChops.difference(a, b)
                r, g, blue = diff.split()
                changed = a.width * a.height - ImageChops.lighter(ImageChops.lighter(r, g), blue).histogram()[0]
                report.append(dict(camera=tag, zoom=zoom, files=files, changed=changed, bounds=diff.getbbox()))
                print(tag, zoom, changed)
        materials = check_materials(pages[1], new['poses'], world, shaders, selection)
        write(output / f"{editions[1]}-views.json", dict(before=old['revision'], after=new['revision'],
              cameras=new['poses'], previous=old['poses'], priorModels=old['shapes'], models=new['shapes'],
              photos=report, materials=materials, browser=browser.version))
        return report, materials, old['shapes'], new['shapes']
