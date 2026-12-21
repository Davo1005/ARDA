"""Occupied Kiln Arcade strafes and paired first sight on a private package."""
import gzip
import json
import math
import shutil
from itertools import product
from pathlib import Path
from argparse import ArgumentParser
import dewlace_kiln as k
import copperband_kiln as cp

OUT=k.OUT.parents[1]/'waxmark/kiln'


def build(pub,work):
    k.build(pub,work)
    src=work/'src'
    shutil.copyfile(k.QA/'waxmark_kiln.cs',src/'Wax.cs')
    driver=src/'Driver.cs'
    text=driver.read_text()
    anchor='if (args[3] is "routes" or "probe")'
    assert text.count(anchor)==1
    cmd="""if(args[3]=="solo"){
        OpeningRaces.SingleMover(before,Name("solo-before"));
        OpeningRaces.SingleMover(after,Name("solo-after"));
        return 0;
    }
    if(args[3]=="refine"){
        OpeningRaces.Refine(before,Name("edge-before"),false);
        OpeningRaces.Refine(after,Name("edge-after"),true);
        return 0;
    }
    if(args[3]=="slide"){
        OpeningRaces.RunSlides(before,output,"slide-before");
        OpeningRaces.RunSlides(after,output,"slide-after");
        return 0;
    }
    """
    driver.write_bytes(text.replace(anchor,cmd+anchor).encode())
    k.check('dotnet','build',work/'Kiln.csproj','-c','Release','-v:q','-o',work/'run','-p:GameDir='+str(pub.resolve()))


def sight(pub,work):
    path=work/'sight'
    src=path/'src'
    # Build the stock project separately, then attach a room player to the unchanged race driver.
    old=src/'Corner.cs'
    if old.exists():
        assert old.read_text()==(k.QA/'waxmark_kiln_sight.cs').read_text()
        old.unlink()
    k.build(pub,path)
    shutil.copyfile(k.QA/'waxmark_kiln_sight.cs',src/'Corner.cs')
    race=src/'OpeningRaces.cs'
    text=race.read_text()
    anchor='internal void Move(WorldDefinition world, BotNavigationMesh mesh, WalkSurface deck, int tick)'
    insert="""internal Racer(WorldDefinition world, WalkSurface deck, Player body, bool markA)
            : this(world, deck, body.Team, body.Slot, markA)
        {
            if (Body.X != body.X || Body.Z != body.Z) throw new InvalidDataException("Seat mismatch");
            Body = body;
        }
        """
    assert text.count(anchor)==1
    race.write_bytes(text.replace(anchor,insert+anchor).encode())
    driver=src/'Driver.cs'
    text=driver.read_text()
    anchor='if (args[3] is "routes" or "probe")'
    assert text.count(anchor)==1
    cmd="""if(args[3]=="corner"){
        await OpeningRaces.ReadCorner(before,Name("corner-before"));
        await OpeningRaces.ReadCorner(after,Name("corner-after"));
        return 0;
    }
    """
    driver.write_bytes(text.replace(anchor,cmd+anchor).encode())
    k.check('dotnet','build',path/'Kiln.csproj','-c','Release','-v:q','-o',path/'run','-p:GameDir='+str(pub.resolve()))
    k.check('dotnet',path/'run/BotNavigationChecks.dll',pub,work/'trial',work,'corner')


ROSTERS=('fitter','wayfinder')
FLAGS=(False,True)
GRID=range(-200,201,50)
TRAVEL=(-200,0,200)


def hits(r,angles):
    assert r['accepted']==len(angles) and len(r['bands'])<=1
    for lo,hi in r['bands']:
        assert 0<=lo<=hi<len(angles)
    result=[v for lo,hi in r['bands'] for v in angles[lo:hi+1]]
    assert len(result)==r['damage']
    for side,seat in [('amber','a'),('cyan','c')]:
        x,v=r[side]
        assert abs(x-12)<=.20000001 and v*r[seat]>=0
        if r['tick']==16:
            assert abs(x-12-r[seat]*.001)<1e-9 and v==0
    return result


def row_key(r):
    return tuple(r[key] for key in ('model','low','targetLow','reverse','a','c','tick'))


