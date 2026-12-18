"""Photograph Switchyard boarding seats and measure reciprocal spawn visibility on two releases."""
import argparse
import base64
import math
from io import BytesIO
from itertools import product
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from platform_cover_check import ACTOR_MASK


TIERS = ['High', 'Balanced', 'Low']
SLOTS = {1: 8, 8: 13}  # WorldCatalog's lead and rear seats on each platform.
TEAMS = ('cyan', 'amber')
PHOTO_ROWS = [('cyan', 1, 1), ('amber', 8, 1), ('amber', 1, 8), ('cyan', 8, 8)]

LOAD = """async () => {
    const arena = await (await fetch('/api/arena?world=depot')).json();
    await view.setArena(arena);
    if (arena.world !== 'depot' || !arena.mapRevision || !view.depot?.gl) throw Error('Missing Switchyard');
    const response = await fetch('/assets/depot/boarding.json');
    if (!response.ok && response.status !== 404) throw Error('Boarding asset HTTP '+response.status);
    const x = response.ok ? (await response.json()).x : 0;
    if (!Number.isFinite(x)) throw Error('Invalid boarding stripe');
    const {eyeHeight} = await import('/movement-stance.js');
    window.boardingEyeHeight = eyeHeight;
    return {revision:arena.mapRevision, boardingX:x, source:response.ok ? 'boarding.json' : 'legacy'};
}"""

# The platform mask uses a fixed 1.33 m standing eye. Retain its actor, depth
# passes, focal length and alpha threshold, substituting only the actual eye.
MASK_EYE = '4500,255,1.33,[],view.floorAt.heightAt'
assert ACTOR_MASK.count(MASK_EYE) == 1
STANCE_MASK = ACTOR_MASK.replace(MASK_EYE, '4500,255,boardingEyeHeight(camera),[],view.floorAt.heightAt')

PHOTO = """async ({camera,target}) => {
    const peer = {id:'porter',modelId:'wayfinder',activeSlot:19,grounded:true,
        walkPhase:0,walkAmount:0,yaw:camera.yaw+Math.PI,...target};
    view.environmentDetail=1;
    view.render(camera,[peer],camera.yaw,4500,false);
    await new Promise(resolve=>requestAnimationFrame(resolve));
    view.render(camera,[peer],camera.yaw,4500,false);
    if(view.depot.gl.getError())throw Error('WebGL photograph failed');
    return view.canvas.toDataURL('image/png').split(',')[1];
}"""


def positions(team, eye_slot, other_slot, x, eye_low, actor_low):
    sign = -1 if team == 'cyan' else 1
    camera = dict(id='viewer', x=x, y=0, z=sign*SLOTS[eye_slot],
                  yaw=0 if sign < 0 else math.pi, team=team, crouching=eye_low)
    target = dict(x=x, y=0, z=-sign*SLOTS[other_slot], team='amber' if sign < 0 else 'cyan',
                  crouching=actor_low)
    return dict(camera=camera, target=target)


def silhouette(encoded):
    return int.from_bytes(base64.b64decode(encoded), 'little')


def capture_sheet(path, photos, rows):
    width, height, label = 600, 338, 31
    sheet = Image.new('RGB', (width*2, (height+label)*len(PHOTO_ROWS)), '#172128')
    pen = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=17)
    for i, key in enumerate(PHOTO_ROWS):
        team, slot, other = key
        row = next(r for r in rows if (r['observerTeam'], r['observerSlot'], r['opposingSlot']) == key
                   and r['observerStance'] == r['opposingStance'] == 'standing')
        for col, edition in enumerate(('before', 'after')):
            x, y = col*width, i*(height+label)
            opposing = 'Amber' if team == 'cyan' else 'Cyan'
            caption = (f'{edition.upper()}    {team.title()} {slot} to {opposing} {other}'
                       f'    |    {row["distanceM"]} m    |    {row[edition][0]} visible px')
            pen.text((x+12, y+5), caption, font=font, fill='#e9f2f5')
            with Image.open(BytesIO(photos[(key, edition)])) as frame:
                sheet.paste(frame.resize((width, height), Image.Resampling.LANCZOS), (x, y+label))
    sheet.save(path, quality=91, optimize=True)


