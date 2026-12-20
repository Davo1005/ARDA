"""Compare the shipped tug with Goldtrace's unpainted boat and its separate browser trial."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
from goldtrace_water import capture, verify, sync_playwright, SIZES, OUT

ROOT=OUT.parent.parent/'tuglight'


def read(path):
    return json.loads(path.read_bytes())


def check(out):
    result=read(out/'comparison.json')
    verify(result,out,release=read(out.parent/'portable.json'))
    for run,study in zip(result['runs'],read(OUT/'comparison.json')['runs'],strict=True):
        assert run['width']==study['width']
        for a,b in zip(run['frames'],study['frames'],strict=True):
            assert all(a.get(key)==b.get(key) for key in ('stage','camera','screen','webgl','canvas','postcard'))
    for before in read(OUT.parent/'tug/photos.json')['runs']:
        current=next(r for r in result['runs'] if r['width']==before['width'])
        for a,b in zip(before['frames'][2:],current['frames'][2:4],strict=True):
            assert a['step']==b['stage']=='water' and a['camera']==b['camera']
            assert a['canvas']['rgba']==current['frames'][2-b['zoom']]['screen']['rgba']!=b['screen']['rgba']
            assert sha256((OUT.parent/'tug'/a['file']).read_bytes()).hexdigest()==a['sha256']
    print('Unpatched module hashes, baseline deliveries and all six trial views agree.')


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=('capture','verify'))
    ap.add_argument('--url',default='http://127.0.0.1:5081')
    ap.add_argument('--out',type=Path,default=ROOT/'water')
    args=ap.parse_args()
    if args.action=='capture':
        args.out.mkdir(parents=True,exist_ok=True)
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            runs=[capture(browser,args.url.rstrip('/'),args.out,w,h,study=False) for w,h in SIZES]
            data=dict(chrome=browser.version,runs=runs)
        (args.out/'comparison.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
    check(args.out)