def lateral(data,label):
    header,*rows=data['slide-'+label]
    assert header['server']==data['before']['serverSha256']
    expected=list(range(-450000,450001,1000))
    assert header['coarse']==expected
    assert header['rim']==[n for n in range(400000,450000,100) if n%1000]+[449990,449999]
    assert len(header['walk'])==35 and header['walk']==[-a for a in reversed(header['walk'])]
    angles={rev:sorted(expected+[n if rev else -n for n in header['rim']]) for rev in FLAGS}
    still={}; motion={}
    counts=[]
    for rev in FLAGS:
        counts.append(dict(positions=0,direct=0,uniformHits=0,allHits=0,walkHits=0,walkWithDamage=0))
    for row in rows:
        key=row_key(row)
        rev=row['reverse']
        current=counts[int(rev)]
        if row['accepted']==35:
            seq=hits(row,header['walk'])
            assert key not in motion
            motion[key]=seq
            current['walkHits']+=len(seq)
            current['walkWithDamage']+=int(bool(seq))
        else:
            seq=hits(row,angles[rev])
            assert key not in still
            still[key]=seq
            current['uniformHits']+=sum(x%1000==0 and abs(x)<450000 for x in seq)
            current['allHits']+=len(seq)
    assert set(still)==set(product(ROSTERS,FLAGS,FLAGS,FLAGS,GRID,GRID,[16]))
    assert set(motion)==set(product(ROSTERS,FLAGS,FLAGS,FLAGS,TRAVEL,TRAVEL,range(17)))
    cells={}
    for a,c in product(GRID,GRID):
        mask=0
        for rev in FLAGS:
            patterns={tuple(still[m,l,t,rev,a,c,16]) for m,l,t in product(ROSTERS,FLAGS,FLAGS)}
            assert len(patterns)==1
            seq=patterns.pop()
            counts[int(rev)]['positions']+=int(bool(seq))
            counts[int(rev)]['direct']+=int(0 in seq)
            if seq:
                mask |= 1 << int(rev)
        cells[a,c]=mask
    summary=dict(A6=counts[0],C7=counts[1],both=list(cells.values()).count(3),
                 A6only=list(cells.values()).count(1),neither=list(cells.values()).count(0))
    assert summary['both']+summary['A6only']+summary['neither']==81
    return summary,cells,still,motion


def movement_comparison(data):
    before,cells,still,walking=lateral(data,'before')
    after,new,now,motion=lateral(data,'after')
    for a,b in [(still,now),(walking,motion)]:
        assert all(set(b[key]).issubset(a[key]) for key in a)
    for x,y in zip(data['slide-before'][1:],data['slide-after'][1:],strict=True):
        assert row_key(x)==row_key(y) and x['amber']==y['amber'] and x['cyan']==y['cyan']
    assert (before['both'],before['A6only'],before['neither'])==(26,55,0)
    assert (after['both'],after['A6only'],after['neither'])==(0,49,32)
    assert sum(cells[k]==3 and new[k]==1 for k in cells)==26
    # Match each cell of the two position diagrams in the accompanying study.
    def diagram(values):
        return [''.join('.ACB'[values[a,c]] for c in GRID) for a in GRID]
    assert diagram(cells)==['AAAAAAABB']+['AAAAAABBB']*8
    assert diagram(new)==['....AAAAA']*5+['...AAAAAA']*4
    assert (before['A6']['uniformHits'],before['C7']['uniformHits'])==(199008,88616)
    assert (after['A6']['uniformHits'],after['C7']['uniformHits'])==(51448,0)
    assert [x['walkHits'] for x in (before['A6'],before['C7'],after['A6'],after['C7'])]==[18000,3752,8304,0]
    # Tick-by-tick exposure during the C7-only positive 200 mm movement.
    example=[]
    for rows in (walking,motion):
        pair=[]
        for rev in FLAGS:
            seq=[rows['fitter',False,False,rev,0,200,tick] for tick in range(17)]
            pair.append([next((n for n,s in enumerate(seq) if s),None),
                         next((n for n,s in enumerate(seq) if 0 in s),None)])
        example.append(pair)
    assert example==[[[0,10],[6,10]],[[0,None],[None,None]]]
    return dict(gridEach=1296*1353,equalSpacingEachDirection=648*899,
        walkingEach=2448*35,bothToA6only=26,before=before,after=after,
        movingC7Positive200FirstAnyAndCentre=example)


