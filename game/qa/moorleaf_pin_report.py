"""Check raw touch runs and preserve the first selected postcard for each sector."""
import argparse
from pathlib import Path
from shutil import copyfile

from PIL import Image, ImageChops
from waystitch_story import read
from towline_touch import SIZES
from moorleaf_pin import ROOT, SCRATCH, STAGES, digest, manifest, write

MODES=('webgl','canvas')
EXTRA=('landscape','new-upload','replacement','list','preview')


def same_camera(a,b):
    return dict(a,yaw=b['yaw'])==b and abs(a['yaw']-b['yaw'])<1e-10


def pair(folder,key,rows,cards):
    left,right=(read(folder/stage/(key+'.json')) for stage in STAGES)
    assert left['name']==right['name'] and left['revision']==right['revision']
    for stage,run in zip(STAGES,(left,right)):
        assert run['exitFocus']=='inspect-lobby' and not run['errors']
        assert len(run['rows'])==rows and len(run['cards'])==cards
        source=folder/stage/Path(key).parent
        for image,check in run['photos'].items():
            assert digest(source/image)==check
        for card in run['cards']:
            assert card['exactFrame'] and digest(source/card['file'])==card['sha256']
    for a,b in zip(left['rows'],right['rows']):
        assert same_camera(a['pose'],b['pose']),(key,a['step'],a['pose'],b['pose'])
        for field in ('step','renderer','size','choices','clue','hint','readable','filter'):
            assert a[field]==b[field],(key,a['step'],field,a[field],b[field])
        assert b['hint'] is True and b['readable'] is not False and not any(b['overflow'])
    for a,b in zip(left['cards'],right['cards']):
        assert a['caption']==b['caption'] and a['pose'][:3]==b['pose'][:3]
        assert abs(a['pose'][3]-b['pose'][3])<1e-10
    return left,right


def visible(state,context):
    assert state['scroll']==[0,0] and not any(state['overflow']),(context,state['scroll'],state['overflow'])
    assert state['filterName']=='postcard' and state['readable'],(context,state['label'])
    for k in ('pin','recent','filter','atlas'):
        b=state[k]
        assert b['hit'] and b['visible']==9 and b['fit'] and b['edge']>=-.5,(context,k,b)
        assert min(b['size'])>=44,(context,k,b['size'])


def design(data):
    assert data['motif'] and len(data['layers'])==len(data['art'])==2
    for layer in data['layers']:
        x,y,u,v=layer['box']
        assert 0<=x<u<=32 and 0<=y<v<=32 and layer['length']>0
    return dict(motif=data['motif'],art=data['art'],ink=data['layers'][1]['color'])


def pinned(initial,done,label):
    assert initial['label']==done['label']==label
    assert initial['button']=='Pin postcard' and not initial['pin']['disabled']
    assert done['button']=='Pinned' and done['pin']['disabled']
    assert done['count']==1 and done['status']=='Postcard pinned.'
    assert done['pinned']==[dict(label=label,art=initial['art'])]
    assert design(initial)==design(done)


def sector(folder,item):
    base=item['slug']
    before,after=pair(folder,base,8,2)
    assert before['name']==item['name']
    assert before['rows'][1]['pose']['zoom']!=before['rows'][4]['pose']['zoom']
    for a,b in zip(before['rows'],after['rows']):
        assert a['frame']==b['frame']
    zoomChecks=[]
    for i,angle in enumerate(('standard','alternate')):
        old,new=pair(folder,'reach/'+base+'-'+angle,2,1)
        pose=after['rows'][1+i*3]['pose']
        assert same_camera(new['rows'][0]['pose'],pose)
        label=item['name']+' · '+new['cards'][0]['caption']
        assert not old['initial']['pin']['hit'] and old['initial']['recent']['hit']
        assert not old['pinned']
        assert new['pinned']
        sample=after['pins'][i]
        status=new['pinned']['done']['statusBox']
        assert status['visible']==9 and status['edge']>=-.5 and status['fit'],(base,status)
        for check in (new['initial'],new['returned'],sample['initial'],sample['ready']):
            visible(check,(base,angle))
        for result in (sample,new['pinned']):
            assert result['initial']['scroll']==result['ready']['scroll']==[0,0]
            pinned(result['initial'],result['done'],label)
        assert design(new['initial'])==design(after['pins'][0]['initial'])
        zoomChecks.append(dict(zoom=2 if pose['zoom'] else 1,oldEdge=old['initial']['pin']['edge'],
                        newEdge=new['initial']['pin']['edge'],recentEdge=new['initial']['recent']['edge'],
                        statusEdge=status['edge'],png=new['cards'][0]['sha256']))
    initial=after['pins'][0]['initial']
    return dict(name=item['name'],revision=after['revision'],label=initial['label'],**design(initial),
                oldScroll=before['pins'][0]['ready']['scroll'][1],newScroll=initial['scroll'][1],
                pinSize=initial['pin']['size'],zooms=zoomChecks)


