"""Occupied Kiln Arcade reply windows. Only a scratch copy receives geometry."""
import gzip
import hashlib
from itertools import product
import json
import math
from pathlib import Path
from argparse import ArgumentParser
import shutil
import time
import dewlace_kiln as k
import waxmark_kiln as wm

OUT=k.OUT.parents[1]/'potsherd/kiln'
# Millimetres beyond the cover and depth in millimetres. Negative depth = side strip set back by half its depth.
BOXES=[(0,0),(227,80),(2,8),(6,80),(7,80),(20,80),(60,80),(100,80),(155,80)]
SIDES=[(4,-80),(5,-20),(6,-80),(7,-80)]


def build(pub,work):
    base=work/'base'
    k.build(pub,base)
    path=work/'rig'
    src=path/'src'
    shutil.copytree(base/'src',src,dirs_exist_ok=True)
    shutil.copyfile(base/'Kiln.csproj',path/'Kiln.csproj')
    shutil.copyfile(k.QA/'waxmark_kiln_sight.cs',src/'Corner.cs')
    shutil.copyfile(k.QA/'potsherd_kiln.cs',src/'Reply.cs')
    slide=(k.QA/'waxmark_kiln.cs').read_text()
    # The same acceleration, stopping check and cadence, with a wider displacement bound.
    assert slide.count('.200000001')==1
    (src/'Slide.cs').write_bytes(slide.replace('.200000001','.400000001').encode())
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
    cmd="""if(args[3]=="reply"){
        var world = new WorldCatalog(Path.Combine(after,"wwwroot")).Get("kiln-arcade");
        await KilnReturn.Write(after,Name("routes"));
        await Opening.Access(after,Name("access"));
        Opening.Dense(after,Name("dense"));
        File.WriteAllText(Name("deck"),JsonSerializer.Serialize(OpeningRaces.Kiln(world),new JsonSerializerOptions(JsonSerializerDefaults.Web)));
        await OpeningRaces.ReadCorner(after,Name("corner"));
        if(before!=after) await OpeningRaces.CompareMovingSight("kiln-arcade",before,after,Name("moving"));
        OpeningRaces.Reply(world,Name("reply"),int.Parse(args[4]),int.Parse(args[5]));
        return 0;
    }
    """
    driver.write_bytes(text.replace(anchor,cmd+anchor).encode())
    k.check('dotnet','build',path/'Kiln.csproj','-c','Release','-v:q','-o',path/'run','-p:GameDir='+str(pub.resolve()))


def capture(pub,work,boxes=BOXES):
    for dx,depth in boxes:
        start=time.monotonic()
        path=work/f'{dx}-{depth}'
        path.mkdir(exist_ok=True,parents=True)
        if depth<0:
            trial=k.prepare(pub,work,dx/1000,-depth/1000,-depth/2000,'screen')
        else:
            trial=k.prepare(pub,work,dx/1000,depth/1000,0,'lip') if dx else pub
        if dx:
            (path/'mesh.json').write_text(json.dumps(k.measure_mesh(pub,work)))
        k.check('dotnet',work/'rig/run/BotNavigationChecks.dll',pub,trial,path,'reply',str(dx),str(depth))
        print(dx,depth,'in',round(time.monotonic()-start,1),'seconds',flush=True)


def opening(pub,work):
    trial=k.prepare(pub,work,.006,.08,.04,'screen')
    k.check('dotnet',work/'rig/run/BotNavigationChecks.dll',pub,trial,work/'lead','damage')


def signature(row):
    return hashlib.sha256(json.dumps(row,sort_keys=True,separators=(',',':')).encode()).hexdigest()


COMMON={-449999,-449990,-449000,-440000,-432000,-400000,-350000,-300000,-250000,
        -200000,-150000,-100000,-50000,0,50000,100000,150000,200000,250000,300000,
        350000,400000,410000,420000,430000,440000,449000,449990,449999}