def edges(data,label):
    header,*rows=data['edge-'+label]
    assert len(rows)==648
    keys=set()
    samples=0
    intervals={}
    for r in rows:
        result=r['outcome']
        key=row_key(result)
        assert key not in keys
        keys.add(key)
        a,c=result['a'],result['c']
        corners=[(12.122,-17.875),(12.122,-18.625)]
        if label=='after':
            corners.extend([(12.349,-17.795),(12.349,-17.875)])
        def cast(x,z):
            dx=x-(12+.001*a)
            dz=z-25
            return 1e6*(-50*dx-(c-a)*.001*dz)/math.hypot(dx,dz)
        edge=min(cast(*p) for p in corners)
        lo=math.floor(edge)
        assert abs(r['edge']-edge)<1e-6
        assert r['offsets']==sorted(set(range(lo-5,lo+7))|{-450001,-449999,-449990})
        seq=hits(result,r['offsets'])
        assert seq==[p for p in r['offsets'] if -450000<p<edge]
        samples+=result['accepted']
        if a==c and a in TRAVEL:
            intervals[str(a)]=None if not seq else dict(lastHitUm=lo,firstMissUm=lo+1,
                                    geometricWidthMm=round(450+edge/1000,6))
    assert keys==set(product(ROSTERS,FLAGS,FLAGS,[False],GRID,GRID,[16]))
    return dict(probes=samples,alignedByShiftMm=intervals)


def solo(data,label):
    header,*rows=data['solo-'+label]
    angles=header['offsets']
    assert len(angles)==27 and 0 in angles and angles==sorted(set(angles))
    assert len(rows)==1604
    ranges={}
    for move,rev in product(FLAGS,FLAGS):
        observed={}
        for r in rows:
            sample=r['row']
            if r['moveCyan']!=move or sample['reverse']!=rev:
                continue
            assert sample['a' if move else 'c']==0
            assert (sample['model'],sample['low'],sample['targetLow'],sample['tick'])==('fitter',False,False,16)
            observed[sample['a']+sample['c']]=hits(sample,angles)
        assert list(observed)==list(range(-200,201))
        def start(test):
            valid=[n for n,v in observed.items() if test(v)]
            if not valid:
                return None
            assert valid==list(range(valid[0],201))
            return valid[0]
        name=('C7' if move else 'A6')+'Moves'+('C7' if rev else 'A6')+'Fires'
        ranges[name]=[start(bool),start(lambda s:0 in s)]
    assert ranges['A6MovesA6Fires']==[-200,None] and ranges['A6MovesC7Fires']==[None,None]
    assert ranges['C7MovesA6Fires']==([-200,143] if label=='before' else [-42,None])
    assert ranges['C7MovesC7Fires']==([81,143] if label=='before' else [None,None])
    return dict(shots=len(rows)*27,firstAnyAndCentreMm=ranges)


def sight_summary(data):
    original=data['corner-before']
    trial=data['corner-after']
    assert original['tracks']==trial['tracks'] and len(original['tracks'])==32
    for r in original['tracks']:
        cyan=r['team']=='cyan'
        deck=data['deck-before']['sides'][0 if cyan else 1]['seats'][r['seat']-1]
        assert len(r['digest'])==64 and r['tick']==deck['mark'+('A' if r['cyanA']==cyan else 'B')+'DeckTicks']
        assert r['contacts']==0
    for tape,first in ((original,37),(trial,65)):
        checks=tape['checks']
        assert len(checks)==364 and {(r['cyanA'],r['model'],r['tick']) for r in checks}==set(product(FLAGS,ROSTERS,range(91)))
        for r in checks:
            visible=r['tick']>=first
            assert r['ca']==r['ac']==visible
            assert (r['toAmber'],r['toCyan'])==(('a4','c7') if visible else (None,None))
    for a,b in zip(original['checks'],trial['checks'],strict=True):
        assert all(a[p]==b[p] for p in ('model','cyanA','tick','c','a'))
    return dict(exactTracks=32,firstMutualSightAndDamage=[37,65],delayTicks=28,
                shotsEach=728,rosters=list(ROSTERS),assignments=2)


