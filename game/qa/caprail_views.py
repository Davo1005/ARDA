"""Caprail. Compare actual steps through the narrow aisle of the east loft."""
import argparse
import json
from math import atan2, hypot
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from breakwater_views import INTERVALS, GAIT
from keelturn_views import (ROOT, VERIFY, WORLD, player, OPEN, LOAD, DRAW, save, sha,
                            measure, read_book, clearance, ENGINES)

OUT = ROOT/'caprail/views'
WORK = Path('.local-check/caprail-views')
TRACES = Path('.local-check/caprail-trace')
STAGES = ('before', 'after')
BLOCKS = {26:dict(x=22.25,z=16.8125,w=.10,d=2.625),
          20:dict(x=21,z=14.22,w=6,d=.24),
          22:dict(x=23.88,z=17,w=.24,d=5.8)}
# Fixed observer positions on opposite teams, then the point to look at.
CAMERAS = {
    'c4': {26:(18.81,16.74,21.49,16.27), 20:(20.48,17.52,21.66,14.78),
           22:(18.79,17.32,22.90,15.05)},
    'a2': {26:(17.58,16.78,21.44,16.19), 20:(19.02,17.56,21.61,14.83),
           22:(20.36,16.48,23.06,15.02)}
}
VARIANTS = (90,16,36)
VIEWS = {}
for runner, rail, turn in [('c4',529,625),('a2',281,329)]:
    for wall, tick in zip(BLOCKS, (rail,rail+8,rail+18)):
        VIEWS[f'{runner}-90-{wall}'] = (runner,90,wall,tick)
    for replacement in (16,36):
        for phase, tick in (('step',turn),('wall',turn+2)):
            VIEWS[f'{runner}-{replacement}-{phase}'] = (runner,replacement,22,tick)


def observer(seat, wall):
    x,z,u,v = CAMERAS[seat][wall]
    return player('a1' if seat=='c4' else 'c1',(x,3.2,z,atan2(u-x,v-z)),True)


def traces(stage, replacement, folder=None):
    name = f'{stage}-{replacement}.json'
    archive = OUT.parent/'traces'/(name+'.gz')
    path = folder/name if folder and (folder/name).is_file() else archive
    book, meta = read_book(path)
    assert book['intervalsMs'] == INTERVALS and book['replacement'] == replacement
    runs = {}
    for seat in CAMERAS:
        run = runs[seat] = book['traces'][seat]
        assert run['model']=='fitter' and run['activeSlot']==19
        assert run['team']==('cyan' if seat=='c4' else 'amber')
        ms = 0
        for i,f in enumerate(run['frames']):
            dt = INTERVALS[i%8]
            if dt==71 and (replacement==90 or i==book['changedTicks'][seat]):
                dt = replacement
            assert f['tick']==i and f['ms']==ms and f['dt']==dt
            ms += dt
    return runs, meta


def samples(page, run):
    steps = []
    for f in run['frames']:
        bot = player(run['team'][0]+str(run['slot']+1), [f[k] for k in ('x','y','z','yaw')])
        bot.update(team=run['team'],isMoving=f['isMoving'],wallContactSequence=f['contacts'])
        steps.append(dict(bot=bot,time=4500+f['ms']+f['dt']))
    limbs = page.evaluate(GAIT,steps)
    return [dict(**s['bot'],**pose) for s,pose in zip(steps,limbs,strict=True)]


def capture(stage, url):
    folder = WORK/stage
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=640,height=360))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        rev = page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
        for index,b in BLOCKS.items():
            live = page.evaluate('id=>view.layout.blocks[id]',index)
            assert all(live[k]==v for k,v in b.items())
        result = dict(chrome=browser.version,tapes={},rows={})
        for replacement in VARIANTS:
            runs,meta = traces(stage,replacement,TRACES)
            assert rev==meta['mapRevision']
            result['tapes'][str(replacement)] = meta
            poses = {seat:samples(page,run) for seat,run in runs.items()}
            for tag,(seat,variant,wall,tick) in VIEWS.items():
                if variant!=replacement:
                    continue
                cam = observer(seat,wall)
                assert page.evaluate(VERIFY,[[cam[k] for k in ('x','y','z')]])==[True], tag
                bot = poses[seat][tick]
                assert bot['id']==seat and hypot(cam['x']-bot['x'],cam['z']-bot['z'])>.9
                f = runs[seat]['frames'][tick]
                q = dict(camera=cam,actors=[bot],timeMs=4500+f['ms']+f['dt'],active=False)
                row = result['rows'][tag] = dict(actor=bot)
                for engine in ENGINES:
                    shot = page.evaluate(DRAW,dict(q=q,gpu=engine=='webgl'))
                    rec = row[engine] = dict(pixels=shot['count'],strong=shot['strong'],
                                             boundsLTRB=shot['box'],background=shot['background'])
                    save(folder,engine+'-'+tag,shot['pixels'],rec)
                print(tag,[(row[e]['strong'],row[e]['boundsLTRB']) for e in ENGINES],flush=True)
        (folder/'run.json').write_bytes(json.dumps(result,indent=2).encode())


