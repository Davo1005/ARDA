"""Frame-level exposure on the two original pottery lane tracks."""
import argparse
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
from brassline_edges import OPEN, configure
from lampline_check import GAIT
from prismline_art import LOAD, FRAME

BASE=Path(__file__).resolve().parents[1]/'verification/arda-worlds/bluewire/oblique'
OUTFITS=[('wayfinder',19),('fitter',19),('signal',19),('wayfinder',18)]
MODES=['webgl','canvas']
# Share the clear view between poses at one instant and render every outfit
# through the live renderer. Keep two lossless crops of the reverse crossing.
MEASURE=FRAME.replace('w=640,h=360','w=480,h=270').replace(
    'const base=frame([]),image=frame(q.actors);',
    'const base=frame([]);return q.actors.map((r,k)=>{const image=frame([r]);').replace(
    "return {pixels:canvas.toDataURL('image/png').split(',')[1],support,salient};",
    """return {png:q.pick===k?canvas.toDataURL().split(',')[1]:null,
              changed:support.length,strong:salient.length};});""")


def dress(actor):
    return [dict(actor,modelId=model,activeSlot=slot,
                 activeSkinId='m4a4-base' if slot==19 else 'five-seven-base')
            for model,slot in OUTFITS]


def actors(raw,site,entry):
    a,b=[],[]
    for t in range(16):
        key=f"{site}/{t}/{entry['headingIndex']}"
        r=raw[key]['room']
        cfg=configure(key,r)
        shared=dict(y=0,grounded=True,spawnSequence=1,walkAmount=0,walkPhase=0,
                    modelId='wayfinder',activeSlot=19,activeSkinId='m4a4-base')
        a.append({**shared,**cfg['camera'],'id':r['shooter'],'team':'amber' if r['shooter']=='a1' else 'cyan',
                  'isMoving':r['walking']})
        b.append({**shared,**cfg['targets'][0],'id':r['target'],'team':cfg['targetTeam'],'yaw':r['heading']})
    assert all(r==b[0] for r in b)
    return a,b[0]


def thresholds(frames):
    def first(field,n):
        return next((t for t,v in enumerate(frames) if v[field]>=n),None)
    return dict(first=first('changed',1),ten=first('strong',10),frames=frames)


def probe(origin,folder):
    ledger=json.loads((BASE/'comparison.json').read_bytes())
    tape=(BASE/'observations.json.gz').read_bytes()
    assert ledger['sha256']==hashlib.sha256(tape).hexdigest()
    raw=json.loads(gzip.decompress(tape))['angles']
    folder.mkdir(parents=True,exist_ok=True)
    data={}
    strips={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=480,height=270))
        page.goto(origin.rstrip('/')+'/health')
        page.evaluate(OPEN)
        rev=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline').replace(
            '640px;height:360px','480px;height:270px'),'yerevan')
        assert rev==ledger['revision']
        for site,entry in ledger['progress'].items():
            moving,still=actors(raw,site,entry)
            remote=page.evaluate(GAIT,[dict(tick=t,actor=r) for t,r in enumerate(moving)])
            assert remote[3]['x']==moving[0]['x'] and remote[6]['x']==moving[3]['x']
            case=data[site]=dict(centre=entry['centre'],poses=[],results={})
            series={}
            for t,(r,s) in enumerate(zip(moving,remote)):
                case['poses'].append([r['x'],r['z'],s['x'],s['z'],s['walkPhase'],s['walkAmount']])
                exact={**s,**{k:r[k] for k in ('x','z','yaw')}}
                for mode in MODES:
                    for camera,subject in [('forward',dress(still)),('reverse',[exact,s])]:
                        take=mode=='webgl' and camera=='reverse' and site.endswith('/SS') and t in (0,3,6,9,12,15)
                        q=dict(camera=r if camera=='forward' else still,actors=subject,
                               active=True,timeMs=4500+t*1000/60,pick=1 if take else -1)
                        vals=page.evaluate(MEASURE,dict(q=q,gpu=mode=='webgl'))
                        for j,item in enumerate(vals):
                            if camera=='forward':
                                label='-'.join(map(str,OUTFITS[j]))
                            else:
                                label='position60' if j==0 else 'remote20'
                            tag=mode+'/'+label
                            png=item.pop('png')
                            if png:
                                image=Image.open(io.BytesIO(base64.b64decode(png))).convert('RGB')
                                strips.setdefault(site,[]).append(image)
                            series.setdefault(tag,[]).append(item)
            case['results']={k:thresholds(v) for k,v in series.items()}
            print(site,[v['ten'] for v in case['results'].values()],flush=True)
    photos={}
    for site,frames in strips.items():
        assert len(frames)==6
        sheet=Image.new('RGB',(3*480,2*270))
        for i,image in enumerate(frames):
            sheet.paste(image,((i%3)*480,(i//3)*270))
        path=folder/(site.split('/')[0]+'.webp')
        sheet.save(path,lossless=True,method=1)
        assert Image.open(path).convert('RGB').tobytes()==sheet.tobytes()
        photos[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    report=dict(revision=rev,trace=ledger['sha256'],photos=photos,cases=data)
    (folder/'exposure.json').write_bytes((json.dumps(report,separators=(',',':'))+'\n').encode())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('origin')
    parser.add_argument('folder',type=Path)
    args=parser.parse_args()
    probe(args.origin,args.folder)
