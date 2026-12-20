"""Check the kite challenge, retries, both exits and return."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import gzip
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/loomshade'
KEEP = {'bench','teal','gold','vane','launch','stall','soar','hint','safe'}


def read(path):
    return json.loads(path.read_bytes())


def compare(a,b):
    assert a.keys()==b.keys() and not a['errors'] and not b['errors']
    assert all(a[k]==b[k] for k in a if k!='visits')
    assert len(a['visits'])==len(b['visits'])==36
    positions=[]
    for first,last in zip(a['visits'],b['visits']):
        assert first.keys()==last.keys()
        assert all(first[k]==last[k] for k in first if k!='camera')
        one,two=first['camera'],last['camera']
        assert one.keys()==two.keys() and all(one[k]==two[k] for k in one if k!='yaw')
        positions.append(abs(one['yaw']-two['yaw']))
    assert max(positions)<1e-10
    names={row['step'] for row in b['visits']}
    assert names==KEEP
    assert sum(r['step']=='safe' for r in a['visits'])>=2
    assert {r['reduced'] for r in a['visits']}=={False,True}
    assert a['edges']==18 and {x['camera']['zoom'] for x in a['visits']}=={False,True}
    return dict(width=a['width'],visits=len(positions),input='touch' if a['touchEmulation'] else 'keyboard',
                maxYawDelta=max(positions),steps=len(names))


def snapshot(path):
    return sha256(path.read_bytes()).hexdigest()


def build(before,after,dest):
    dest.mkdir(parents=True,exist_ok=True)
    records,images={},{}
    for stage,folder in [('before',before),('after',after)]:
        data=read(folder/'kitewire.json')
        for run in data:
            for row in run['visits']:
                file=row.pop('file',None)
                if file and row['step'] in KEEP:
                    name=stage+'-'+file
                    shutil.copyfile(folder/file,dest/name)
                    images[name]=snapshot(dest/name)
        records[stage]=data
    blob=gzip.compress(json.dumps(records,ensure_ascii=False,separators=(',',':')).encode(),mtime=0)
    (dest/'steps.json.gz').write_bytes(blob)
    result=[compare(a,b) for a,b in zip(records['before'],records['after'],strict=True)]
    report=dict(photos=images,loops=result,sha256=sha256(blob).hexdigest())
    (dest/'tour.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


def live(url,touch,folder,dest):
    from kitewire_tour_check import check, sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        run=check(browser,url,folder,320 if touch else 1120)
    for row in run['visits']:
        row.pop('file',None)
    previous=json.loads(gzip.decompress((dest/'steps.json.gz').read_bytes()))['after'][int(not touch)]
    return dict(compare(previous,run),zoom=[False,True],replayed=True,browserErrors=run['errors'])


def flight(before,after,dest):
    captures={}
    for tag,folder in [('before',before),('after',after)]:
        data=captures[tag]=read(folder/'flight.json')
        photos={p['file']:p['sha256'] for items in data['frames'].values() for p in items}
        photos.update({p['file']:p['sha256'] for items in data['stages'].values() for p in items.values()})
        assert len(photos)==90
        assert all(snapshot(folder/name)==h for name,h in photos.items())
    a,b=captures['before'],captures['after']
    assert a['frames']==b['frames']
    for mode in ('WebGL','Canvas'):
        one,two=a['stages'][mode],b['stages'][mode]
        assert [k for k in one if one[k]!=two[k]]==['safe']
    report=dict(**captures,matchedFiles=len(photos)-2)
    (dest/'flight.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


def verify(dest):
    report=read(dest/'tour.json')
    assert len(report['photos'])==36
    for name,digest in report['photos'].items():
        assert snapshot(dest/name)==digest
    assert snapshot(dest/'steps.json.gz')==report['sha256']
    runs=json.loads(gzip.decompress((dest/'steps.json.gz').read_bytes()))
    assert report['loops']==[compare(a,b) for a,b in zip(runs['before'],runs['after'],strict=True)]
    print(report['loops'])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--before',type=Path)
    ap.add_argument('--after',type=Path)
    ap.add_argument('--flight',nargs=2,type=Path,metavar=('OLD','NEW'))
    ap.add_argument('--out',type=Path,default=ROOT/'tour')
    args=ap.parse_args()
    if args.before and args.after:
        build(args.before,args.after,args.out)
    if args.flight:
        flight(*args.flight,args.out)
    verify(args.out)
