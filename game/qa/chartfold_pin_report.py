"""Compare the two compact atlas runs and assemble a checked photo inventory."""
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
from PIL import Image
from chartfold_pin import (ROOT,SCRATCH,STAGES,SCREENS,BOUNDARY,manifest,slug,name,write,digest,same_camera)
from chartfold_pin_trip import CASES, MODES
from waystitch_story import read


def fits(box):
    return bool(box and box['edge']>=-.5 and box['fit'] and box['visible']==9)


def failures(row):
    probe=row['probe']
    errors=[]
    for k in ('pin','recent','statusBox','filter','atlas'):
        if not fits(probe[k]):
            errors.append(k)
    if not probe['readable']:
        errors.append('label')
    if not row['readable']:
        errors.append('clue')
    if row['hint'] is not True:
        errors.append('hint')
    if any(probe['overflow']):
        errors.append('overflow')
    if any(probe['scroll']):
        errors.append('scroll')
    for b in row['controls']['buttons']:
        if not b['hit'] or b['clipped']:
            errors.append(b['id'])
    return errors


def count(batch):
    probes=[r['probe'] for r in batch]
    return dict(total=len(batch),pinClipped=sum(not fits(p['pin']) for p in probes),
        pinCentreMissed=sum(not p['pin']['hit'] for p in probes),
        recentClipped=sum(not fits(p['recent']) for p in probes),
        statusClipped=sum(not fits(p['statusBox']) for p in probes),
        panelOverflow=sum(any(p['overflow']) for p in probes),
        maxOverflow=max(max(p['overflow']) for p in probes),
        missedHint=sum(r['hint'] is not True for r in batch),
        missedAction=sum(any(not b['hit'] or b['clipped'] for b in r['controls']['buttons']) for r in batch),
        allChecks=sum(not failures(r) for r in batch))


def portrait(r):
    p=r['probe']
    return dict(height=p['height'],pinEdge=p['pin']['edge'],pictureEdge=p['recent']['edge'],
                statusEdge=p['statusBox']['edge'],visible=p['pin']['visible'],frame=r['frame'])


def paired(folder,key):
    runs=[]
    for phase in STAGES:
        source=folder/phase
        data=read(source/(key+'.json'))
        parent=source/Path(key).parent
        for picture,sha in data['photos'].items():
            assert digest(parent/picture)==sha
        for card in data['cards'] if 'cards' in data else [data['card']]:
            assert card['exactFrame'] and digest(parent/card['file'])==card['sha256']
        runs.append(data)
    return runs


def compare(old,new,screens):
    assert len(old)==len(new)==len(screens)
    for a,b,size in zip(old,new,screens):
        assert a['size']==b['size']==list(size)
        assert same_camera(a['pose'],b['pose'])
        assert same_camera(new[0]['pose'],b['pose'])
        assert a['clue']==b['clue']
        for key in ('status','motif','label','art','count','pinned','button','filterName'):
            assert a['probe'][key]==b['probe'][key],(size,key,a['probe'][key],b['probe'][key])
        assert b['probe']['status']=='Postcard pinned.' and b['probe']['pin']['disabled']
        assert b['controls']['arrival']
        assert all(min(v['w'],v['h'])>=43.5 for v in b['controls']['buttons'])
        assert all(min(b['probe'][k]['size'])>=43.5 for k in ('atlas','filter','pin','recent'))


def arrivals(folder):
    pairs=[]
    closed={size:[] for size in SCREENS+BOUNDARY}
    batches={tag:{size:[] for size in SCREENS+BOUNDARY} for tag in STAGES}
    for item in manifest():
        for prefix,sizes in (('',SCREENS),('edges/',BOUNDARY)):
            a,b=paired(folder,prefix+item['slug'])
            assert a['name']==b['name']==item['name'] and a['origin']==b['origin']
            compare(a['rows'],b['rows'],sizes)
            assert same_camera(a['back'],b['back']) and b['back']['zoom']
            assert same_camera(b['rows'][0]['pose'],b['final']['pose'])
            assert b['final']['size']==list(SCREENS[0]) and b['final']['probe']['recent']['hit']
            assert not b['flagAfterReturn'] and b['departureClue']==b['returnClue'] and b['returnClue']
            assert len(b['closed'])==len(sizes)
            for idle,opened in zip(b['closed'],b['rows']):
                assert idle['size']==opened['size'] and same_camera(idle['pose'],opened['pose'])
                assert idle['controls']['arrival']
                closed[tuple(idle['size'])].append(idle)
            for tag,run in zip(STAGES,(a,b)):
                for r in run['rows']:
                    batches[tag][tuple(r['size'])].append(r)
            if not prefix:
                first=b['rows'][0]
                pairs.append(dict(name=item['name'],origin=b['origin'],label=first['probe']['label'],
                    revision=first['controls']['revision'],before=portrait(a['rows'][0]),after=portrait(first)))
    def idle_counts(batch):
        return dict(total=len(batch),overflow=sum(any(r['overflow']) for r in batch),
                    missedHint=sum(r['hint'] is not True for r in batch),
                    missedClue=sum(r['readable'] is not True for r in batch),
                    missedAction=sum(any(not b['hit'] or b['clipped'] for b in r['controls']['buttons']) for r in batch))
    viewports=[dict(size=list(size),closed=idle_counts(closed[size]),**{tag:count(batches[tag][size]) for tag in STAGES})
               for size in SCREENS+BOUNDARY]
    all_views={tag:count([r for rows in groups.values() for r in rows]) for tag,groups in batches.items()}
    all_views['closed']=idle_counts([r for group in closed.values() for r in group])
    return pairs,viewports,all_views


