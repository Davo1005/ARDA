"""Measure Cinder Library target geometry and ordinary colour using signed room poses.

Run against the Skiff server first and pass --compare with its output on Nightfold.
Only browser-local instrumentation changes the prop. All world files stay intact.
"""
import argparse
import hashlib
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from rainfold_visibility import character, write
from skiff_readability import INSTALL, load, sample, scene

# The Skiff probe supplies two independent depth-tested masks. Here we also
# render the natural body without its held prop, keeping the same skeleton,
# actor order, model, lighting, equipment slot and sample time.
PROBE = INSTALL.replace("others.length!==14||", "![0,14].includes(others.length)||").replace(
    "const empty=frame(others), shot=frame([...others,peer]);",
    """const empty=frame(others);
   let bare;
   try{
     window.omitProp=target;
     bare=frame([...others,peer]);
   }finally{window.omitProp=null}
   const shot=frame([...others,peer]);
   let bodyRGB=0,bodyPeak=0,propRGB=0,propPeak=0;""").replace(
    "if(body[i+3])b++;",
    """if(body[i+3]){
       b++;
       const diff=Math.max(...[0,1,2].map(k=>Math.abs(bare[i+k]-empty[i+k])));
       bodyRGB+=diff>0;
       bodyPeak=Math.max(bodyPeak,diff);
     }""").replace(
    "pixels.push([i/4,full[i+3],body[i+3],...d]);",
    """const prop=Math.max(...[0,1,2].map(k=>Math.abs(shot[i+k]-bare[i+k])));
     propRGB+=prop>0;
     propPeak=Math.max(propPeak,prop);
     pixels.push([i/4,full[i+3],body[i+3],...d,...[0,1,2].map(k=>bare[i+k]-empty[i+k])]);""").replace(
    "const row={n,b,sum,rgb,peak,strong,", "const row={n,b,sum,rgb,peak,strong,bodyRGB,bodyPeak,propRGB,propPeak,")

LIBRARY = 'cinder-library'
STANCES = ('SS', 'CS', 'SC', 'CC')
ANGLES = (13, 14, 15, 94)
OFFSETS = list(range(-550, 551, 50))


def trials(data):
    """Recreate the native room or duel and the camera's recorded firing yaw."""
    poses, groups = {}, {}
    for row in data['trials']:
        pair, stance, aim = row['id'].split('/')
        sh, target = pair.split('>')
        model = row['model']
        fixture = row['fixture']
        roster = {k: character(k, walkPhase=0, walkAmount=0, **feet)
                  for k, feet in data['poses'].items() if k in (sh, target) or fixture == 'occupied'}
        camera = roster.pop(sh)
        camera.update(yaw=row['yaw'], crouching=stance[0] == 'C', modelId=model)
        roster[target].update(crouching=stance[1] == 'C', modelId=model)
        key = f"{row['id']}/{model}/{fixture}"
        assert row['actualRecipient'] in (None, target) and key not in poses
        groups[key] = 'damage' if row['actualRecipient'] else 'blocked'
        poses[key] = dict(camera=camera, actors=list(roster.values()), target=target, timeMs=4500)
    assert Counter(groups.values()) == {'damage': 540, 'blocked': 96}
    return poses, groups


def stats(records, groups):
    fields = ('n', 'b', 'rgb', 'bodyRGB', 'propRGB', 'strong')
    result = {}
    for mode, rows in records.items():
        result[mode] = {}
        for group in sorted(set(groups.values())):
            batch = [rows[k] for k, g in groups.items() if g == group]
            counts = {name: sum(r[name] > 0 for r in batch) for name in fields}
            counts['equipmentOnly'] = sum(r['rgb'] > 0 and not r['b'] for r in batch)
            counts['tested'] = len(batch)
            result[mode][group] = counts
    return result


def read(page, queries, examples=(), photos=None):
    rows = sample(page, queries, examples, {} if photos is None else photos)
    for mode in rows.values():
        for row in mode.values():
            assert row['b'] <= row['n'] and row['bodyRGB'] <= row['b']
            # Include all per-pixel results in parity without duplicating hundreds
            # of thousands of integers in the main comparison.
            row['digest'] = hashlib.sha256(str(row.pop('pixels')).encode()).hexdigest()
    return rows


def control(page, data):
    queries, groups = trials(data)
    rows = read(page, queries)
    counts = stats(rows, groups)
    assert counts['on']['blocked']['n'] == counts['off']['blocked']['n'] == 0
    assert counts['on']['damage']['n'] == 540
    print('Static', counts, flush=True)
    return dict(counts=counts, rows=rows)


def receipt(args, name, record):
    if args.compare:
        old = load(args.compare/name)
        assert old['observations'] == record['observations'], f'{name} parity failed'
        record['comparedTo'] = old['revision']
    write(args.output/name, record)