def pack(row):
    angles=row['offsets']
    assert angles==sorted(set(angles)) and COMMON.issubset(angles)
    group=row['trials'] if 'trials' in row else [row['trial']]
    first=group[0]
    models=list(product(wm.ROSTERS,wm.FLAGS,wm.FLAGS)) if 'trials' in row else [('fitter',False,False)]
    assert [(s['model'],s['low'],s['targetLow']) for s in group]==models
    a,c,rev=first['a'],first['c'],first['reverse']
    for s in group:
        assert (s['a'],s['c'],s['reverse'],s['tick'])==(a,c,rev,16)
        for side,shift in [('amber',a),('cyan',c)]:
            x,v=s[side]
            assert abs(x-12-shift*.001)<1e-9 and v==0
        assert s['accepted']==len(angles) and s['bands']==first['bands'] and len(s['bands'])<=1
        assert s['damage']==sum(h-l+1 for l,h in s['bands'])
    return [a,c,rev,len(group),sorted(set(angles)-COMMON),first['bands']]


def group(folder):
    routes=k.read(folder/'routes.json')
    deck=k.read(folder/'deck.json')
    corner=k.read(folder/'corner.json')
    access=k.read(folder/'access.json')
    dense=k.read(folder/'dense.json')
    lines=(folder/'reply.json').read_text().splitlines()
    header=json.loads(lines[0])
    rev=routes['revision']
    assert all(s['mapRevision']==rev for s in (deck,corner,access,dense,header))
    controls=dict(routes={k:r for k,r in routes.items() if k not in ('revision','mapSha256')},
                  visits=access['runs'],tracks=corner['tracks'],
                  positions=[[r['cyanA'],r['model'],r['tick'],r['c'],r['a']] for r in corner['checks']])
    def state(s):
        assert s['ca']==s['ac']
        assert (s['toCyan'],s['toAmber'])==(('c7','a4') if s['ca'] else (None,None))
        return int(s['ca'])
    group=dict(header=header,controlsSha256=signature(controls),map=routes['mapSha256'],
               deck=deck,dense=dense,corner=[state(s) for s in corner['checks']],
               rays=[pack(json.loads(line)) for line in lines[1:]])
    if header['extension']:
        group.update(mesh=k.read(folder/'mesh.json'),moving=k.read(folder/'moving.json'))
    return group,controls


# Tangents to the screen and board in the horizontal plane, in micrometres.
def envelope(a,c,rev,x,d):
    sx,sz=12+.001*(c if rev else a),(-25 if rev else 25)
    def cast(bx,bz):
        rx,rz=bx-sx,bz-sz
        return 1e6*(-2*sz*rx-(a-c if rev else c-a)*.001*rz)/math.hypot(rx,rz)
    box=[cast(12.122,-18.625),cast(12.122,-17.875)]
    if x:
        z=-17.875+min(0,d)*.0005
        box.extend(cast(12.122+.001*x,w) for w in (z,z+.001*d))
    return (max(box),min(cast(12.4,z) for z in (21.275,22.325))) if rev else (-450000,min(box))


