"""Check the old book, window and both ends of the barricade at both zooms."""
import argparse
import base64
import hashlib
import math
from pathlib import Path

from playwright.sync_api import sync_playwright
from frontline_render_check import OPEN, write
from glint_capture import FRAME, LOAD
from vellum_check import CLOSE


CAMERAS = """
async () => {
    const {crewView, machineLog, coverView, fieldStory} = await import('/frontline-tour.js');
    const key='cinder-library', scene=view.scene;
    const story=fieldStory(key, crewView(key,scene), coverView(key,scene), machineLog(key,scene));
    const selected=['Empty shelf','Patched window','Paper moth','Book barricade'];
    return story.views.filter(v=>selected.includes(v.name)).map(v=>({
        name:v.name,x:v.x,z:v.z,yaw:v.yaw,height:v.detailHeight||0
    }));
}
"""


def review(browser, base, folder):
    page = browser.new_page()
    page.goto(base.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision = page.evaluate(LOAD.replace('width:640px;height:360px','width:960px;height:540px')
                             .replace('view.art.skyline','view.art?.skyline'), 'cinder-library')
    views = page.evaluate(CAMERAS)
    assert len(views) == 4, views
    for name, (x,z,u,v,_) in CLOSE.items():
        views.append(dict(name=name.removesuffix('-2x'),x=x,z=z,yaw=math.atan2(u-x,v-z),height=0))
    frame = FRAME.replace('const canvas=view.canvas;', """
        view.exploreMagnified=pose.zoom===2;
        if(view.exploreMagnified)camera.y=pose.height;
        const canvas=view.canvas;""")
    folder.mkdir(exist_ok=True,parents=True)
    rows = {}
    for i, camera in enumerate(views,1):
        for zoom in (1,2):
            pose = dict(**camera,zoom=zoom)
            encoded, hues = page.evaluate(frame, dict(pose=pose, modern=True))
            data = base64.b64decode(encoded)
            key = f'{i:02}-{zoom}x.webp'
            (folder/key).write_bytes(data)
            rows[key] = dict(pose=pose,colours=hues,sha256=hashlib.sha256(data).hexdigest())
    page.close()
    return revision, rows


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('previous')
    parser.add_argument('current')
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        old, before = review(browser, args.previous, args.output/'before')
        new, after = review(browser, args.current, args.output/'after')
    assert old != new and before == after
    write(args.output/'panels.json', dict(before=old,after=new,identical=after))
    print(len(after),'camera and zoom pairs identical')
