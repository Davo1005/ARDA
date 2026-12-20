"""Compare Cloudbell actor alpha and body colour on the final and two previous surfaces."""
import gzip
import hashlib
from collections import Counter
from dataclasses import replace
import json
import math
import sys
import struct
from pathlib import Path

from playwright.sync_api import sync_playwright
from coalclay_motion_check import OPEN, load, write
from haulback_edge import WORLD, HALL, OLD, PROBE, TRIAL
from wildleaf_visibility import probe_path, local_views, VIEWS, run_build, verify_inputs
from wayfern_regression_visibility import WAYFERN

SURVEY = replace(WAYFERN, release='Frond')


def preview(url, script, work, full=False):
    source = script.read_text('utf-8-sig')
    controls = load(OLD/'wayfern/checks/regression.json')['cloudbell']['masks']['detail']
    archived = reference()
    equipment = json.loads(gzip.decompress((OLD/'petal/motion/poses.json.gz').read_bytes()))
    checks = {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=640,height=360))
        page.goto(url.rstrip('/')+'/health')
        revision = page.evaluate(OPEN.replace('gyumri',WORLD))
        poses, _ = local_views(page, equipment)
        batch = page.evaluate(TRIAL, [WORLD,HALL,{},source])
        for mode in ('640-off','360-off','360-on'):
            width,height,smooth = VIEWS[mode]
            page.evaluate(probe_path().read_text('utf-8-sig').replace('window.stepPhoto=',PROBE),
                          dict(width=width,height=height,smooth=smooth))
            refs = {r['key']:r for r in controls if r['mode']==mode}
            for k in poses:
                if k in ('cabinet/west/CS/out/26','cabinet/west/CC/out/49','cabinet/west/CC/out/51') or (full and k.startswith(('cabinet/','east-north/east/','east-south/east/'))):
                    refs[k] = dict(before=archived[mode][k])
            hashes = page.evaluate("""async rows=>Object.fromEntries(await Promise.all(
                Object.entries(rows).map(async ([k,p])=>[k,await alphaFingerprint(p)])))""",
                {k:poses[k] for k in refs})
            bad = [k for k,v in hashes.items() if v!=refs[k]['before']['bodyHash']]
            checks[mode] = dict(hashes=hashes, mismatches=bad)
            print(mode, len(hashes), 'mismatches', bad, flush=True)
    write(work/'preview.json',dict(base=revision,faces=batch['faces'],checks=checks))
    assert not any(s['mismatches'] for s in checks.values())