def check(before_url, after_url, output):
    output.mkdir(parents=True, exist_ok=True)
    rows, photos, issues = [], {}, []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--enable-unsafe-swiftshader']) as browser:
        releases, pages = {}, {}
        for edition, url in [('before', before_url), ('after', after_url)]:
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            releases[edition] = page.evaluate(LOAD)
            pages[edition] = page
        if releases['before']['boardingX'] != 0 or releases['after']['source'] != 'boarding.json':
            issues.append('Expected a centre-track baseline and a published boarding stripe')
        for team, eye_slot, other_slot, eye_low, actor_low in product(TEAMS, SLOTS, SLOTS, (False, True), (False, True)):
            key = (team, eye_slot, other_slot)
            row = dict(observerTeam=team, observerSlot=eye_slot, opposingSlot=other_slot,
                       observerStance='crouching' if eye_low else 'standing',
                       opposingStance='crouching' if actor_low else 'standing', distanceM=SLOTS[eye_slot]+SLOTS[other_slot])
            references = {}
            for edition, page in pages.items():
                pose = positions(*key, releases[edition]['boardingX'], eye_low, actor_low)
                masks = page.evaluate(STANCE_MASK, pose)
                assert len(masks) == len(TIERS)
                visible, controls = zip(*[(silhouette(v), silhouette(c)) for v, c in masks], strict=True)
                if any(not c or v & ~c for v, c in zip(visible, controls)):
                    raise AssertionError(f'Invalid unobstructed actor control on {edition} {row}')
                row[edition] = [v.bit_count() for v in visible]
                references[edition] = controls
                if key in PHOTO_ROWS and not (eye_low or actor_low):
                    photos[(key, edition)] = base64.b64decode(page.evaluate(PHOTO, pose))
            if references['before'] != references['after']:
                issues.append(f'Unobstructed silhouette changed at {key} ({row["observerStance"]}/{row["opposingStance"]})')
            row['possibleBefore'] = [v.bit_count() for v in references['before']]
            row['possibleAfter'] = [v.bit_count() for v in references['after']]
            if not (eye_low or actor_low) and not all(row['before']):
                issues.append(f'Baseline standing control unseen at {key}')
            rows.append(row)
    leaking = [r for r in rows if any(r['after'])]
    if leaking:
        issues.append(f'{len(leaking)} of {len(rows)} directions and stance combinations retain visible actor pixels')
    capture_sheet(output/'boarding.jpg', photos, rows)
    report = dict(world='depot', **releases, tiers=TIERS, raster=[360, 204],
                  method='One opposing Wayfinder at a time, at the WorldCatalog boarding coordinates. '
                         'Each 360 × 204 count uses retained scene depth and a depth-cleared silhouette control '
                         'at the game stance eye. Pixel arrays follow tier order. Photos are ordinary 800 × 450 '
                         'standing ArenaView frames at High detail. Caption counts refer to the mask raster.',
                  slotZ={'cyan': {'1': -8, '8': -13}, 'amber': {'1': 8, '8': 13}},
                  directions=8, comparisons=len(rows)*len(TIERS),
                  beforeVisible=sum(v>0 for r in rows for v in r['before']),
                  afterVisible=sum(v>0 for r in rows for v in r['after']),
                  maxAfterPixels=max(max(r['after']) for r in rows),
                  rows=rows, photo='boarding.jpg', issues=issues)
    write(output/'boarding.json', report)
    print(f'{report["beforeVisible"]} -> {report["afterVisible"]} visible of {report["comparisons"]} masks, '
          f'maximum {report["maxAfterPixels"]} actor pixels after.', flush=True)
    if issues:
        raise SystemExit(' | '.join(issues))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('before_url')
    cli.add_argument('after_url')
    cli.add_argument('output', type=Path)
    args = cli.parse_args()
    check(args.before_url, args.after_url, args.output)
