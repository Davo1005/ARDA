"""Icebound · compare clock-matched movement beside the ramp and the east landing."""
import argparse
import json
from math import atan2, hypot
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from keelturn_views import (ROOT, VERIFY, GAIT, player, OPEN, LOAD, DRAW, save, sha,
                            measure, read_book, ENGINES)

OUT=ROOT/'icebound/views'
WORLD='montreal'
# Trace, old contact step, surface index, foot-level camera X Z, fixed sight point X Z.
VIEWS={
    'studio':('c1/transom-studio',347,5,-9.10,5.20,-7.0,8.0),
    'cyan':('c2/opposing-spawn',369,5,-4.98,5.16,-7.0,8.0),
    'amber':('a2/opposing-spawn',272,6,7.31,7.8,3.9,8.0),
    'parlour':('a1/green-parlour',411,6,6.76,9.92,3.9,8.0),
    'kitchen':('a1/green-kitchen',411,6,.65,7.77,3.9,8.0),
}


def source(stage):
    return OUT.parent/'traces'/(stage+'.json.gz')


def observer(tag):
    name,_,_,x,z,u,v=VIEWS[tag]
    return player('a1' if name.startswith('c') else 'c1',(x,0,z,atan2(u-x,v-z)),True)


def path_data(path):
    book,meta=read_book(path)
    assert book['radius']==.45
    assert len(book['traces'])==26
    for name,t,surface,*_ in VIEWS.values():
        trace=book['traces'][name]
        assert trace['model']=='fitter' and trace['activeSlot']==19
        assert all(p['tick']==i for i,p in enumerate(trace['frames']))
        s=book['surfaces'][surface]
        assert abs(s['z']-s['depth']/2-8.2)<1e-8
    return book,meta


def take(url,stage,folder,path):
    book,meta=path_data(path)
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p=browser.new_page(viewport=dict(width=640,height=360))
        p.goto(url.rstrip('/')+'/health')
        p.evaluate(OPEN)
        rev=p.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
        assert rev==meta['mapRevision']
        for i in (5,6):
            live=p.evaluate('i=>view.layout.walkSurfaces[i]',i)
            assert all(live[k]==v for k,v in book['surfaces'][i].items())
        result=dict(**meta,chrome=browser.version,rows={})
        for tag,(key,t,*_) in VIEWS.items():
            trace=book['traces'][key]
            seat=key.split('/')[0]
            samples=[]
            for f in trace['frames']:
                bot=player(seat,[f[k] for k in ('x','y','z','yaw')])
                bot.update(team=trace['team'],isMoving=f['isMoving'],wallContactSequence=f['contacts'])
                samples.append(dict(actor=bot,tick=f['tick']))
            gait=p.evaluate(GAIT,samples)
            cam=observer(tag)
            assert p.evaluate(VERIFY,[[cam['x'],cam['y'],cam['z']]])==[True],cam
            bot={**samples[t]['actor'],**{k:gait[t][k] for k in ('walkAmount','walkPhase')}}
            assert hypot(cam['x']-bot['x'],cam['z']-bot['z'])>.90
            q=dict(camera=cam,actors=[bot],timeMs=4500+(t+1)*1000/60,active=False)
            row=result['rows'][tag]={'actor':bot}
            for engine in ENGINES:
                capture=p.evaluate(DRAW,dict(q=q,gpu=engine=='webgl'))
                rec=row[engine]=dict(pixels=capture['count'],strong=capture['strong'],
                                     boundsLTRB=capture['box'],background=capture['background'])
                save(folder,engine+'-'+tag,capture['pixels'],rec)
                print(stage,tag,engine,rec['strong'],rec['boundsLTRB'],flush=True)
    (folder/'readings.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())


def count_steps(traces):
    # Distinguish each episode from the number of integrations it spans.
    out={}
    for key,v in traces.items():
        frames=v['frames']
        details=[f for f in frames if f.get('detail')]
        for f in details:
            d=f['detail']
            assert d['wallZ']==d['desiredZ'] and d['wallX']==d['desiredX']==f['x']
            assert d['desiredZ']>f['z']
        out[key]=len(details)
    return out


def compare(root):
    stages=('before','after')
    book={}
    result=dict(hz=60,dimensions=[640,360],editions={},rows={})
    for stage in stages:
        tracks,meta=path_data(source(stage))
        doc=json.loads((root/stage/'readings.json').read_bytes())
        rows=doc.pop('rows')
        assert all(doc[k]==v for k,v in meta.items())
        result['editions'][stage]=doc
        book[stage]=(tracks['traces'],rows)
        touches=sum(v['frames'][-1]['contacts'] for v in tracks['traces'].values())
        assert touches==(26 if stage=='before' else 0)
        counts=count_steps(tracks['traces'])
        result['editions'][stage].update(touches=touches,clippedSteps=sum(counts.values()),byRoute=counts)
    a,b=result['editions'].values()
    assert a['server']!=b['server'] and a['mapRevision']==b['mapRevision'] and a['chrome']==b['chrome']
    before=book['before'][0]
    after=book['after'][0]
    assert before.keys()==after.keys()
    for name in before:
        assert all(before[name][k]==after[name][k] for k in ('team','slot','start','goal','activeSlot','model'))
    for tag,(name,t,surface,*_) in VIEWS.items():
        data=result['rows'][tag]=dict(name=name,tick=t,surface=surface,camera=observer(tag),difference={})
        for stage,(tracks,rows) in book.items():
            frames=tracks[name]['frames']
            f=frames[t]
            row=rows[tag]
            bot=row['actor']
            assert all(bot[k]==f[k] for k in ('x','y','z','yaw','isMoving'))
            touch=f['contacts']>frames[t-1]['contacts']
            assert touch==(stage=='before')
            blocked=1000*(f['detail']['desiredZ']-f['z']) if f.get('detail') else 0
            data[stage]=dict(**row,zGapMm=round((8.2-f['z'])*1000,6),
                             clippedMm=round(blocked,6),touch=touch)
        for engine in ENGINES:
            pair=[]
            assert data['before'][engine]['background']==data['after'][engine]['background']
            for stage in stages:
                rec=data[stage][engine]
                path=root/stage/f'{engine}-{tag}.webp'
                assert sha(path.read_bytes())==rec['sha256'] and rec['strong']>1000
                x,y,u,v=rec['boundsLTRB']
                assert 0<x<u<640 and 0<y<v<360
                image=Image.open(path).convert('RGB')
                assert image.size==(640,360)
                pair.append(image)
            r,g,b=ImageChops.difference(*pair).split()
            diff=data['difference'][engine]=measure(ImageChops.lighter(r,ImageChops.lighter(g,b)))
            assert diff['pixels']>0
        print(tag,data['before']['clippedMm'],data['difference'])
    return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stage',choices=['before','after','compare','verify'])
    ap.add_argument('--url')
    ap.add_argument('--trace',type=Path)
    ap.add_argument('--out',type=Path,default=OUT)
    args=ap.parse_args()
    if args.stage in ('compare','verify'):
        payload=(json.dumps(compare(args.out),indent=2)+'\n').encode()
        dest=args.out/'comparison.json'
        if args.stage=='verify':
            assert json.loads(dest.read_bytes())==json.loads(payload)
        else:
            dest.write_bytes(payload)
    else:
        port=5081 if args.stage=='before' else 7240
        take(args.url or f'http://127.0.0.1:{port}',args.stage,args.out/args.stage,
             args.trace or source(args.stage))
