"""Windlass. Compare C5 at the same crossings, through the stair turn and on arrival."""
from argparse import ArgumentParser
from gzip import compress,decompress
from hashlib import sha256
import json
from pathlib import Path

from tiller_trace import capture, check, gap, HERE as TILLER

HERE=TILLER.parents[1]/'windlass/traces'
STAGES=('before','after')
LINES=(
    ('z',3.45,75),('x',11.8,76),('z',3.8,77),('x',12.6,80),('z',6.4,87),
    ('z',10,100),('z',13,110),('x',18,130),('x',21.4,135),('x',22.4,142),
    ('z',15.6,152),('z',17.6,152)
)


def stored(path):
    return json.loads(decompress(path.read_bytes()))


def passage(frames,axis,coordinate,minimum):
    # Mark the first increasing crossing on this leg. Preserve its two
    # observed times. Linear interpolation estimates the in-between time.
    for u,v in zip(frames,frames[1:]):
        if v['cursor']>=minimum and u[axis]<coordinate<=v[axis]:
            fraction=(coordinate-u[axis])/(v[axis]-u[axis])
            other='z' if axis=='x' else 'x'
            return dict(step=v['tick'],begin=u['ms'],end=v['ms'],
                        crossMs=round(u['ms']+fraction*v['dt'],3),
                        otherM=round(u[other]+fraction*(v[other]-u[other]),5))
    raise ValueError((axis,coordinate,minimum))


def compare(runs):
    early=stored(TILLER/'early.json.gz')
    a,b=(runs[k] for k in STAGES)
    assert a['frames']==stored(TILLER/'after.json.gz')['frames']
    assert all(early[k]==a[k]==b[k] for k in ('plan','cells','blocks','goal','spawn','intervals'))
    assert a['mapRevision']==b['mapRevision'] and a['server']!=b['server']
    assert [r['ms'] for r in (early,a,b)]==[20644,21184,20839]
    samples={'early':early,**runs}
    builds={k:check(v) for k,v in samples.items()}
    assert builds['early']['contacts']==[409,421]
    assert not any(builds[k]['contacts'] for k in STAGES)
    old,new=a['frames'],b['frames']
    assert old[:204]==new[:204] and old[204]['x']!=new[204]['x']
    assert old[204]['cursor']==new[204]['cursor']==75
    assert a['cells'][75:78]==[dict(x=11.600000000000001,z=3.6),dict(x=12,z=3.6),dict(x=12,z=4)]
    readings=[]
    for tick in (203,204,205):
        f=new[tick]
        room=f['x']-a['cells'][75]['x']
        drift=-f['vx']*f['speed']/60
        readings.append(dict(tick=tick,roomMm=round(1000*room,4),driftMm=round(1000*drift,4),
                             projectedMarginMm=round(1000*(room-drift),4)))
    assert [s['projectedMarginMm']>3 for s in readings]==[True,True,False]
    assert [next(f['tick'] for f in row if f['cursor']==76) for row in (old,new)]==[210,208]
    lines=[]
    for axis,coordinate,minimum in LINES:
        times={k:passage(v['frames'],axis,coordinate,minimum) for k,v in samples.items()}
        saved=times['before']['crossMs']-times['after']['crossMs']
        lines.append(dict(axis=axis,coordinate=coordinate,minimumCursor=minimum,
                          times=times,savedMs=round(saved,3)))
    assert 344<lines[-1]['savedMs']<346
    rises={k:next(f['ms'] for f in v['frames'] if f['y']>3.201) for k,v in samples.items()}
    assert rises==dict(early=18388,before=18869,after=18524)
    assert all(builds['after']['closest'][str(n)]['mm']>=5 for n in (20,22,40))
    report=dict(builds=builds,first=204,readings=readings,crossings=lines,aboveFloorMs=rises,
                savedMs=a['ms']-b['ms'],remainingMs=b['ms']-early['ms'])
    tracks={}
    for tag in STAGES:
        row=runs[tag]
        tracks[tag]=[dict(t=f['tick'],ms=f['ms'],dt=f['dt'],cursor=f['cursor'],
                          x=round(f['x'],6),z=round(f['z'],6),speed=f['speed'],
                          gap=[round(gap(row,f,i),3) for i in (40,20,22)])
                     for f in row['frames'][200:421]]
    data=dict(tracks=tracks,lines=lines,radius=a['radius'],cells=a['cells'],
              walls={str(i):a['blocks'][i] for i in (40,20,22)})
    script=('window.windlassPath='+json.dumps(data,separators=(',',':'))+';\n').encode()
    report['viewerSha256']=sha256(script).hexdigest()
    return report,script


def verify():
    summary,script=compare({k:stored(HERE/(k+'.json.gz')) for k in STAGES})
    assert summary==json.loads((HERE/'comparison.json').read_bytes())
    assert script==(HERE/'route.js').read_bytes()
    return summary


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=(*STAGES,'seal','verify'))
    cli.add_argument('build',type=Path,nargs='?')
    cli.add_argument('--scratch',type=Path,default=Path('.local-check/windlass-final'))
    args=cli.parse_args()
    if args.action in STAGES:
        args.scratch.mkdir(parents=True,exist_ok=True)
        capture(args.build.resolve(),(args.scratch/(args.action+'.json')).resolve(),False)
    else:
        if args.action=='seal':
            raw={k:(args.scratch/(k+'.json')).read_bytes() for k in STAGES}
            summary,script=compare({k:json.loads(v) for k,v in raw.items()})
            HERE.mkdir(parents=True,exist_ok=True)
            for k,content in raw.items():
                (HERE/(k+'.json.gz')).write_bytes(compress(content,mtime=0))
            (HERE/'comparison.json').write_bytes((json.dumps(summary,indent=2)+'\n').encode())
            (HERE/'route.js').write_bytes(script)
        print('C5 arrival verified.',verify()['savedMs'],'ms saved.')