def scan(group,x,d):
    grid={}
    walks=[{},{}]
    shots=0
    ties=0
    for a,c,rev,n,extra,bands in group['rays']:
        angles=sorted(COMMON.union(extra))
        assert all(abs(v)<450000 for v in angles)
        assert len(bands)<=1 and all(0<=lo<=hi<len(angles) for lo,hi in bands)
        sampled=[v for lo,hi in bands for v in angles[lo:hi+1]]
        shots+=n*len(angles)
        low,high=envelope(a,c,rev,x,d)
        # The game decides exact tangencies. Keep them in the tape but do not
        # require two floating point implementations to round to the same side.
        for boundary in (low,high):
            if abs(boundary)<450000:
                assert min(abs(v-boundary) for v in angles)<=.501
        mismatches=set(sampled)^{v for v in angles if low<v<high}
        assert all(min(abs(v-low),abs(v-high))<1e-5 for v in mismatches)
        ties+=len(mismatches)
        if n==8:
            assert (a,c,rev) not in grid
            grid[a,c,rev]=bool(sampled)
        else:
            assert n==1 and a==0 and c not in walks[rev]
            walks[rev][c]=sampled
    assert set(grid)==set(product(wm.GRID,range(-200,401,50),wm.FLAGS))
    def first(dictionary,condition):
        assert list(dictionary)==list(range(401))
        found=[i for i,v in dictionary.items() if condition(v)]
        if not found:
            return None
        assert found==list(range(found[0],401))
        return found[0]
    reply=first(walks[1],bool)
    centre=first(walks[0],lambda v:0 in v)
    assert centre==first(walks[1],lambda v:0 in v)
    assert first(walks[0],bool)==0
    edge=walks[1][reply]
    assert walks[1][reply-1]==[]
    assert all(not v or grid[a,c,False] for (a,c,r),v in grid.items() if r)
    both=sum(v for (a,c,r),v in grid.items() if r and c<=200)
    amber=sum(v for (a,c,r),v in grid.items() if not r and c<=200)
    beyond=sum(v for (a,c,r),v in grid.items() if r and c>200)
    return dict(twoWay=both,a6Only=amber-both,neither=81-amber,twoWayBeyond200=beyond,
                replyMm=reply,firstBandUm=[edge[0],edge[-1]],centreMm=centre,
                shots=shots,tangentDifferences=ties)


def shape(trial,x,d):
    assert trial['header']==dict(mapRevision=trial['deck']['mapRevision'],extension=x,depth=d)
    if not x:
        return
    mesh=trial['mesh']
    wing=mesh['block']
    assert mesh['map'][1]==trial['map']
    assert mesh['cover']==dict(x=9.875,z=-18.25,w=4.494,d=.75,h=1.85)
    edges=[12.022 if d>0 else 12.122,round(12.122+x*.001,6)]
    edge=-17.875+min(d,0)*.0005
    span=[round(edge,6),round(edge+d*.001,6)]
    corners={(a,b,c) for a,b,c in product(edges,(0,1.85),span)}
    assert corners=={tuple(round(n,6) for n in p) for p in mesh['geometry']['vertices']}
    assert {round(wing['x']+sign*wing['w']/2,6) for sign in (-1,1)}==set(edges)
    assert {round(wing['z']+sign*wing['d']/2,6) for sign in (-1,1)}==set(span)
    assert wing['h']==1.85 and wing['kind']=='furniture'


