"""Compare full Breakwater rooms, then refine the occupied A3 and A8 angles."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import groupby
import json
from math import asin, atan2, degrees, hypot
from pathlib import Path
import subprocess


def bands(values):
    """Inclusive occupied ranges in tenths of a millimetre, preserving any internal misses."""
    spans=[]
    cursor=-4499
    for seat,group in groupby(values):
        first=cursor
        cursor+=sum(1 for _ in group)
        if seat!='.':
            spans.append((seat,first,cursor-1))
    assert cursor==4500
    return spans


def summarize(root,folders):
    def read(name):
        return json.loads((root/(name+'.json')).read_bytes())

    coarse=read('coarse')
    assert coarse['comparison']['passed'] and len(coarse['aims'])==109
    shots=coarse['after']
    editions=[]
    rows=[]
    for tag,folder in zip(('before','after'),folders):
        row=read(tag)
        sha=sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest()
        assert row['server']==coarse[tag]['serverSha256']==sha
        assert row['revision']==coarse[tag]['mapRevision']
        editions.append(dict(serverSha256=row.pop('server'),mapRevision=row.pop('revision')))
        rows.append(row)
    assert rows[0]==rows[1]
    assert all(coarse['before'][k]==shots[k] for k in ('acceptedShots','fixtures','damage'))
    assert shots['acceptedShots']==120336
    assert [i for i,aim in enumerate(coarse['aims']) if aim['metres']==0]==[8]
    assert all(f['damagingShots']==0 for f in shots['fixtures'] if not f['fixture'].startswith('uniform'))
    by_pair=Counter()
    signatures={}
    for hit in shots['damage']:
        pose=hit['pose']
        key=pose['shooter']+'>'+pose['target']
        assert pose['target']==hit['victim']
        assert hit['fixture'].startswith('uniform')
        signature=hit['aimIndices']
        assert 8 not in signature and signatures.setdefault(key,signature)==signature
        by_pair[key]+=len(signature)
    assert sum(by_pair.values())==2040
    assert all(by_pair[k]==8*len(indices) for k,indices in signatures.items())
    raw=rows[1]
    assert len(raw['scans'])==10 and len(raw['steps'])==30
    starts=raw['starts']
    focus={}
    for key,tape in raw['scans'].items():
        actor,target=key.split('>')
        x,z,_=starts[actor]
        u,v,_=starts[target]
        distance=hypot(u-x,v-z)
        assert len(tape)==8999 and tape[4499]=='.'
        ranges=[]
        for seat,lo,hi in bands(tape):
            assert seat==target[1]
            ranges.append(dict(victim=target,chordMm=[lo/10,hi/10],
                               yawDeltaDeg=[round(degrees(asin(i/10000/distance)),7) for i in (lo,hi)],
                               samples=hi-lo+1))
        accepted={}
        for index,probe in enumerate(coarse['aims']):
            mm=round(probe['metres']*1000,2)
            expected=index in signatures.get(key,())
            if expected:
                angle=atan2(mm/1000,distance) if probe['sweep']=='legacy' else asin(mm/1000/distance)
                accepted.setdefault(probe['sweep'],[]).append([mm,round(degrees(angle),7)])
            if probe['sweep']=='chord' and abs(mm)<450 and mm.is_integer():
                assert (tape[4499+int(mm)*10]!='.')==expected
        walk={mode:raw['steps'][key+'/'+mode] for mode in ('cyan','amber','both')}
        assert all(len(t)==16 and t[0]=='.' and set(t)<={'.',target[1]} for t in walk.values())
        edges={-4499,0,4499}
        for i in range(1,len(tape)):
            if tape[i]!=tape[i-1]:
                edges.update([i-4500,i-4499])
        assert sorted(edges)==raw['controls'][key]
        focus[key]=dict(rangeM=round(distance,7),yawDeg=round(degrees(atan2(u-x,v-z)),7),
                        uniformHits=by_pair[key],offsetMmAndYawDeg=accepted,dense=ranges,
                        boundaryMm=[i/10 for i in sorted(edges)],walkTicks=walk)
    victims=Counter()
    for pair,count in by_pair.items():
        victims[pair.split('>')[1]]+=count
    assert (victims['a3'],victims['a8'])==(672,336)
    assert {k:v for k,v in raw['steps'].items() if v!='.'*16}=={
        'c2>a3/cyan':'..........33333.', 'a3>c2/cyan':'..........22222.'}
    assert [(v['tick'],v['clear']) for v in raw['approach']]==[(t,10<=t<=14) for t in range(9,16)]
    return dict(editions=editions,shots=shots['acceptedShots'],hits=sum(by_pair.values()),
                intercepted=sum(f['interveningHits'] for f in shots['fixtures']),
                centreMisses=shots['acceptedShots']//109,byVictim=victims,byPair=dict(sorted(by_pair.items())),
                starts=starts,focus=focus,c2Forward=raw['approach'],
                boundaryAttempts=36*sum(map(len,raw['controls'].values())),
                denseAttempts=8999*10,stepAttempts=16*30,traceSha256=sha256(
                    json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Assertions are required")
    parser=ArgumentParser(description=__doc__)
    for name in ('before','after','scratch'):
        parser.add_argument(name,type=Path)
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    root=args.scratch.resolve()
    folders=[args.before.resolve(),args.after.resolve()]
    if not args.verify:
        root.mkdir(exist_ok=True,parents=True)
        subprocess.run(['dotnet','build',Path(__file__).with_suffix('.csproj'),'-c','Release',
                        '-p:Publication='+str(folders[1]),'--artifacts-path',root/'obj',
                        '-o',root/'bin','-v:q'],check=True)
        subprocess.run(['dotnet',root/'bin/BotNavigationChecks.dll',*folders,root],check=True)
    report=summarize(root,folders)
    # Keep the ten direction records readable without thousands of tiny array rows.
    focus=report.pop('focus')
    lines=[json.dumps(report,indent=2)[:-2]+',', '  "focus": {']
    lines.append(',\n'.join('    '+json.dumps(k)+': '+json.dumps(v,separators=(',',':'))
                            for k,v in focus.items()))
    (root/'angles.json').write_bytes(('\n'.join(lines)+'\n  }\n}\n').encode())
    assert json.loads((root/'angles.json').read_bytes())==dict(report,focus=focus)
    print('Breakwater',report['hits'],'hits',report['intercepted'],'interceptions')