def digest(data):
    raw = json.dumps(data, sort_keys=True, separators=(',',':'), allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def reference():
    rows = json.loads(gzip.decompress((OLD/'petal/motion/samples.json.gz').read_bytes()))
    return {mode:{k:r['after'] for k,r in values.items()} for mode,values in rows.items()}


def ledger(work, edition, mode):
    rows = {}
    for group, expected in zip(SURVEY.groups, SURVEY.expected, strict=True):
        entries = load(work/edition/mode/(group+'.json'))['observations']
        assert len(entries)==expected and not (rows.keys() & entries.keys())
        rows.update(entries)
    return rows


def baseline(work, prior):
    """Sign Fernspring against the saved Petal reference, then Haulback against Wayfern."""
    ref = reference()
    rep = {}
    for mode in VIEWS:
        a, b = ledger(prior,'before',mode), ledger(prior,'after',mode)
        c = ledger(work,'before',mode)
        assert a == ref[mode] and b == c
        rep[mode] = dict(count=len(a),Fernspring=digest(a),Haulback=digest(c))
    for name in ('equipment','contact','parked'):
        a,b = load(prior/f'before-{name}.json'),load(prior/f'after-{name}.json')
        c = load(work/f'before-{name}.json')
        key = 'routes' if name=='equipment' else 'assignments'
        assert a[key] == b[key] == c[key]
    write(work/'baseline.json',rep)
    print('Verified 17,712 full Fernspring records against Petal and 17,712 Haulback records against Wayfern.')


def stats(old, new):
    assert old.keys()==new.keys()
    keys = [k for k,a in old.items() if a!=new[k]]
    fields = Counter()
    mask, natural, rgbLost, rgbGain, bodyLost, control, losses = [],0,[],[],[],[],[]
    worst = 0
    for k in keys:
        a,b = old[k],new[k]
        diff = {f for f in a if a[f]!=b[f]}
        fields.update(diff)
        if diff & {'unobstructed','box'}:
            control.append(k)
        if 'bodyHash' in diff:
            mask.append(k)
        if diff & {'onBody','onBodyDelta','colourSupportHash','colourDeltaHash','offBody'}:
            natural+=1
        if a['onBody'] and not b['onBody']:
            rgbLost.append(k)
        if b['onBody'] and not a['onBody']:
            rgbGain.append(k)
        if a['body'] and not b['body']:
            bodyLost.append(k)
        if a['onBody']>b['onBody']:
            worst=max(worst,a['onBody']-b['onBody'])
        if a['body']>b['body'] or a['onBody']>b['onBody']:
            losses.append(k)
    return dict(count=len(old),changed=len(keys),naturalDifferences=natural,maskDifferences=len(mask),
                maskKeys=mask,fields=dict(fields),bodyLost=bodyLost,colourLost=rgbLost,colourGained=rgbGain,
                controlChanges=control,rowsLosingBodyOrColourPixels=len(losses),worstColourPixelLoss=worst)


def compare(old, new):
    detail = {mode:stats(old[mode],new[mode]) for mode in VIEWS}
    return dict(maskDifferences=sum(v['maskDifferences'] for v in detail.values()),
                naturalDifferences=sum(v['naturalDifferences'] for v in detail.values()),
                losses=sum(len(set(v['colourLost']+v['bodyLost'])) for v in detail.values()),
                byMode=detail)


def footprints(routes, picked, expected=3):
    """Project the four corners of each affected unsmoothed pixel onto the new inlay plane."""
    results = []
    for delta in picked:
        mode, key = delta['mode'], delta['key']
        if not key.startswith('cabinet/') or VIEWS[mode][2]:
            continue
        site,side,posture,direction,tick = key.split('/')
        path, = (r for r in routes if r['site']==site and r['face']==side and
                 r['posture']==posture and bool(r.get('returning'))==(direction=='back'))
        sample, = (s for s in path['samples'] if s['tick']==int(tick))
        camera = sample['camera']
        width,height,_ = VIEWS[mode]
        eye = camera['y']+1.33-(.38 if camera['crouching'] else 0)
        sine,cosine = math.sin(camera['yaw']),math.cos(camera['yaw'])
        focal = min(width*.77,height*1.25)
        for x,y,*_ in delta['xyBeforeAfterAlpha']:
            points=[]
            for dx,dy in ((0,0),(1,0),(1,1),(0,1)):
                depth=focal*(eye+.020)/(y+dy-height*.5)
                right=(x+dx-width*.5)*depth/focal
                points.append((camera['x']+sine*depth+cosine*right,camera['z']+cosine*depth-sine*right))
            results.append(dict(mode=mode,key=key,pixel=[x,y],height=-.020,cornersXZ=points))
    if expected is not None:
        assert len(results)==expected
    return results


def trim(url, publication, work):
    """Rebuild the rejected eastern sprig in one tab and measure the sole geometric edit."""
    src = (publication/f'wwwroot/assets/worlds/{WORLD}/wayfern.js').read_text('utf-8-sig')
    assert src.count('10.58-.435*u')==1
    wider = src.replace('10.58-.435*u','10.96-.535*u')
    ref = reference()
    keys = ('cabinet/west/CS/out/26','cabinet/west/CC/out/49','cabinet/west/CC/out/51')
    walks = json.loads(gzip.decompress((OLD/'petal/motion/poses.json.gz').read_bytes()))
    deltas = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=640,height=360))
        page.goto(url.rstrip('/')+'/health')
        revision = page.evaluate(OPEN.replace('gyumri',WORLD))
        poses, _ = local_views(page, walks)
        for mode,(width,height,smooth) in VIEWS.items():
            page.evaluate(probe_path().read_text('utf-8-sig'),dict(width=width,height=height,smooth=smooth))
            q = {k:poses[k] for k in keys}
            current, pilot = [page.evaluate(TRIAL,[WORLD,HALL,q,source]) for source in ('',wider)]
            for k in keys:
                pair = [data['rows'][k] for data in (current,pilot)]
                a,b = [{v//256:v%256 for v in values} for values in pair]
                xy = [[p%width,p//width,a.get(p,0),b.get(p,0)] for p in sorted(a.keys()|b.keys())
                      if a.get(p,0)!=b.get(p,0)]
                hashes = [hashlib.sha256(struct.pack(f'<{len(v)}I',*v)).hexdigest() for v in pair]
                assert xy and hashes[0]==ref[mode][k]['bodyHash']!=hashes[1],(mode,k,hashes)
                deltas.append(dict(mode=mode,key=k,body=[len(a),len(b)],alpha=[sum(a.values()),sum(b.values())],
                                   bodyHash=hashes,xyBeforeAfterAlpha=xy))
    projected=footprints(walks['routes'],deltas,None)
    points=[point for row in projected for point in row['cornersXZ']]
    bounds=[[min(axis),max(axis)] for axis in zip(*points)]
    report=dict(revision=revision,views=deltas,order=['Frond','wide trial'],
                expressions=['10.58-.435*u','10.96-.535*u'],height=-.020,
                unsmoothedPixelCornersBoundsXZ=bounds,sourceSha256=[
                    hashlib.sha256(data.encode()).hexdigest() for data in (src,wider)])
    write(work/'sealed/trim.json',report)
    print(len(deltas),'separate mask changes recovered. Footprints at y=-0.020:',bounds)


def seal(work):
    builds, traces, floor = verify_inputs(work, SURVEY)
    assert traces==json.loads(gzip.decompress((OLD/'petal/motion/poses.json.gz').read_bytes()))
    cover = [load(work/f'{phase}-grid.json') for phase in ('before','after')]
    for mark,phase in zip(cover,('before','after')):
        assert mark.pop('revision')==builds[phase]['revision']
    assert cover[0]==cover[1]
    prior=load(OLD/'wayfern/checks/regression.json')
    out=work/'sealed'
    out.mkdir(exist_ok=True)
    if (work/'baseline.json').exists():
        signed=load(work/'baseline.json')
    else:
        signed=load(OLD/'frond/masks/comparison.json')['historicalSignature']
    ref=reference()
    before,after,changes,controls={},{},{},{}
    for mode in VIEWS:
        a = before[mode] = ledger(work,'before',mode)
        b = after[mode] = ledger(work,'after',mode)
        assert digest(ref[mode])==signed[mode]['Fernspring']
        assert digest(a)==signed[mode]['Haulback']
        controls[mode] = load(work/'after'/mode/'controls.json')
        assert controls[mode]['changes']==sum(a[k]!=b[k] for k in b)
        changes[mode]={k:[a[k],b[k]] for k,c in ref[mode].items() if c!=a[k] or c!=b[k]}
        for group in SURVEY.groups:
            r,s=[load(work/phase/mode/(group+'.json')) for phase in ('before','after')]
            assert r['labels']==s['labels']
            assert r['revision']==builds['before']['revision']
            assert s['revision']==builds['after']['revision']
    payload=json.dumps(changes,separators=(',',':'),allow_nan=False).encode()
    packed=gzip.compress(payload,compresslevel=9,mtime=0)
    (out/'differences.json.gz').write_bytes(packed)
    rows = prior['cloudbell']['masks']['detail']
    edges=[dict(mode=r['mode'],key=r['key'],pulse=r['pulse'],earlier=r['xyBeforeAfterAlpha'],
                restored=ref[r['mode']][r['key']]['bodyHash']==after[r['mode']][r['key']]['bodyHash']) for r in rows]
    report=dict(builds=builds,beforeRevision=builds['before']['revision'],afterRevision=builds['after']['revision'],
                prior=prior['releases'],historicalSignature=signed,comparisons=sum(map(len,after.values())),
                afterHashes={mode:digest(r) for mode,r in after.items()},controls=controls,walks=len(traces['routes']),
                familiesPerSetting=dict(zip(SURVEY.groups,SURVEY.expected)),floorLookup=floor,grid=cover[0],
                vsFernspring=compare(ref,after),vsHaulback=compare(before,after),previousEdges=edges,
                projectedCabinetPixels=footprints(traces['routes'],rows),
                differencesSha256=hashlib.sha256(packed).hexdigest())
    write(out/'comparison.json',report)
    verify(out)


def verify(out):
    report=load(out/'comparison.json')
    packed=(out/'differences.json.gz').read_bytes()
    assert hashlib.sha256(packed).hexdigest()==report['differencesSha256']
    diff=json.loads(gzip.decompress(packed))
    ref=reference()
    a,b={},{}
    for mode in VIEWS:
        a[mode],b[mode]=ref[mode].copy(),ref[mode].copy()
        for k,(old,new) in diff[mode].items():
            assert k in ref[mode]
            a[mode][k],b[mode][k]=old,new
        assert digest(ref[mode])==report['historicalSignature'][mode]['Fernspring']
        assert digest(a[mode])==report['historicalSignature'][mode]['Haulback']
        assert digest(b[mode])==report['afterHashes'][mode]
        assert not report['controls'][mode]['failures']
    assert report['comparisons']==17712
    assert report['builds']['before']['revision']==report['beforeRevision']==report['prior'][1]['mapRevision']
    assert report['builds']['after']['revision']==report['afterRevision']!=report['beforeRevision']
    assert report['walks']==144
    trimReport=load(out/'trim.json')
    assert trimReport['revision']==report['afterRevision']
    assert len(trimReport['views'])==9 and trimReport['height']==-.020
    assert {r['mode'] for r in trimReport['views']}==set(VIEWS)
    assert len({(r['mode'],r['key']) for r in trimReport['views']})==9
    for row in trimReport['views']:
        mode,key=row['mode'],row['key']
        body=b[mode][key]
        assert body['bodyHash']==row['bodyHash'][0]!=row['bodyHash'][1]
        assert body['body']==row['body'][0] and body['alpha']==row['alpha'][0]
        mask=row['xyBeforeAfterAlpha']
        assert row['alpha'][1]-row['alpha'][0]==sum(y-x for _,_,x,y in mask)
        assert row['body'][1]-row['body'][0]==sum(bool(y)-bool(x) for _,_,x,y in mask)
    assert compare(ref,b)==report['vsFernspring'] and compare(a,b)==report['vsHaulback']
    assert len(report['previousEdges'])==21 and all(r['restored'] for r in report['previousEdges'])
    assert report['vsFernspring']['maskDifferences']==0 and report['vsHaulback']['maskDifferences']==21
    assert set((m,k) for m,t in report['vsHaulback']['byMode'].items() for k in t['maskKeys']) == {
        (r['mode'],r['key']) for r in report['previousEdges']}
    for comparison in ('vsFernspring','vsHaulback'):
        summary=report[comparison]
        assert not summary['losses'] and not any(r['controlChanges'] for r in summary['byMode'].values())
        print(comparison,summary['maskDifferences'],'changed masks,',summary['naturalDifferences'],'changed colour records.')


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd=='trim':
        trim(sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
    elif cmd in ('preview','preview-full'):
        preview(sys.argv[2],Path(sys.argv[3]),Path(sys.argv[4]),cmd=='preview-full')
    elif cmd in ('before','after'):
        _,_,url,pub,contacts,work=sys.argv
        destination=Path(work).resolve()
        destination.mkdir(exist_ok=True,parents=True)
        run_build(url,Path(contacts),Path(pub),destination,cmd,SURVEY)
    elif cmd=='baseline':
        baseline(Path(sys.argv[2]),Path(sys.argv[3]))
    elif cmd=='seal':
        seal(Path(sys.argv[2]))
    elif cmd=='verify':
        verify(Path(sys.argv[2]))
    else:
        raise SystemExit('Use preview, preview-full, before, after, trim, baseline, seal or verify')
