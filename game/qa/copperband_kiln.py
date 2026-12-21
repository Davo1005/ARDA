"""Private Kiln Arcade geometry study for Copperband."""
from pathlib import Path
import gzip
import json
import shutil
from argparse import ArgumentParser
import dewlace_kiln as k

OUT=k.OUT.parents[1]/'copperband/kiln'


def build(pub,work):
    old=work/'src/Copper.cs'
    if old.exists():
        assert old.read_text()==(k.QA/'copperband_kiln.cs').read_text()
        old.unlink()
    k.build(pub,work)
    shutil.copyfile(k.QA/'copperband_kiln.cs',work/'src/Copper.cs')
    driver=work/'src/Driver.cs'
    data=driver.read_text()
    anchor='if (args[3] is "routes" or "probe")'
    assert data.count(anchor)==1
    data=data.replace('Task Access(string pub, string output)','Task Access(string pub, string output, WorldDefinition? candidate=null)')
    data=data.replace('var w = Load(pub);\n        var mesh', 'var w = candidate??Load(pub);\n        var mesh')
    assert data.count('candidate??Load(pub)')==1
    driver.write_bytes(data.replace(anchor,'if(args[3]=="sweep"){await OpeningRaces.MeasureFold(before,output);return 0;}\n'+anchor).encode())
    k.check('dotnet','build',work/'Kiln.csproj','-c','Release','-v:q','-o',work/'run','-p:GameDir='+str(pub.resolve()))


def fold(x,d):
    return [round((x+12.022)/2,6),round(-17.875+d/2,6),round(x-12.022,6),d]


def shapes():
    return [[]]+[fold(x,d) for x in (12.422,12.349,12.350,12.351,12.382,12.383,12.384,12.385,12.39,12.41,12.475,12.49,12.55,12.62,12.74)
                 for d in (.28,.021,.055,.08,.115,.175,.22,.33,.4,.5,.68,.85,1.05,1.4)]


def sweep(pub,work):
    (work/'grid.json').write_text(json.dumps(geometries()))
    k.run(pub,work,'sweep')


def post(z):
    low=12+(25-z)*.122/42.875-.01
    high=12+(25-z)*.009+.012
    return [round((low+high)/2,6),z,round(high-low,6),.08]


def posts():
    return [[]]+[post(n/10) for n in [*range(-243,-187,2),*range(-67,213,4)] if abs(n)>6]


def long_wings():
    return [fold(x,d) for x in (12.339,12.345,12.349,12.35)
            for d in (3.8,3.9,4.0,4.1,4.2,4.3,4.4,4.5,4.6,4.7,4.8,5.1,5.4)]


def geometries():
    return shapes()+long_wings()+posts()[1:]


CASES=[(.227,.08),(.228,.08),(.229,.08),(.262,.08),(.263,.08),(.264,.08)]


def probes(pub,work):
    for n,(dx,d) in enumerate(CASES):
        trial=k.prepare(pub,work,dx,d,0,'lip')
        path=work/('limit-'+str(n))
        k.check('dotnet',work/'run/BotNavigationChecks.dll',pub,trial,path,'probe')
    k.prepare(pub,work,.227,.08,0,'lip')


def twin_posts():
    def shape(z):
        x=12+.008145*(25-z)-.001
        return [round(x+.03,6),z,.06,.08]
    return [[]]+[shape(18.7-i*.2) for i in range(72)]


def pair(work):
    q=work/'pair'
    q.mkdir(exist_ok=True)
    (q/'grid.json').write_text(json.dumps(twin_posts()))
    k.check('dotnet',work/'run/BotNavigationChecks.dll',work/'trial',work/'trial',q,'sweep')


def shots(blob):
    expected=k.read(k.BASE)['kiln']['circuits']['openingPairs']
    raw=blob['hits']
    assert raw['comparison']['passed'] and not raw['comparison']['newDamage']
    assert len(raw['aims'])==109
    results={}
    for label in ('before','after'):
        r=raw[label]
        assert r['acceptedShots']==181376 and len(r['damage'])==240
        assert all(f['interveningHits']==0 for f in r['fixtures'])
        matches={}
        for row in r['damage']:
            p=row['pose']
            key=p['shooter']+'>'+p['target']
            assert p['target']==row['victim']
            offsets={kind:[raw['aims'][i]['metres'] for i in row['aimIndices']
                           if raw['aims'][i]['sweep']==kind] for kind in ('legacy','chord')}
            if label=='after' and key=='a6>c7':
                assert offsets==dict(legacy=[-.432],chord=[-.44,-.43,-.42,-.41,-.44999])
            else:
                assert offsets==expected[key]
            matches.setdefault(key,set()).add((row['fixture'],*p.values()))
        assert set(matches)==set(expected) and all(len(v)==48 for v in matches.values())
        total={s['fixture']:s['damagingShots'] for s in r['fixtures']}
        results[label]=dict(damageByFixture=total,uniform=total['uniformWayfinder']+total['uniformFitter'])
    assert results['before']['uniform']==760 and results['after']['uniform']==512
    return dict(acceptedEach=181376,uniformEach=111616,aims=109,newDamage=0,interveningHits=0,**results)