def comparison(blob):
    controls=blob['controls']
    digest=signature(controls)
    old=blob['trials'][0]
    original=old['deck']
    before=controls['routes']
    assert len(controls['tracks'])==32 and all(not r['contacts'] for r in controls['tracks'])
    assert {(v['team'],v['seat'],v['cyanA']) for v in controls['tracks']}==set(product(('cyan','amber'),range(1,9),wm.FLAGS))
    assert k.access(controls['visits'],controls['visits'])==[]
    s=original['summary']
    assert [s[key] for key in ('races','cyanFirstEntries','amberFirstEntries','tiedEntries')]==[128,62,66,0]
    positions=controls['positions']
    assert len(positions)==364 and {tuple(p[:3]) for p in positions}==set(product(wm.FLAGS,wm.ROSTERS,range(91)))
    rows=[]
    for trial,(x,d) in zip(blob['trials'],BOXES+SIDES,strict=True):
        assert trial['controlsSha256']==digest
        shape(trial,x,d)
        deck=trial['deck']
        assert deck['sides']==original['sides'] and deck['summary']==s
        assert deck['mapRevision']==trial['dense']['mapRevision']
        ca=[]
        for o,b in zip(original['legs'],deck['legs'],strict=True):
            assert o['cyanMark']==b['cyanMark'] and o['rounds']==b['rounds']==64
            assert all(o[key]==b[key] for key in ('cyanFirst','amberFirst','tied'))
            matrix=b['contactTicksByStartingSeat']
            assert len(matrix)==8 and all(len(r)==8 for r in matrix)
            assert all(n>=old for u,v in zip(o['contactTicksByStartingSeat'],matrix) for old,n in zip(u,v))
            ca.append([matrix[6][3],matrix[6][5]])
        assert ca[0]==ca[1]
        c7a4,c7a6=ca[0]
        assert trial['corner']==[int(p[2]>=c7a4) for p in positions]
        screened=0
        if x:
            m=trial['moving']
            assert m['serverSha256']==before['serverSha256'] and m['priorRevision']==original['mapRevision']
            assert m['revision']==deck['mapRevision'] and trial['mesh']['map'][0]==old['map']
            assert (m['samples'],m['exposed'],m['positionChanges'])==(92160,0,0)
            screened=m['screened']
        row=dict(kind='original' if not x else 'side' if d<0 else 'front',extensionMm=x,depthMm=abs(d),
                 denseHits=k.dense(trial['dense']),c7a4=c7a4,c7a6=c7a6,screened=screened,**scan(trial,x,d))
        rows.append(row)
    assert [v['twoWay'] for v in rows]==[26,0,26,26,25,24,15,6,0,26,26,26,25]
    assert [v['replyMm'] for v in rows]==[79,340,79,80,81,97,144,191,256,79,79,81,82]
    assert [v['denseHits'] for v in rows]==[2456,336,2440,2400,2392,2272,1896,1520,1008,2424,2408,2400,2392]
    assert rows[0]['firstBandUm']==[416246,418134] and rows[1]['firstBandUm']==[403158,403391]
    raw=blob['opening']
    assert raw['comparison']['passed'] and not raw['comparison']['newDamage']
    assert raw['before']['damage']==raw['after']['damage']
    for tag,target in [('before',old),('after',blob['trials'][-2])]:
        shots=raw[tag]
        assert shots['serverSha256']==before['serverSha256'] and shots['mapRevision']==target['deck']['mapRevision']
        assert shots['acceptedShots']==181376 and not any(f['interveningHits'] for f in shots['fixtures'])
        assert all(len(q['aimIndices'])==37 for q in shots['damage'] if q['pose']['shooter']=='a6')
    return dict(server=before['serverSha256'],mapRevision=original['mapRevision'],
        recommendation='Keep the original screen. The smaller returns offer little extra protection with the same response.',
        editions=len(rows),controlsSha256=digest,identicalTracks=32,identicalTrips=160,unchangedRaces=128,
        c7a4ShotsEach=728,openingShotsEach=181376,openingUnchanged=True,
        routes=k.route_summary(before,before),variants=rows)


def seal(work):
    trials=[]
    for x,d in BOXES+SIDES:
        root=work/'side' if d<0 else work
        result,controls=group(root/f'{x}-{d}')
        trials.append(result)
        if not x:
            base=controls
        assert controls==base
    data=dict(trials=trials,controls=base,opening=k.read(work/'lead/hits.json'))
    result=comparison(data)
    OUT.mkdir(exist_ok=True,parents=True)
    path=OUT/'trials.json.gz'
    path.write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),compresslevel=6,mtime=0))
    (OUT/'comparison.json').write_bytes((json.dumps(dict(result,sha256=k.digest(path)),indent=2)+'\n').encode())


def verify():
    path=OUT/'trials.json.gz'
    result=comparison(json.loads(gzip.decompress(path.read_bytes())))
    assert dict(result,sha256=k.digest(path))==k.read(OUT/'comparison.json')
    print('Verified 13 private fixtures, 128 deck races, 32 exact tracks and 160 identical arrivals per edition.')
    print('First reply with A6 fixed at +79 mm of C7 travel on the original and +340 mm with the shallow return.')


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
            p.error('Supply the publication and a separate scratch directory')
        pub,work=args.publication.resolve(),args.work.resolve()
        if work==pub or pub in work.parents or work in pub.parents:
            p.error('Choose an independent scratch directory')
        if args.action=='capture':
            build(pub,work)
            capture(pub,work)
            build(pub,work/'side')
            capture(pub,work/'side',SIDES)
            opening(pub,work)
        seal(work)
    verify()
