"""Turn within one output pixel at the two historical marker approaches."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from math import atan
import gzip
import json
from playwright.sync_api import sync_playwright
from sealwake_post import take, ARCHIVE, MODES

EXTRA=(128,132,140,148,164)
PHONE=[k for k in MODES if '360' in k]
FOV_SCALE=min(.77*360,204*1.25)


def cameras():
    original=json.loads((ARCHIVE/'kitewire/marks/marks.json').read_bytes())['poses']
    samples={}
    for label,pose in original.items():
        if '-aim-' not in label:
            continue
        camera=pose['camera']
        for n in range(-8,9):
            yaw=camera['yaw']+atan(n/(16*FOV_SCALE))
            samples[f'{label}/{n}']=dict(pose,camera=dict(camera,yaw=yaw))
    assert len(samples)==204
    return samples


def compare(data):
    output={}
    base,trial=data['original'],data['proposed']
    assert base['revision']==trial['revision']
    for mode in PHONE:
        pair=output[mode]={}
        for seat in ('a8','c8'):
            before=base['records'][mode]
            after=trial['records'][mode]
            rows=[(v,after[key]) for key,v in before.items() if '-'+seat+'-' in key]
            assert len(rows)==102
            for a,b in rows:
                assert a['30']['width']==b['30']['width']
                if seat=='a8':
                    assert a['28']==b['28']
            def paired(row):
                return bool(row['30']['split'])
            def colours(row):
                return row['30']['chroma']>.1 and ('28' not in row or row['28']['chroma']<-.1)
            pair[seat]=dict(samples=len(rows),before=sum(paired(a) for a,b in rows),
                after=sum(paired(b) for a,b in rows),
                gained=sum(not paired(a) and paired(b) for a,b in rows),
                lost=sum(paired(a) and not paired(b) for a,b in rows),
                warmBefore=sum(colours(a) for a,b in rows),warmAfter=sum(colours(b) for a,b in rows),
                holeChanges=sum(a['30']['punchPixels']!=b['30']['punchPixels'] for a,b in rows))
    return output


def summarize(raw):
    data=json.loads(gzip.decompress(raw))
    variants={str(mm):compare(dict(original=data['original'],proposed=data[str(mm)])) for mm in EXTRA}
    return dict(stats=compare(data),variants=variants,sha256=sha256(raw).hexdigest())


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    ap.add_argument('--out',type=Path,default=ARCHIVE/'sealwake/post')
    args=ap.parse_args()
    archive=args.out/'yaw.json.gz'
    report=args.out/'yaw.json'
    if args.url:
        args.out.mkdir(exist_ok=True,parents=True)
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            data=dict(chrome=browser.version)
            for key,mm in [('original',78),('proposed',124)]+[(str(mm),mm) for mm in EXTRA]:
                data[key]=take(browser,args.url,cameras(),mm,PHONE,None,args.out)
                print(key,mm,flush=True)
        archive.write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
    raw=archive.read_bytes()
    results=summarize(raw)
    if args.url:
        report.write_bytes((json.dumps(results,indent=2)+'\n').encode())
    assert results==json.loads(report.read_bytes())
    print(results['stats'])