def races(data):
    a,b=[data['deck-'+t] for t in ('before','after')]
    assert a['sides']==b['sides'] and a['summary']==b['summary']
    s=b['summary']
    assert (s['races'],s['cyanFirstEntries'],s['amberFirstEntries'],s['tiedEntries'])==(128,62,66,0)
    changes=[]
    for u,v in zip(a['legs'],b['legs'],strict=True):
        assert [key for key in u if u[key]!=v[key]]==['contactTicksByStartingSeat']
        assert u['rounds']==64
        for i,(c,d) in enumerate(zip(u['contactTicksByStartingSeat'],v['contactTicksByStartingSeat'],strict=True)):
            for j,(x,y) in enumerate(zip(c,d,strict=True)):
                if x!=y:
                    changes.append([u['cyanMark'],i+1,j+1,x,y])
    assert changes==[[mark,*row] for mark in ('A','B') for row in (
        [5,4,157,162],[5,6,155,158],[7,4,37,65],[7,6,15,20])]
    return dict(races=128,unchangedEntries=128,cyanFirst=62,amberFirst=66,
                laterContactsByMarkCyanAmberOldNew=changes)


def archive_sweep(folder):
    # Keep every native entry time, first shifted step and wall contact count.
    rows=[]
    for line in (folder/'sweep.jsonl').read_text().splitlines():
        r=json.loads(line)
        tracks=[[p[key] for key in ('seat','a','ticks','first','contacts')] for p in r['laps']]
        item=dict(box=r['bounds'],tracks=tracks)
        if r['bounds']==fold(12.422,.28):
            item['firstShift']=r['laps']
        rows.append(item)
    return rows


