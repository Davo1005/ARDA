"""Isolated, alternating cold and warm visits to the Glaze Circuit seed tray."""
from argparse import ArgumentParser
from pathlib import Path
from statistics import median
from math import ceil
import json
from raincurl_glaze import WATCH,OBSERVE,CLICK,STEPS,STAGES,sync_playwright


ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/claylight'
COUNTS={'canvas':16,'webgl':8}


def visit(browser,url,visits=2):
    page=browser.new_page(viewport=dict(width=1120,height=790),reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_default_timeout(12000)
    page.goto(url.rstrip('/')+'/?world=seoul',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').press('Enter')
    page.evaluate(WATCH)
    page.evaluate(OBSERVE)
    page.wait_for_function("!document.querySelector('#inspect-lobby').disabled")
    page.evaluate('()=>{window.captureMotion=true;window.durations=[]}')
    # Discard earlier idle draws at the callback immediately before the click.
    measured=CLICK.replace('const n=serial,start=await tick();',
                            'const start=await tick(),n=serial; durations.length=0;')
    measured=measured.replace('return {ms:', 'return {draw:durations[0],load:window.loadMs,ms:')
    def press(label=None,control='inspect-story',draw=True):
        return page.evaluate(measured,[control,label,draw])
    data=[]
    for i in range(visits):
        opened=press(control='inspect-lobby')
        assert opened['active'] and opened['faces']==621
        page.evaluate("window.initialMesh=host.software?.mesh")
        steps=[press(label) for label in STEPS]
        assert [v['faces'] for v in steps]==[621,621,621,621,581,621]
        meta=page.evaluate("""()=>({bytes:host.trayLighting.bits.byteLength,
           reused:!!window.initialMesh && initialMesh===host.software?.mesh,
           revision:host.layout.mapRevision})""")
        out=press('Return to start','inspect-frontline')
        assert out['pose']==opened['pose']
        press(control='inspect-close',draw=False)
        assert page.evaluate('!host.depot?.tray && !host.software && !host.tray && !host.trayMeshes && !host.ready')
        page.evaluate('window.initialMesh=null')
        data.append(dict(open=opened,repair=steps[-2],sow=steps[-1],meta=meta))
    assert not errors,errors
    page.close()
    return data

def collect(mode,urls):
    extra=['--disable-webgl'] if mode=='canvas' else []
    pairs=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio',*extra]) as browser:
        for n in range(COUNTS[mode]):
            order=STAGES if n%2 else STAGES[::-1]
            pair={stage:visit(browser,urls[stage]) for stage in order}
            pairs.append(pair)
            print(mode,n+1,[tuple(pair[t][0][s]['ms'] for s in ('open','repair','sow')) for t in STAGES],flush=True)
        return dict(browser=browser.version,pairs=pairs)


def describe(values):
    return dict(n=len(values),median=round(median(values),3),
                p95=sorted(values)[ceil(len(values)*.95)-1],max=max(values))


def report(mode,data):
    pairs=data['pairs']
    assert len(pairs)==COUNTS[mode]
    revisions=json.loads((ROOT/'atlas.json').read_bytes())['sectors']['seoul']
    for i,pair in enumerate(pairs):
        assert tuple(pair)==(STAGES if i%2 else STAGES[::-1])
        for stage in STAGES:
            assert len(pair[stage])==2
            for run in pair[stage]:
                meta=run['meta']
                assert meta['revision']==revisions[stage]
                assert meta['bytes']==(8136 if stage=='after' else 12248)
                assert meta['reused']==(mode=='canvas' and stage=='after')
                for step in ('open','repair','sow'):
                    r=run[step]
                    assert r['active'] and r['software']==(mode=='canvas')
                    assert r['faces']==(581 if step=='repair' else 621)
                    assert r['ms']>0 and 0<=r['draw']<=r['ms']+.01
                    assert r['pose']==pair['before'][0][step]['pose']
    stats={}
    for i,key in enumerate(('first','repeat')):
        for step in ('open','repair','sow'):
            for measure in ('ms','draw'):
                name='-'.join((key,step,measure))
                a,b=([p[t][i][step][measure] for p in pairs] for t in STAGES)
                delta=[round(y-x,3) for x,y in zip(a,b)]
                stats[name]=dict(before=describe(a),after=describe(b),
                                 pairedMedian=round(median(delta),3),faster=sum(d<0 for d in delta))
    return stats


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=('capture','verify'))
    parser.add_argument('--before',default='http://127.0.0.1:5081')
    parser.add_argument('--after',default='http://127.0.0.1:7298')
    args=parser.parse_args()
    output=ROOT/'timing.json'
    if args.task=='capture':
        data={mode:collect(mode,{stage:getattr(args,stage) for stage in STAGES}) for mode in COUNTS}
        for mode,group in data.items():
            group['summary']=report(mode,group)
        output.write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    for mode,group in json.loads(output.read_bytes()).items():
        assert group['summary']==report(mode,group)
        print(mode,len(group['pairs']),'pairs verified')
