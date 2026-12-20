"""Measure C3 at the edge of cover by panning the replay camera only."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from math import atan
from pathlib import Path
import json

import twinfoil_routes as r

OUT=r.OUT.parent/'edge'
RAW=OUT/'turns.json.gz'
FOCAL=min(.77*360,1.25*204)
MODES={'narrow':'360-off','smooth':'360-on'}


def capture(url):
    book=r.read(r.OUT/'after-native.json.gz')
    OUT.mkdir(exist_ok=True)
    with r.sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(r.OPEN)
        version=page.evaluate(r.LOAD.replace('view.art.skyline','view.art?.skyline'),'opal-viaduct')
        assert version==book['mapRevision']
        page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
        base=r.samples(page,book,'intercept')
        inputs={k:pose for k,pose in base.items() if '/112/a3/' in k and k.endswith('/c3')}
        assert len(inputs)==8
        points={key+'/'+str(i):dict(p,camera=dict(p['camera'],yaw=p['camera']['yaw']+atan(i/(16*FOCAL))))
                for key,p in inputs.items() for i in range(-8,9)}
        data=dict(revision=version,chrome=browser.version,poses=r.digest(base),keys=list(inputs),modes={},photos={})
        for name,mode in MODES.items():
            r.f.prepare(page,mode)
            cases=data['modes'][name]=r.f.distinct(page,points)
            source='c8-a3/A/112/a3/CC/c3/'
            candidates=[(cases[source+str(i)]['onBody'],i) for i in range(-8,9)]
            for sample in sorted({min(candidates)[1],0,max(candidates)[1]}):
                key=source+str(sample)
                path=OUT/f'{name}-{sample}.png'
                path.write_bytes(b64decode(page.evaluate('q=>stepPhoto(q)',points[key])))
                data['photos'][path.name]=dict(key=key,sha256=sha256(path.read_bytes()).hexdigest())
            # Keep the weakest standing condition and a control with C3 hidden.
            key='c8-a3/A/112/a3/SS/c3/-7'
            shot=points[key]
            for show in [True,False]:
                actors=[p for p in shot['actors'] if show or p['id']!='c3']
                path=OUT/f"{name}-standing-{'room' if show else 'control'}.png"
                photo=page.evaluate('q=>stepPhoto(q)',dict(shot,actors=actors))
                path.write_bytes(b64decode(photo))
                data['photos'][path.name]=dict(key=key,shown=show,sha256=sha256(path.read_bytes()).hexdigest())
            print(name,len(cases),candidates,flush=True)
    r.store(RAW,data)


def verify():
    data=r.read(RAW)
    baseline=r.load_pass('after','intercept')
    assert data['revision']==baseline['revision'] and data['poses']==baseline['poses']
    result=dict(sha256=sha256(RAW.read_bytes()).hexdigest(),revision=data['revision'],modes={},photos=data['photos'])
    for name,item in data['photos'].items():
        assert sha256((OUT/name).read_bytes()).hexdigest()==item['sha256']
    for mode in MODES:
        cases=data['modes'][mode]
        assert len(cases)==136
        rows=result['modes'][mode]={}
        for key in data['keys']:
            assert baseline['masks'][mode][key]==cases[key+'/0']
            samples=[cases[key+'/'+str(i)] for i in range(-8,9)]
            rows[key]={k:[s[k] for s in samples] for k in ('body','onBody','onBodyDelta')}
        print(mode,sum(not rec['onBody'] for rec in cases.values()),'no colour,',
              sum(not rec['body'] for rec in cases.values()),'empty silhouettes')
    return result


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    target=OUT/'comparison.json'
    if args.url:
        capture(args.url)
        target.write_bytes((json.dumps(verify(),indent=2)+'\n').encode())
    assert json.loads(target.read_bytes())==verify()
