"""Group archived lamp gaps by entry pane and first solid block from either end."""
from collections import Counter
from gzip import decompress
import json
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from tempfile import TemporaryDirectory
import subprocess

QA=Path(__file__).resolve().parent

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds'
HERE = ROOT/'keelson'
SOURCE = ROOT/'filigree/routes'


def load(path):
    data=path.read_bytes()
    return json.loads(decompress(data) if path.suffix=='.gz' else data)


def bounds(block):
    x,z=block['x'],block['z']
    dx,dz=block['w']/2,block['d']/2
    return ((x-dx,x+dx),(0,block['h']),(z-dz,z+dz))


def entry(point,goal,box):
    low,high=0.,1.
    for x,y,(lo,hi) in zip(point,goal,box):
        if x==y:
            if not lo<=x<=hi:
                return None
            continue
        a,b=sorted(((lo-x)/(y-x),(hi-x)/(y-x)))
        low,high=max(low,a),min(high,b)
        if low>high:
            return None
    return low


def capture(pub,segments):
    with TemporaryDirectory() as name:
        root=Path(name)
        spec=(QA/'wheeltrack_checks.csproj').read_bytes()
        project=root/'Replay.csproj'
        project.write_bytes(spec.replace(b'wheeltrack_checks.cs',b'keelson_glass.cs'))
        (root/'keelson_glass.cs').write_bytes((QA/'keelson_glass.cs').read_bytes())
        (root/'in.json').write_bytes(json.dumps(segments).encode())
        subprocess.run(['dotnet','build',project,'-c','Release','--artifacts-path',root/'obj',
                        '-o',root/'bin',f'-p:GameDir={pub.resolve()}','-v:q'],check=True)
        subprocess.run(['dotnet',root/'bin/BotNavigationChecks.dll',pub.resolve(),
                        root/'in.json',root/'out.json'],check=True)
        return load(root/'out.json')


def pane(coordinates,box):
    d,name=min((abs(coordinates[i]-box[i][j]),name)
               for i,j,name in ((0,0,'W'),(0,1,'E'),(2,0,'S'),(2,1,'N')))
    assert d<1e-6
    return name


def summarize(block,pub=None,records=None):
    box=bounds(block)
    paths=load(ROOT/'wickglass/native/after-cerulean-tracks.json.gz')['paths']
    tracks={r['name']:r['samples'] for r in paths}
    lines=load(SOURCE/'lines.json.gz')['contacts78']
    controls=load(SOURCE/'post.json.gz')
    samples={(r['label'],r['tick']):r for r in controls}
    groups=Counter()
    markers=Counter()
    checked=0
    examples=[]
    segments=[]
    for name,tick,a,b,lamp,frame in lines:
        seats,marks=name.split()
        ends=[]
        for seat,mark in zip(seats.lower().split('/'),marks,strict=True):
            row=tracks[f'{seat}-{mark}'][tick]
            assert row[0]==tick
            ends.append((row[1],row[2]+1.21,row[3]))
        start,end=ends
        for p,q,pos in ((start,end,a),(end,start,b)):
            t=entry(p,q,box)
            assert t is not None and all(abs(x+(y-x)*t-v)<1e-6 for x,y,v in zip(p,q,pos))
        segments.append(ends)
    if pub:
        records=capture(pub,segments)
    assert records['revision']==load(HERE/'release.json')['worlds']['lisbon']
    for (name,tick,a,b,lamp,frame),pair in zip(lines,records['results'],strict=True):
        if (name,tick) in samples:
            s=samples[name,tick]
            for k,index in zip(('cyanToAmber','amberToCyan'),pair):
                assert index in [f['index'] for f in s[k]['centreHit']['faces']]
            checked+=1
        if name.startswith('C7/A2 ') and tick in (126,130):
            examples.append(dict(label=name,tick=tick,first=pair,frame=frame))
        if lamp is None and frame is None:
            key=pane(a,box)+pane(b,box)
            groups[key]+=1
            markers[key+' '+str(pair[0])+'/'+str(pair[1])]+=1
    assert len(lines)==2376 and checked==246
    assert groups=={'SN':502,'WN':378,'SE':278}
    return records,dict(segmentSha256=sha256(json.dumps(segments).encode()).hexdigest(),
                crossings=len(lines),controls=checked,
                panes=dict(sorted(groups.items())),firstBlocks=dict(sorted(markers.items())),examples=examples)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--build',type=Path)
    cli.add_argument('--seal',action='store_true')
    args=cli.parse_args()
    archive=HERE/'glass.json'
    if args.seal:
        if not args.build:
            cli.error('--seal needs --build with the recorded publication')
        references=load(SOURCE/'post.json.gz')
        block=next(f['block'] for r in references if r['cyanToAmber']['centreHit']
                   for f in r['cyanToAmber']['centreHit']['faces'] if f['index']==78)
        rows,summary=summarize(block,args.build)
        assert rows['assembly']==load(HERE/'release.json')['serverSha256']
        payload=dict(block=block,records=rows,summary=summary)
        archive.write_bytes((json.dumps(payload,separators=(',',':'))+'\n').encode())
    report=load(archive)
    assert report['records']['assembly']==load(HERE/'release.json')['serverSha256']
    rows,summary=summarize(report['block'],None if args.seal else args.build,report['records'])
    assert rows['results']==report['records']['results'] and summary==report['summary']
    print(summary)