def compare(data):
    old,new=data['before'],data['after']
    revisions=[old['revision'],new['revision']]
    for label,rev in zip(('before','after'),revisions,strict=True):
        assert all(data[key+'-'+label]['mapRevision']==rev for key in ('access','dense','corner','deck'))
        assert all(data[key+'-'+label][0]['mapRevision']==rev for key in ('solo','slide','edge'))
        assert data['hits'][label]['mapRevision']==rev and data['hits'][label]['serverSha256']==old['serverSha256']
    mesh=data['mesh']
    assert mesh['map']==[old['mapSha256'],new['mapSha256']]
    assert mesh['block']==k.read(cp.OUT/'comparison.json')['block']
    assert {tuple(round(n,6) for n in v) for v in mesh['geometry']['vertices']}=={
        (x,y,z) for x in (12.022,12.349) for y in (0,1.85) for z in (-17.875,-17.795)}
    assert k.access(data['access-before']['runs'],data['access-after']['runs'])==[]
    assert k.dense(data['dense-before'])==2456 and k.dense(data['dense-after'])==336
    m=data['moving']
    assert m['serverSha256']==old['serverSha256'] and [m['priorRevision'],m['revision']]==revisions
    assert (m['samples'],m['screened'],m['exposed'],m['positionChanges'])==(92160,164,0,0)
    assert data['verdict']=={'issue':None}
    result=dict(server=old['serverSha256'],revisions=revisions,block=mesh['block'],
        recommendation='Keep private. All 26 reciprocal positions became A6-only.',
        lateral=movement_comparison(data),sight=sight_summary(data),
        edges={s:edges(data,s) for s in ('before','after')},
        singleMover={s:solo(data,s) for s in ('before','after')},
        opening=cp.shots(data),dense=[2456,336],deck=cp.races(data),routes=k.route_summary(old,new),
        extraTrips=160,changedTrips=0,moving=dict(samples=92160,screened=164,added=0,changedPositions=0))
    ext=result['edges']['after']['alignedByShiftMm']
    assert (ext['0']['lastHitUm'],ext['0']['firstMissUm'])==(-407745,-407744)
    return result


def seal(pub,work):
    keys='before after access-before access-after moving verdict hits dense-before dense-after deck-before deck-after corner-before corner-after'
    data={key:k.read(work/(key+'.json')) for key in keys.split()}
    data['mesh']=k.measure_mesh(pub,work)
    for label in ('before','after'):
        for test in ('slide','edge','solo'):
            key=test+'-'+label
            path=work/(key+('.jsonl' if test=='slide' else '.json'))
            data[key]=[json.loads(line) for line in path.read_text().splitlines()]
    results=compare(data)
    OUT.mkdir(exist_ok=True,parents=True)
    path=OUT/'trials.json.gz'
    path.write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),compresslevel=6,mtime=0))
    (OUT/'comparison.json').write_bytes((json.dumps(dict(results,sha256=k.digest(path)),indent=2)+'\n').encode())


def verify():
    path=OUT/'trials.json.gz'
    summary=compare(json.loads(gzip.decompress(path.read_bytes())))
    assert dict(summary,sha256=k.digest(path))==k.read(OUT/'comparison.json')
    print('Verified 81 lateral positions, 401 single-seat offsets, 32 tracks, 128 races and 160 extra trips.')
    print('26 previously reciprocal positions became A6-only. Keep the shallow return private.')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('capture','seal','verify'))
    p.add_argument('publication',type=Path,nargs='?')
    p.add_argument('work',type=Path,nargs='?')
    args=p.parse_args()
    if not __debug__:
        p.error('Enable assertions')
    if args.action!='verify':
        if not args.publication or not args.work:
            p.error('Supply a publication and separate empty scratch directory')
        pub,work=args.publication.resolve(),args.work.resolve()
        if work==pub or pub in work.parents or work in pub.parents:
            p.error('Use a separate scratch directory')
        if args.action=='capture':
            build(pub,work)
            k.prepare(pub,work,.227,.08,0,'lip')
            for action in ('routes','race','damage','slide','refine','solo'):
                k.run(pub,work,action)
            sight(pub,work)
        seal(pub,work)
    verify()