def transitions(records, labels):
    summary = {}
    for lane in sorted({k.rsplit('/', 1)[0] for k in labels}):
        ids = sorted((k for k in labels if k.startswith(lane+'/')), key=lambda k: labels[k]['tick'])
        assert [labels[k]['offsetMm'] for k in ids] == OFFSETS
        summary[lane] = dict(hits=[labels[k]['offsetMm'] for k in ids if labels[k]['victim']=='c5'])
        for mode, readings in records.items():
            summary[lane][mode] = {
                field: [labels[k]['offsetMm'] for k in ids if readings[k][field]]
                for field in ('n', 'b', 'rgb', 'bodyRGB', 'propRGB', 'strong')
            }
    return summary


def sheet(path, photos, labels):
    """Paired views of the same lane, at the same instant, with no marks on the source pixels."""
    path.mkdir(parents=True, exist_ok=True)
    canvas = Image.new('RGB', (1230, 1272), '#122330')
    draw = ImageDraw.Draw(canvas)
    try:
        title = ImageFont.truetype('segoeuib.ttf', 23)
        font = ImageFont.truetype('segoeui.ttf', 16)
        bold = ImageFont.truetype('segoeuib.ttf', 16)
    except OSError:
        title = bold = font = ImageFont.load_default()
    def label(x, y, text, color='#dfeafb', face=font):
        draw.text((x, y), text, fill=color, font=face)
    label(22, 13, 'CINDER LIBRARY    /    A7 looking at C5    /    Aim 14', '#f4cf8c', title)
    label(22, 55, 'The shooter stance comes first. S means standing and C means crouching. Each step moves both players 50 mm.')
    label(22, 81, 'The central 30 × 16 pixels appear at 7×. Counts show body pixels without equipment, then total pixels with equipment.')
    label(22, 119, 'Room result', '#f4cf8c', bold)
    for i, tag in enumerate(('Native · off', 'Native · smooth', 'Delayed · off', 'Delayed · smooth')):
        label(260 + i*242, 119, tag, '#f4cf8c', bold)
    cases = (('SS',-50), ('SS',0), ('SS',50), ('SS',100), ('SS',150), ('CS',0), ('SC',0), ('CC',0))
    for j, (stance, mm) in enumerate(cases):
        k = f'a7>c5/{stance}/14/{mm}'
        y = 158 + 138*j
        hit = labels[k]['victim']=='c5'
        label(22, y+19, f'{stance}   {mm:+d} mm', face=bold)
        label(22, y+51, 'C5 hit' if hit else 'No damage', '#80ebbd' if hit else '#f4cf8c')
        for i, (render, mode) in enumerate((('native','off'), ('native','on'), ('delayed','off'), ('delayed','on'))):
            img, row = photos[render][k,mode]
            x = 260 + i*242
            canvas.paste(img.crop((165,94,195,110)).resize((210,112),Image.Resampling.NEAREST), (x,y))
            label(x, y+112, f"{row['b']} / {row['n']} px   ·   Peak RGB {row['peak']}")
    canvas.save(path/'lantern.png')


def movement(page, data, output):
    poses, labels = data['poses'], data['labels']
    assert len(poses)==len(labels)==len(ANGLES)*len(OFFSETS)*len(STANCES)
    groups = {k: 'damage' if row['victim']=='c5' else 'noDamage' for k, row in labels.items()}
    assert Counter(groups.values()) == {'damage': 36, 'noDamage': 332}
    selected = {f'a7>c5/{stance}/14/0' for stance in STANCES}
    selected.update(f'a7>c5/SS/14/{mm}' for mm in (-50, 50, 100, 150))
    assert selected <= poses.keys()
    delayed = {}
    for k, q in poses.items():
        assert len(q['actors'])==15 and q['target']==q['presented']['id']=='c5'
        delayed[k] = {**q, 'actors':[q['presented'] if a['id']=='c5' else a for a in q['actors']]}
    photos, observed = {}, {}
    for tag, batch in (('native', poses), ('delayed', delayed)):
        photos[tag] = {}
        rows = read(page, batch, selected, photos[tag])
        counts = stats(rows, groups)
        print(tag, counts, flush=True)
        observed[tag] = dict(counts=counts, timeline=transitions(rows, labels), rows=rows)
    sheet(output, photos, labels)
    return observed


def run(args):
    source = args.native
    data = load(source)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page, revision = scene(browser, args.url, LIBRARY)
        assert revision == data['revision']
        page.evaluate(PROBE)
        static = 'trials' in data
        name = 'static.json' if static else 'motion.json'
        observed = control(page, data) if static else movement(page, data, args.output)
        receipt(args, name, dict(
            revision=revision, chrome=browser.version,
            nativeSHA256=hashlib.sha256(source.read_bytes()).hexdigest(),
            method=('Chrome WebGL High, logical 360x204. Off uses 360x204 then on uses 360x408 with '
                    'final resolve. n and b count pixels with target alpha with gear and body only. '
                    'RGB compares the ordinary frame against an omitted target inside the matching '
                    'mask. bodyRGB omits only attached equipment and propRGB compares normal to '
                    'body-only. Peaks are maximum absolute channel changes. strong requires at least '
                    'six code values and is not a recognition threshold. digest covers sparse linear '
                    'indices, full and body alpha, signed full and body RGB changes in row order. '
                    'Body means any part of the rig including clothing, excluding the held attachment.'),
            observations=observed))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('native', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--compare', type=Path)
    run(parser.parse_args())