def journeys(folder):
    entries=[]
    summary={tag:[] for tag in STAGES}
    for sender,dest,angle in CASES:
        for mode in MODES:
            a,b=paired(folder,'trips/'+mode+'-'+slug(name(dest)))
            for tag,run in zip(STAGES,(a,b)):
                assert run['sender']==name(sender) and run['destination']==name(dest)
                assert run['renderer']==mode and run['angle']==angle
                assert run['turn']<0 and run['retained']['done']['count']==1
                assert run['replacement']['done']['count']==2 and not run['errors']
                assert run['exitFocus']=='inspect-lobby'
                assert same_camera(run['rows'][0]['pose'],run['rows'][-1]['pose'])
                summary[tag].extend(run['samples'])
            compare(a['samples'],b['samples'],SCREENS)
            assert a['filters'].keys()==b['filters'].keys()
            for f,info in b['filters'].items():
                old=a['filters'][f]
                assert info['list']==old['list']
                assert max(info['overflow'])<=max(old['overflow'])
            assert b['rows'][0]['clue']==b['rows'][-1]['clue']
            assert b['rows'][-1]['readable']
            for phase in ('retained','replacement'):
                assert b[phase]['ready']['scroll']==[0,0]
                assert fits(b[phase]['initial']['pin'])
                assert fits(b[phase]['done']['statusBox'])
            entries.append(dict(sender=name(sender),destination=name(dest),angle=angle,renderer=mode,
                                turn=round(b['turn'],4),returnClue=b['rows'][-1]['clue'],
                                retained=portrait(b['samples'][0]),filterCount=len(b['filters'])))
    return entries,{tag:count(rows) for tag,rows in summary.items()}


def pictures():
    for tag in STAGES:
        for item in manifest():
            yield tag,item['slug']+'.jpg',item[tag],(320,568)
        for k in ('switchyard','kiln-arcade','cloudbell-conservatory','breakwater'):
            yield tag,k+'-rotated.jpg',f'trips/{tag}-{k}-rotated.jpg',(568,320)
        for phase in ('320','568','new'):
            size=(568,320) if phase=='568' else (320,568)
            yield tag,'trips/webgl-reedline-conservatory-'+phase+'.jpg',f'trips/{tag}-reedline-{phase}.jpg',size


def seal(folder):
    pairs,viewports,totals=arrivals(folder)
    trips,more=journeys(folder)
    report=dict(pairs=pairs,viewports=viewports,totals=totals,trips=trips,extra=more,photos={})
    (ROOT/'trips').mkdir(exist_ok=True,parents=True)
    for tag,source,name,size in pictures():
        path=folder/tag/source
        with Image.open(path) as image:
            assert image.size==size
        copyfile(path,ROOT/name)
        report['photos'][name]=digest(path)
    write(ROOT/'manifest.json',manifest())
    write(ROOT/'measurements.json',report)


def verify():
    data=read(ROOT/'measurements.json')
    assert read(ROOT/'manifest.json')==manifest()
    assert len(data['pairs'])==24 and len(data['viewports'])==14 and len(data['trips'])==8
    for pair,item in zip(data['pairs'],manifest()):
        assert pair['name']==item['name'] and pair['before']['pinEdge']<0
        assert pair['after']['pinEdge']>=-.5
    for category,n in (('totals',336),('extra',64)):
        assert data[category]['before']['total']==data[category]['after']['total']==n
        assert data[category]['after']['allChecks']==n
    assert data['totals']['closed']==dict(total=336,overflow=0,missedHint=0,missedClue=0,missedAction=0)
    assert len(data['photos'])==len(list(pictures()))
    for _,_,name,size in pictures():
        assert digest(ROOT/name)==data['photos'][name]
        with Image.open(ROOT/name) as image:
            assert image.size==size
    print(data['totals'],data['extra'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('seal','verify'))
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    if args.action=='seal':
        seal(args.folder)
    verify()
