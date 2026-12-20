"""Replay the two pottery corners at 60 Hz using the native shot ledger."""
import argparse
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from brassline_edges import OPEN, configure, read, write
from prismline_art import FRAME, LOAD


def capture(browser,origin,folder):
    ledger=read(folder/'comparison.json')
    raw=folder/'observations.json.gz'
    assert hashlib.sha256(raw.read_bytes()).hexdigest()==ledger['sha256']
    angles=json.loads(gzip.decompress(raw.read_bytes()))['angles']
    page=browser.new_page(viewport=dict(width=480,height=270))
    page.goto(origin.rstrip('/')+'/health')
    page.evaluate(OPEN)
    load=LOAD.replace('view.art.skyline','view.art?.skyline').replace('640px;height:360px','480px;height:270px')
    assert page.evaluate(load,'yerevan')==ledger['revision']
    draw=FRAME.replace('w=640,h=360','w=480,h=270')
    output=folder/'frames'
    output.mkdir(exist_ok=True)
    records={}
    for name,site in [('north','north/12/cyan/SS'),('fired','fired/7/amber/SS')]:
        indexed=ledger['progress'][site]
        states=records[name]=[]
        for step in indexed['steps']:
            tick=step['t']
            if not 0<=tick<=12:
                continue
            key=site+'/'+str(tick)+'/'+str(indexed['headingIndex'])
            r=angles[key]['room']
            cfg=configure(key,r)
            actor=dict(y=0,modelId='wayfinder',grounded=True,activeSlot=19,
                       activeSkinId='m4a4-base',walkAmount=0,walkPhase=0)
            source={**actor,**cfg['camera'],'id':r['shooter'],'team':'amber' if r['shooter']=='a1' else 'cyan'}
            target={**actor,**cfg['targets'][0],'yaw':r['heading'],'team':cfg['targetTeam'],'id':r['target']}
            q=dict(camera=source,actors=[target],active=True,timeMs=4500)
            item=dict(step,key=key)
            for mode in ('webgl','canvas'):
                view=page.evaluate(draw,dict(q=q,gpu=mode=='webgl'))
                photo=Image.open(io.BytesIO(base64.b64decode(view['pixels']))).convert('RGB')
                path=output/f'{name}-{tick}-{mode}.webp'
                photo.save(path,lossless=True,method=1)
                assert photo.size==(480,270) and photo.tobytes()==Image.open(path).convert('RGB').tobytes()
                px=view['support']
                pos=[(v%480,v//480) for v in px]
                bounds=None
                if pos:
                    xs,ys=zip(*pos)
                    bounds=[min(xs),min(ys),max(xs)+1,max(ys)+1]
                item[mode]=dict(file=path.name,changed=len(px),high=len(view['salient']),
                                bounds=bounds,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            states.append(item)
        print(name,[(x['t'],x['webgl']['changed'],x['canvas']['changed']) for x in states],flush=True)
    page.close()
    write(folder/'frames.json',records)
    (folder/'frames.js').write_text('const readings = '+json.dumps(records,separators=(',',':'))+';\n',encoding='utf8',newline='\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('origin')
    parser.add_argument('folder',type=Path)
    args=parser.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        capture(browser,args.origin,args.folder)