def compare(verify):
    result = dict(dimensions=[640,360],editions={},rows={})
    pairs = {}
    unique = {}
    for stage in STAGES:
        readings = json.loads((WORK/stage/'run.json').read_bytes()) if not verify else None
        if verify:
            archive = json.loads((OUT/'comparison.json').read_bytes())
            readings = dict(**archive['editions'][stage],rows={})
            for tag,r in archive['rows'].items():
                readings['rows'][tag] = {k:r[stage][k] for k in ('actor', *ENGINES)}
        result['editions'][stage] = {k:readings[k] for k in ('chrome','tapes')}
        for variant in VARIANTS:
            tracks,meta = traces(stage,variant,None if verify else TRACES)
            assert readings['tapes'][str(variant)] == meta
            for tag,(seat,ms,wall,tick) in VIEWS.items():
                if ms!=variant:
                    continue
                frames = tracks[seat]['frames']
                f = frames[tick]
                row = readings['rows'][tag]
                bot = row['actor']
                assert all(bot[k]==f[k] for k in ('x','y','z','yaw','isMoving'))
                assert bot['wallContactSequence'] == f['contacts']
                gap = clearance(f,BLOCKS[wall])
                nearest,index = min((clearance(q,BLOCKS[wall]),q['tick']) for q in frames)
                touched = f['contacts']>frames[tick-1]['contacts']
                if stage == 'before':
                    assert touched == (not tag.endswith('-step')) and (gap==0) == touched
                else:
                    assert not touched and nearest>0 and not frames[-1]['contacts']
                data = result['rows'].setdefault(tag, dict(seat=seat,variant=variant,tick=tick,
                    wall=wall,dt=f['dt'],ms=f['ms']+f['dt'],camera=observer(seat,wall),difference={}))
                assert (data['dt'],data['ms']) == (f['dt'],f['ms']+f['dt'])
                data[stage] = dict(**row,clearanceMm=gap,nearestMm=nearest,nearestTick=index,touch=touched)
                for engine in ENGINES:
                    rec = row[engine]
                    original = f'{stage}/{engine}-{tag}.webp'
                    name = unique.setdefault(rec['sha256'],original)
                    if verify:
                        assert rec['file']==name
                    rec['file'] = name
                    raw = (OUT/name if verify else WORK/original).read_bytes()
                    assert sha(raw)==rec['sha256'] and rec['strong']>700, (stage,tag,engine)
                    x,y,u,v = rec['boundsLTRB']
                    assert 0<x<u<640 and 0<y<v<360,(tag,rec)
                    if not verify and original==name:
                        (OUT/stage).mkdir(parents=True,exist_ok=True)
                        (OUT/name).write_bytes(raw)
                    img = Image.open(OUT/name).convert('RGB')
                    assert img.size==(640,360)
                    key = (tag,engine)
                    if stage == 'before':
                        pairs[key] = img
                    else:
                        assert rec['background']==data['before'][engine]['background']
                        r,g,b = ImageChops.difference(pairs.pop(key),img).split()
                        diff = measure(ImageChops.lighter(r,ImageChops.lighter(g,b)))
                        assert (diff['pixels']==0)==tag.endswith('-step'), tag
                        data['difference'][engine] = diff
    assert not pairs and len(result['rows'])==len(VIEWS)
    prior, current = result['editions'].values()
    assert prior['chrome']==current['chrome']
    for variant in VARIANTS:
        a,b = [edition['tapes'][str(variant)] for edition in (prior,current)]
        assert a['server']!=b['server'] and a['mapRevision']==b['mapRevision']
    assert set(unique.values())=={p.relative_to(OUT).as_posix() for p in OUT.glob('*/*.webp')}
    packed = (json.dumps(result,indent=2)+'\n').encode()
    if verify:
        assert json.loads(packed)==archive
    else:
        (OUT/'comparison.json').write_bytes(packed)
    for tag,row in result['rows'].items():
        print(tag,round(row['after']['clearanceMm'],3),round(row['after']['nearestMm'],3),
              [row['difference'][e]['strong'] for e in ENGINES])
    print(len(unique), 'unique images')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with Python assertions enabled.')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stage',choices=(*STAGES,'compare','verify'))
    ap.add_argument('--url')
    args=ap.parse_args()
    if args.stage in STAGES:
        port=5081 if args.stage=='before' else 7240
        capture(args.stage,args.url or f'http://127.0.0.1:{port}')
    else:
        compare(args.stage=='verify')