def check_sweep(blob):
    original=blob['deck-before']['sides']
    def target(seat,a):
        return original[(seat-1)//8]['seats'][(seat-1)%8]['mark'+('A' if a else 'B')+'DeckTicks']
    def check(rows,grid):
        assert [s['box'] for s in rows]==grid
        for r in rows:
            expected=[5,8] if len(r['tracks'])==4 else range(1,17)
            assert [(t[0],t[1]) for t in r['tracks']]==[(i,m) for i in expected for m in (True,False)]
        assert all(t==target(seat,a) and not first and not walls for seat,a,t,first,walls in rows[0]['tracks'])
    rows=blob['sweep']
    check(rows,geometries())
    check(blob['pair'],twin_posts())
    front=rows[1:len(shapes())]
    long=rows[len(shapes()):len(shapes())+len(long_wings())]
    assert len(front)==210 and len(long)==52
    exact=0
    for r in front:
        x,z,w,d=r['box']
        same=x+w/2<=12.3500001
        assert len(r['tracks'])==4
        for seat,a,tick,first,contacts in r['tracks']:
            assert not contacts
            if same:
                assert tick==target(seat,a) and first==0
            else:
                assert (tick,first)==((521,317) if seat==5 else (1150,737))
        exact+=same
    assert exact==28
    assert all(t==577 and not first if s==5 else t!=1085 for r in long for s,a,t,first,c in r['tracks'])
    def rejected(trials):
        different=[sum(t!=target(seat,a) for seat,a,t,first,c in r['tracks']) for r in trials]
        assert all(len(r['tracks'])==32 for r in trials) and min(different)>0
        return dict(shapes=len(trials),fewestChangedEntries=min(different))
    singles=rejected(rows[len(shapes())+len(long_wings()):])
    twins=rejected(blob['pair'][1:])
    return dict(folds=len(front),intactC5andC8=exact,changedC5andC8=len(front)-exact,
        firstChanges=rows[1]['firstShift'][::2],longFoldsLosingC8=len(long),
        singlePosts=singles,pairedPosts=twins)


def thresholds(blob):
    table=[]
    runs=blob['access-before']['runs']
    for (dx,d),r in zip(CASES,blob['limits'],strict=True):
        m=r['moving']
        assert m['revision']==r['dense-after']['mapRevision']==r['access-after']['mapRevision']
        assert m['priorRevision']==blob['before']['revision']
        assert m['samples']==92160 and m['exposed']==0 and not m['added']
        assert {(s['cyanAtA'],s['seat'],s['tick']) for s in m['shifted']}=={
            (mark,4,t) for mark in (True,False) for t in range(317,360) if dx>.228}
        changed=k.access(runs,r['access-after']['runs'])
        table.append(dict(tipM=round(12.122+dx,3),depthM=d,hits=k.dense(r['dense-after']),
            positions=m['positionChanges'],screened=m['screened'],changedVisits=len(changed),
            changedArrivalTicks=sum(v['deltaTicks']!=0 for v in changed)))
    assert [v['hits'] for v in table]==[336,328,312,8,0,0]
    assert [v['positions'] for v in table]==[0,0,86,86,86,86]
    assert [v['changedVisits'] for v in table]==[0,0,10,10,10,10]
    assert all(blob['limits'][0][f]==blob[f] for f in ('moving','access-after','dense-after'))
    return table


def compare(blob):
    before,after=blob['before'],blob['after']
    mesh=blob['mesh']
    assert mesh['map']==[before['mapSha256'],after['mapSha256']]
    assert mesh['cover']==dict(x=9.875,z=-18.25,w=4.494,d=.75,h=1.85)
    wing=mesh['block']
    assert wing==dict(id='kiln-screen-return',kind='furniture',x=12.1855,z=-17.835,w=.327,d=.08,h=1.85)
    g=mesh['geometry']
    assert g['instance']==dict(mesh='kiln-yard-paving',position=[0,0,0],scale=[1,1,1],rotationY=0)
    assert len(g['faces'])==6 and all(f['material']=='yardEdge' for f in g['faces'])
    assert {tuple(round(v,6) for v in p) for p in g['vertices']}=={
        (x,y,z) for x in (12.022,12.349) for y in (0,1.85) for z in (-17.875,-17.795)}
    for name in ('before','after'):
        rev=blob[name]['revision']
        assert all(blob[p+name]['mapRevision']==rev for p in ('access-','deck-','dense-'))
        assert blob['hits'][name]['mapRevision']==rev
        assert blob['hits'][name]['serverSha256']==before['serverSha256']
    assert k.access(blob['access-before']['runs'],blob['access-after']['runs'])==[]
    assert [k.dense(blob['dense-'+s]) for s in ('before','after')]==[2456,336]
    for t,limit in [('before',-143),('after',-408)]:
        assert blob['dense-'+t]['rows'][0]['damage']==list(range(-449,limit+1))
    assert blob['verdict']['issue'] is None
    m=blob['moving']
    assert (m['samples'],m['screened'],m['exposed'],m['positionChanges'])==(92160,164,0,0)
    assert m['serverSha256']==before['serverSha256']
    return dict(server=before['serverSha256'],revisions=[before['revision'],after['revision']],
         recommendation='Keep private. Partial closure with preserved deck clocks.',
         block=wing,scan=check_sweep(blob),thresholds=thresholds(blob),
         routes=k.route_summary(before,after),extraTrips=160,changedTrips=0,
         deck=races(blob),moving=dict(samples=92160,screened=164,newSight=0,changedPositions=0),
         shots=shots(blob),dense=dict(shotsEach=14416,before=2456,after=336,remainingMm=[-449,-408]))


def seal(pub,work):
    OUT.mkdir(exist_ok=True,parents=True)
    files='before after access-before access-after moving verdict hits dense-before dense-after deck-before deck-after'
    data={f:k.read(work/(f+'.json')) for f in files.split()}
    data['mesh']=k.measure_mesh(pub,work)
    data['limits']=[{f:k.read(work/('limit-'+str(i))/(f+'.json'))
                     for f in ('moving','access-after','dense-after')} for i in range(len(CASES))]
    for name,path in [('sweep',work),('pair',work/'pair')]:
        data[name]=archive_sweep(path)
    results=compare(data)
    file=OUT/'trials.json.gz'
    file.write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
    (OUT/'comparison.json').write_bytes((json.dumps(dict(results,sha256=k.digest(file)),indent=2)+'\n').encode())


def verify():
    file=OUT/'trials.json.gz'
    result=compare(json.loads(gzip.decompress(file.read_bytes())))
    assert dict(result,sha256=k.digest(file))==k.read(OUT/'comparison.json')
    print('Verified 429 private alternatives, 128 deck races, 160 extra trips and six dense thresholds.')
    print('All deck arrivals retained. 336 of 2,456 dense A6 hits remain. Keep private.')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('capture','seal','verify'))
    p.add_argument('publication',nargs='?',type=Path)
    p.add_argument('work',nargs='?',type=Path)
    args=p.parse_args()
    if not __debug__:
        p.error('Enable assertions')
    if args.action!='verify':
        if not args.publication or not args.work:
            p.error('Supply a publication and a separate scratch directory')
        pub,work=args.publication.resolve(),args.work.resolve()
        if work==pub or pub in work.parents or work in pub.parents:
            p.error('Use a separate scratch directory')
        if args.action=='capture':
            build(pub,work)
            sweep(pub,work)
            probes(pub,work)
            pair(work)
            for action in ('routes','race','damage'):
                k.run(pub,work,action)
        seal(pub,work)
    verify()