def trips(folder,pairs):
    labels={item['name']:item for item in pairs}
    summary=[]
    for w,h in SIZES:
        fields=None
        for mode in MODES:
            key=f'trip/{mode}-{w}'
            left,right=pair(folder,key,15,3)
            assert left['filters']==right['filters']==dict(all=11,walks=22,landmarks=24,remaining=11,album=0,postcard=0)
            old,current=left['snaps'],right['snaps']
            for phase in ('first','landscape','upright','new-upload','replacement'):
                visible(current[phase],(key,phase))
            assert all(a['sha256']==b['sha256'] for a,b in zip(left['cards'],right['cards']))
            by_step={screen['step']:screen for screen in right['rows']}
            assert by_step['wider']['pose']==by_step['back']['pose']
            assert current['empty']['count']==0 and current['list']['count']==3
            assert current['arrived']['pin']['disabled'] and current['arrived']['recent']['hit']
            for target in ('label','art'):
                a=labels['Breakwater'][target]
                b=labels['Switchyard'][target]
                assert current['arrived'][target]==a and current['replacement'][target]==b
                assert [x[target] for x in current['list']['pinned']]==[b,a,a]
            selected={phase:dict(before=old[phase]['pin']['edge'],after=current[phase]['pin']['edge'],
                          oldScroll=old[phase]['scroll'][1],newScroll=current[phase]['scroll'][1])
                      for phase in ('first','landscape','new-upload','arrived','replacement')}
            if fields is None:
                fields=selected
            else:
                assert fields==selected
        summary.append(dict(size=[w,h],views=fields))
    return summary


def pictures():
    yield 'after','trip/webgl-320-arrived.jpg','trip/after-arrived.jpg',(320,568)
    for side in STAGES:
        for item in manifest():
            yield side,item['slug']+'.jpg',item[side],(320,568)
        for key in EXTRA:
            size=(568,320) if key=='landscape' else (320,568)
            yield side,'trip/webgl-320-'+key+'.jpg',f'trip/{side}-{key}.jpg',size


def source_variations(folder):
    # Independent captures can differ at the same camera. Always require a
    # redownload to have the exact bytes of the card that was actually saved.
    changes=[]
    keys=[item['slug'] for item in manifest()]
    paths=keys+[f'reach/{key}-{z}' for key in keys for z in ('standard','alternate')]
    paths.extend(f'trip/{mode}-{w}' for mode in MODES for w,h in SIZES)
    for key in paths:
        left,right=(read(folder/tag/(key+'.json')) for tag in STAGES)
        for a,b in zip(left['cards'],right['cards']):
            if a['sha256']==b['sha256']:
                continue
            source=Path(key).parent/a['file']
            with Image.open(folder/'before'/source) as x, Image.open(folder/'after'/source) as y:
                assert x.size==y.size
                diff=ImageChops.difference(x.convert('RGB'),y.convert('RGB'))
            r,g,b=diff.split()
            mask=ImageChops.lighter(r,ImageChops.lighter(g,b))
            counts=mask.histogram()
            changes.append(dict(file=source.as_posix(),changed=sum(counts[1:]),bounds=mask.getbbox()))
    return changes


def seal(folder):
    pairs=[sector(folder,item) for item in manifest()]
    assert len(set(row['motif'] for row in pairs))==24
    assert len(set(tuple(row['art']) for row in pairs))==24
    profiles=trips(folder,pairs)
    counts={}
    for side in STAGES:
        reach=[read(folder/side/'reach'/(row['slug']+'-'+v+'.json')) for row in manifest()
               for v in ('standard','alternate')]
        stored=sum(bool(session['pinned']) for session in reach)
        reopened=sum(session['initial']['recent']['hit'] for session in reach)
        counts[side]=dict(sources=2*24+len(reach)+3*6,pins=2*24+stored+3*6,
                          exports=2*24+stored+reopened+7*6,
                          direct=sum(session['initial']['pin']['hit'] for session in reach),
                          fullyVisible=sum(session['initial']['recent']['edge']>=-.5 for session in reach))
    data=dict(counts=counts,pairs=pairs,trips=profiles,sourceVariations=source_variations(folder),photos={})
    (ROOT/'trip').mkdir(exist_ok=True,parents=True)
    for side,src,name,size in pictures():
        source=folder/side/src
        with Image.open(source) as image:
            assert image.size==size
        copyfile(source,ROOT/name)
        data['photos'][name]=digest(source)
    write(ROOT/'manifest.json',manifest())
    write(ROOT/'measurements.json',data)


def verify():
    data=read(ROOT/'measurements.json')
    assert read(ROOT/'manifest.json')==manifest()
    assert len(data['pairs'])==24 and len(data['trips'])==3
    assert len(set(tuple(row['art']) for row in data['pairs']))==24
    for item,row in zip(manifest(),data['pairs']):
        assert item['name']==row['name'] and row['label'].startswith(row['name']+' · ')
        assert min(row['pinSize'])>=44 and row['oldScroll']>0 and row['newScroll']==0
        assert sorted(x['zoom'] for x in row['zooms'])==[1,2]
        for check in row['zooms']:
            assert check['oldEdge']<0 and min(check[k] for k in ('newEdge','recentEdge','statusEdge'))>=-.5
    assert data['counts']['before']==dict(sources=114,pins=66,exports=138,direct=0,fullyVisible=0)
    assert data['counts']['after']==dict(sources=114,pins=114,exports=186,direct=48,fullyVisible=48)
    assert len(data['photos'])==len(list(pictures()))
    for _,_,name,size in pictures():
        assert digest(ROOT/name)==data['photos'][name]
        with Image.open(ROOT/name) as image:
            assert image.size==size
    print('Verified',data['counts'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('seal','verify'))
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    if args.action=='seal':
        seal(args.folder)
    verify()
