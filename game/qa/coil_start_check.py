"""Compare the sight of opposing players from published Coil Market, Breakwater, Resonance or Opal Viaduct starting seats."""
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


LEAD_PAIR = [('cyan', 1, 1), ('amber', 1, 1)]
PRIMARY = {
    'tokyo': [*LEAD_PAIR, ('cyan', 1, 8), ('amber', 8, 1)],
    'harbor': LEAD_PAIR,
    'rio-de-janeiro': LEAD_PAIR,
    'opal-viaduct': LEAD_PAIR,
}
LOAD = """async world => {
    const [arena, map] = await Promise.all(['/api/arena?world='+world,'/assets/maps/'+world+'.json']
        .map(async url => {const r=await fetch(url);if(!r.ok)throw Error(url);return r.json()}));
    await view.setArena(arena);
    if(arena.world!==world||map.key!==world||arena.mapId!==map.mapId||!view.depot?.gl)
        throw Error('Missing published '+world+' map or WebGL renderer');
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


def read_masks(page, pose, all_tiers):
    masks = page.evaluate(STANCE_MASK if all_tiers else HIGH_MASK, pose)
    if len(masks) != (len(TIERS) if all_tiers else 1):
        raise AssertionError('Missing detail tier')
    result = []
    for v, c in masks:
        visible, control = silhouette(v), silhouette(c)
        if not control or visible & ~control:
            raise AssertionError(f'Invalid unobstructed actor control at {pose}')
        result.append((visible, control))
    return result


def measure(page, pose, all_tiers):
    masks = read_masks(page, pose, all_tiers)
    return [v.bit_count() for v, _ in masks], [c.bit_count() for _, c in masks]


def contact_sheet(path, photos, rows, directions):
    width, height, label = 600, 338, 31
    sheet = Image.new('RGB', (width * 2, (height + label) * len(directions)), '#172128')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=17)
    for i, key in enumerate(directions):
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


def check(before_url, after_url, output, world='tokyo', retained=False):
    primary = PRIMARY[world]
    output.mkdir(parents=True, exist_ok=True)
    issues, photos, rows, audit = [], {}, [], []
    releases, pages = {}, {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--enable-unsafe-swiftshader']) as browser:
        for edition, url in [('before', before_url), ('after', after_url)]:
            page = browser.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(OPEN)
            releases[edition] = page.evaluate(LOAD, world)
            pages[edition] = page
        for key, low_eye, low_actor in product(primary, (False, True), (False, True)):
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
            if retained:
                if row['before'] != row['after'] or not all(row['after']['unobstructed']):
                    issues.append(f'Changed primary pose or empty control {key}')
            elif not all(row['before']['visible']) and not (low_actor or low_eye):
                issues.append(f'Baseline standing actor unseen {key}')
            if any(row['after']['visible']):
                issues.append(f'Actor remains visible {key}, {row["observerStance"]}/{row["opposingStance"]}')
            rows.append(row)
        contact_sheet(output/'starts.jpg', photos, rows, primary)
        print('Photographed both directions. Checking remaining standing seats at High.', flush=True)
        for team, seat, opposing in product(('cyan','amber'), range(1,9), range(1,9)):
            key = team, seat, opposing
            if key in primary:
                continue
            audit_row = dict(direction=key)
            baseline_mask = None
            for edition, page in pages.items():
                pose = positions(releases[edition], *key, False, False)
                visible, control = read_masks(page, pose, False)[0]
                audit_row[edition] = dict(visible=visible.bit_count(), unobstructed=control.bit_count())
                if baseline_mask is None:
                    baseline_mask = visible, control
                else:
                    audit_row['changedPixels'] = dict(visible=(visible ^ baseline_mask[0]).bit_count(),
                                                      unobstructed=(control ^ baseline_mask[1]).bit_count())
            audit.append(audit_row)
    before = sum(v>0 for row in rows for v in row['before']['visible'])
    after = sum(v>0 for row in rows for v in row['after']['visible'])
    leaks = [r for r in audit if r['after']['visible']]
    survey = {}
    for edition in ('before', 'after'):
        masks = [row[edition] for row in audit]
        survey[edition] = dict(
            hidden=sum(m['visible'] == 0 for m in masks),
            partial=sum(0 < m['visible'] < m['unobstructed'] for m in masks),
            full=sum(m['visible'] == m['unobstructed'] for m in masks))
    def seat_changed(team, seat):
        def feet(release):
            start = release['spawns'][team][seat - 1]
            return start['x'], start['z']
        return feet(releases['before']) != feet(releases['after'])

    changed_seats = []
    fixed_seats = []
    for row in audit:
        if not any(row['changedPixels'].values()):
            continue
        team, origin, target = row['direction']
        rival = 'amber' if team == 'cyan' else 'cyan'
        group = changed_seats if seat_changed(team, origin) or seat_changed(rival, target) else fixed_seats
        group.append(row)
    if retained:
        if releases['before']['spawns'] != releases['after']['spawns']:
            issues.append('Spawn assignment changed')
        if changed_seats or fixed_seats:
            issues.append(f'{len(changed_seats) + len(fixed_seats)} standing directions changed masks')
    report = dict(world=world, retained=retained, method='One opposing Wayfinder per draw. The camera uses its actual stance eye and aims at the opponent. Each edition loads its own published map seats. Retained scene depth is compared to that same pose with cleared depth. Photos use the normal arena renderer. The additional standing survey covers every remaining pair in both directions at High.',
                  before=releases['before'], after=releases['after'], tiers=TIERS, raster=[360,204],
                  comparisonsPerEdition=len(rows)*len(TIERS), beforeVisible=before, afterVisible=after,
                  maxAfterPixels=max(max(row['after']['visible']) for row in rows), photo='starts.jpg', rows=rows,
                  otherStandingHigh=dict(directions=len(audit), summary=survey, afterLeaks=leaks,
                                         newLeaks=[r for r in leaks if r['before']['visible']==0],
                                         changedMasksWithMovedSeat=changed_seats,
                                         changedMasksAtFixedSeats=fixed_seats, rows=audit), issues=issues)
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
    worlds = cli.add_mutually_exclusive_group()
    worlds.add_argument('--breakwater', dest='world', action='store_const', const='harbor',
                        help='compare the two Breakwater lead seats')
    worlds.add_argument('--resonance', dest='world', action='store_const', const='rio-de-janeiro',
                        help='compare the two Resonance lead seats')
    worlds.add_argument('--opal', dest='world', action='store_const', const='opal-viaduct',
                        help='compare the two Opal Viaduct lead seats')
    cli.add_argument('--retained', action='store_true',
                     help='Both editions already protect the primary seats. Require identical spawns and standing masks.')
    cli.set_defaults(world='tokyo')
    args = cli.parse_args()
    check(args.before_url, args.after_url, args.output, args.world, args.retained)
