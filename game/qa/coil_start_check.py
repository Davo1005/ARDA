"""Compare the sight of opposing players from the published Coil Market starting seats."""
import argparse
import base64
import math
from io import BytesIO
from itertools import product
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from switchyard_boarding_check import PHOTO, STANCE_MASK, TIERS, silhouette


PRIMARY = [('cyan', 1, 1), ('amber', 1, 1), ('cyan', 1, 8), ('amber', 8, 1)]
LOAD = """async () => {
    const [arena, map] = await Promise.all(['/api/arena?world=tokyo','/assets/maps/tokyo.json']
        .map(async url => {const r=await fetch(url);if(!r.ok)throw Error(url);return r.json()}));
    await view.setArena(arena);
    if(arena.world!=='tokyo'||map.key!=='tokyo'||arena.mapId!==map.mapId||!view.depot?.gl)
        throw Error('Missing Coil Market map or WebGL renderer');
    for(const team of ['cyan','amber'])if(map.spawns[team]?.length!==8)throw Error('Missing seats');
    window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight;
    return {revision:arena.mapRevision,spawns:map.spawns};
}"""
TIER_LOOP = 'for(const tier of [1,.5,0])'
assert STANCE_MASK.count(TIER_LOOP) == 1
HIGH_MASK = STANCE_MASK.replace(TIER_LOOP, 'for(const tier of [1])')


def positions(info, team, seat, opposing, low_eye, low_target):
    other = 'amber' if team == 'cyan' else 'cyan'
    start = info['spawns'][team][seat - 1]
    end = info['spawns'][other][opposing - 1]
    dx, dz = end['x'] - start['x'], end['z'] - start['z']
    return dict(camera=dict(id='observer', team=team, x=start['x'], y=0, z=start['z'],
                            yaw=math.atan2(dx, dz), crouching=low_eye),
                target=dict(team=other, x=end['x'], y=0, z=end['z'], crouching=low_target))


def measure(page, pose, all_tiers):
    masks = page.evaluate(STANCE_MASK if all_tiers else HIGH_MASK, pose)
    if len(masks) != (len(TIERS) if all_tiers else 1):
        raise AssertionError('Missing detail tier')
    counts, controls = [], []
    for v, c in masks:
        visible, control = silhouette(v), silhouette(c)
        if not control or visible & ~control:
            raise AssertionError(f'Invalid unobstructed actor control at {pose}')
        counts.append(visible.bit_count())
        controls.append(control.bit_count())
    return counts, controls


def contact_sheet(path, photos, rows):
    width, height, label = 600, 338, 31
    sheet = Image.new('RGB', (width * 2, (height + label) * len(PRIMARY)), '#172128')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=17)
    for i, key in enumerate(PRIMARY):
        team, origin, destination = key
        row = next(r for r in rows if tuple(r['direction']) == key and
                   r['observerStance'] == r['opposingStance'] == 'standing')
        for j, edition in enumerate(('before', 'after')):
            result = row[edition]
            other = 'Amber' if team == 'cyan' else 'Cyan'
            text = (f'{edition.upper()}    {team.title()} {origin} to {other} {destination}'
                    f'    |    {result["metres"]:.1f} m    |    {result["visible"][0]} visible px')
            x, y = j * width, i * (height + label)
            draw.text((x + 12, y + 5), text, font=font, fill='#e9f2f5')
            with Image.open(BytesIO(photos[key, edition])) as frame:
                sheet.paste(frame.resize((width, height), Image.Resampling.LANCZOS), (x, y + label))
    sheet.save(path, quality=91, optimize=True)


def check(before_url, after_url, output):
    output.mkdir(parents=True, exist_ok=True)
    issues, photos, rows, audit = [], {}, [], []
    releases, pages = {}, {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--enable-unsafe-swiftshader']) as browser:
        for edition, url in [('before', before_url), ('after', after_url)]:
            page = browser.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(OPEN)
            releases[edition] = page.evaluate(LOAD)
            pages[edition] = page
        for key, low_eye, low_actor in product(PRIMARY, (False, True), (False, True)):
            row = dict(direction=key, observerStance='crouching' if low_eye else 'standing',
                       opposingStance='crouching' if low_actor else 'standing')
            for edition, page in pages.items():
                pose = positions(releases[edition], *key, low_eye, low_actor)
                counts, controls = measure(page, pose, True)
                a, b = pose['camera'], pose['target']
                row[edition] = dict(metres=round(math.hypot(b['x']-a['x'], b['z']-a['z']), 4),
                                    camera=a, target=b, visible=counts, unobstructed=controls)
                if not (low_eye or low_actor):
                    photos[key, edition] = base64.b64decode(page.evaluate(PHOTO, pose))
            if not all(row['before']['visible']) and not (low_actor or low_eye):
                issues.append(f'Rail standing controls missing {key}')
            if any(row['after']['visible']):
                issues.append(f'Actor remains visible {key}, {row["observerStance"]}/{row["opposingStance"]}')
            rows.append(row)
        contact_sheet(output/'starts.jpg', photos, rows)
        print('Photographed both directions. Checking remaining standing seats at High.', flush=True)
        for team, seat, opposing in product(('cyan','amber'), range(1,9), range(1,9)):
            key = team, seat, opposing
            if key in PRIMARY:
                continue
            audit_row = dict(direction=key)
            for edition, page in pages.items():
                pose = positions(releases[edition], *key, False, False)
                counts, controls = measure(page, pose, False)
                audit_row[edition] = dict(visible=counts[0], unobstructed=controls[0])
            audit.append(audit_row)
    before = sum(v>0 for row in rows for v in row['before']['visible'])
    after = sum(v>0 for row in rows for v in row['after']['visible'])
    leaks = [r for r in audit if r['after']['visible']]
    report = dict(world='tokyo', method='One opposing Wayfinder per draw. The camera uses its actual stance eye and aims at the opponent. Each edition loads its own published map seats. Retained scene depth is compared to that same pose with cleared depth. Photos use the normal arena renderer. The additional standing survey covers every remaining pair in both directions at High.',
                  before=releases['before'], after=releases['after'], tiers=TIERS, raster=[360,204],
                  comparisonsPerEdition=len(rows)*len(TIERS), beforeVisible=before, afterVisible=after,
                  maxAfterPixels=max(max(row['after']['visible']) for row in rows), photo='starts.jpg', rows=rows,
                  otherStandingHigh=dict(directions=len(audit), afterLeaks=leaks,
                                         newLeaks=[r for r in leaks if r['before']['visible']==0], rows=audit), issues=issues)
    write(output/'starts.json', report)
    print(f'{before} -> {after} / {report["comparisonsPerEdition"]} primary masks. '
          f'{len(leaks)} other standing directions show actor pixels.', flush=True)
    if issues:
        raise SystemExit(' | '.join(issues))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('before_url')
    cli.add_argument('after_url')
    cli.add_argument('output', type=Path)
    args = cli.parse_args()
    check(args.before_url, args.after_url, args.output)
