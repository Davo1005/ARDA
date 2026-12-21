"""Exercise both shutters, static frames and the moving rescue car."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/shutter'
WORLD='kestrel-cableway'


def record(browser,url,folder):
    from highbeam_light_check import compare
    from haulback_tour_check import run
    folder.mkdir(exist_ok=True,parents=True)
    report=compare(browser,url,folder)
    print(report['revision'],len(report['samples']),flush=True)
    report['winch']=[]
    for software,motion in [(True,False),(False,True)]:
        for width in [320,1120]:
            row=run(browser,url,folder,width,software,motion)
            report['winch'].append(row)
    report['hashes']={p.name:sha256(p.read_bytes()).hexdigest()for p in folder.iterdir()
                       if p.suffix in ('.png','.jpg','.webp')}
    (folder/'signal.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    return report


def capture(url,folder):
    from playwright.sync_api import sync_playwright
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        return record(browser,url,folder)


def read(file):
    return json.loads(file.read_bytes())


def validate(a,b):
    versions=read(ROOT/'atlas.json')['sectors'][WORLD]
    assert a['revision']==versions['before'] and b['revision']==versions['after']
    assert a['geometry']==b['geometry']
    assert len(a['samples'])==len(b['samples'])==8
    for view in ('watch','reply'):
        intervals=a['geometry'][view]['intervals']
        assert intervals==[[10,470],[850,1980],[2360,2820]]
    assert len(a['winch'])==len(b['winch'])==4
    for x,y in zip(a['winch'],b['winch'],strict=True):
        for k in ('visits','mode','width','motion'):
            assert x[k]==y[k]
        assert len(x['visits'])==33 and not x['errors'] and not y['errors']
        for row in (x,y):
            if row['mode']=='webgl':
                assert row['motion'] and row['postcard']['exactFrame']
    for x,y in zip(a['samples'],b['samples'],strict=True):
        assert x==y and min(x['changed'])>10
    print('Eight light sequences, two lamp positions, four extended winch tours per build.')


def seal(folder):
    data={side:read(folder/side/'signal.json')for side in ('before','after')}
    validate(data['before'],data['after'])
    path=ROOT/'story/signal.json'
    path.write_bytes((json.dumps(data,indent=2)+'\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action')
    parser.add_argument('folder',type=Path,nargs='?')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='verify':
        data=read(ROOT/'story/signal.json')
        validate(data['before'],data['after'])
    elif args.action=='seal':
        seal(args.folder)
    else:
        capture(args.action,args.folder)
