"""Compare Storyglass with Gatefold and verify the published touch album."""
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
from PIL import Image

from bridgeview_touch_report import load
from gatefold_touch_report import faults,postcard_faults,score
from storyglass_touch import (ROOT,SCRATCH,WIDE,PORTS,INSETS,STAGES,SECTORS,
                              manifest,same_camera,slug,write)
from storyglass_touch_actions import CASES,SIZES
from waystitch_story import read,digest

TURNS={'Salt Archive','Reedline Conservatory'}
PRESERVED={('Breakwater','story-1'),('Glaze Circuit','story-1'),('Glaze Circuit','story-2'),
           ('Saffron Tideworks','thread-1'),('Saffron Tideworks','thread-2')}


def pair(folder,base,mode):
    a,b=(load(folder,base,mode,s) for s in STAGES)
    assert a['name']==b['name'] and a['revision']==b['revision']
    assert len(a['rows'])==len(b['rows'])
    for x,y in zip(a['rows'],b['rows']):
        for k in ('step','size','clue','choices','filter','list'):
            assert x[k]==y[k],(base,k,x[k],y[k])
        assert [z[0] for z in x['buttons']]==[z[0] for z in y['buttons']]
        entrance=y['step'].endswith(('entry','return'))
        turned=entrance and a['name'] in TURNS
        assert same_camera(x['pose'],y['pose'])!=turned
        if turned:
            assert dict(x['pose'],yaw=y['pose']['yaw'])==y['pose']
        if not entrance:
            assert y['readable'] and y['clue']
        for k in ('tapMiss','outside'):
            y[k]=[v for v in y[k] if v is not None] # Pinned collection rows scroll independently.
        assert not faults(y),(base,y['step'],y['size'],faults(y))
    return a,b


def compare(folder):
    sectors=[]
    journal={s:[] for s in STAGES}
    starts={s:[] for s in STAGES}
    preserved=[]
    for item in manifest():
        name,base=item['name'],item['slug']
        a,b=pair(folder,base,'webgl')
        assert a['branches']==b['branches'] and b['name']==name
        views=[]
        for side,run in zip(STAGES,(a,b)):
            journal[side].extend(r for r in run['rows'] if r['filter'])
            starts[side].extend(r for r in run['rows'] if r['step'].endswith('-start'))
        for branch in a['branches']:
            for i in (1,2):
                stage=branch+'-'+str(i)
                view=dict(stage=stage)
                for side,run in zip(STAGES,(a,b)):
                    subset=[r for r in run['rows'] if r['step'].startswith(stage+'-')]
                    first,restored=subset[0],subset[-1]
                    assert same_camera(first['pose'],restored['pose'])
                    assert first['frame']==restored['frame'],(name,stage,first['frame'],restored['frame'])
                    if side=='before' and not faults(first):
                        preserved.append([name,stage])
                    for zoom in (False,True):
                        group=[r for r in subset if r['filter'] and r['pose']['zoom']==zoom]
                        assert [r['size'] for r in group]==[list(size) for size in PORTS]+[list(s) for s,_ in INSETS]
                        assert all(same_camera(group[0]['pose'],r['pose']) for r in group)
                    view[side]=dict(closed=first['frame'],opened=subset[1]['frame'])
                if (name,stage) in PRESERVED:
                    assert view['after']['closed'][1]>=view['before']['closed'][1]
                assert view['after']['opened'][1]>=view['before']['opened'][1]
                views.append(dict(view,clue=first['clue'],zoom=first['pose']['zoom']))
        sectors.append(dict(name=name,branches=b['branches'],revision=b['revision'],views=views))
    assert set(map(tuple,preserved))==PRESERVED
    sizes=[]
    for size,insets in [*((s,None) for s in PORTS),*INSETS]:
        groups={side:score([r for r in items if r['size']==list(size) and
                r['step'].endswith('-safe')==bool(insets)]) for side,items in journal.items()}
        sizes.append(dict(size=list(size),insets=insets,**groups))
    return dict(sectors=sectors,starts={s:score(rows)for s,rows in starts.items()},
                journal={s:score(rows)for s,rows in journal.items()},viewports=sizes,preserved=preserved)


def actions(folder):
    visits=[]
    series={side:[] for side in STAGES}
    for key,branch in CASES.items():
        base=slug(SECTORS[key]['name'])
        a,b=pair(folder,base,'actions')
        assert len(a['visits'])==len(b['visits'])==len(a['cards'])==len(b['cards'])==2
        for i,(u,v) in enumerate(zip(a['visits'],b['visits'])):
            assert u['leg']==v['leg']==branch+'-'+str(i+1) and not any(v['reset'])
            assert v['initial']['pin']['visible']==9 and not any(v['ready']['scroll'])
            assert a['cards'][i]['caption']==b['cards'][i]['caption']
            for side,visit in zip(STAGES,(u,v)):
                assert [s['size'] for s in visit['checks']]==[list(s) for s in SIZES]
                series[side].extend(visit['checks'])
            for check in v['checks']:
                assert not postcard_faults(check),(base,v['leg'],check['size'],postcard_faults(check))
            visits.append(dict(name=b['name'],stage=v['leg'],download=b['cards'][i]['sha256'],
                oldPin=u['initial']['pin']['edge'],newPin=v['initial']['pin']['edge'],
                oldTextAt320=u['checks'][1]['text'],newTextAt320=v['checks'][1]['text']))
    summary={s:{'total':len(items),'pass':sum(not postcard_faults(i) for i in items),
                'minimumTextEdge':min(i['text'] for i in items),
                'minimumPinEdge':min(i['pin']['edge'] for i in items)} for s,items in series.items()}
    return dict(visits=visits,summary=summary)


def pictures():
    for side in STAGES:
        for item in manifest():
            yield side,'webgl',item['slug']+'.jpg',item[side],WIDE
        for mode,key,size in (
            ('webgl','opal-viaduct-hall-2-2x-320',(320,568)),
            ('webgl','cloudbell-conservatory-thread-1-2x-568-safe',WIDE),
            ('webgl','saffron-tideworks-thread-2-2x-568',WIDE),
            ('webgl','glaze-circuit-story-2-2x-568',WIDE),
            ('actions','opal-viaduct-hall-1-568',WIDE),
            ('actions','cloudbell-conservatory-thread-1-320',(320,568))):
            yield side,mode,key+'.jpg',f'examples/{side}-{key}.jpg',size
    for i in (1,2):
        picture=f'saffron-tideworks-thread-{i}-320.jpg'
        yield 'after','actions',picture,'examples/after-'+picture,(320,568)


def seal(folder):
    summary=compare(folder)
    summary.update(postcards=actions(folder),photos={})
    (ROOT/'examples').mkdir(exist_ok=True,parents=True)
    for side,mode,source,target,size in pictures():
        path=folder/side/mode/source
        with Image.open(path) as img:
            assert img.size==size
        copyfile(path,ROOT/target)
        summary['photos'][target]=digest(path)
    write(ROOT/'manifest.json',manifest())
    write(ROOT/'measurements.json',summary)


def verify():
    report=read(ROOT/'measurements.json')
    assert read(ROOT/'manifest.json')==manifest()
    assert len(report['sectors'])==24 and sum(len(x['branches']) for x in report['sectors'])==35
    assert sum(len(x['views'])for x in report['sectors'])==70
    assert set(map(tuple,report['preserved']))==PRESERVED
    for key,n in [('starts',70),('journal',1400)]:
        group=report[key]
        assert group['before']['total']==group['after']['total']==group['after']['pass']==n
        assert group['after']['minimumTarget']>=44 and not group['after']['faults']
    assert len(report['viewports'])==len(PORTS)+len(INSETS)
    for row in report['viewports']:
        assert row['after']['pass']==row['before']['total']==row['after']['total']==140
    pins=report['postcards']
    assert len(pins['visits'])==12 and pins['summary']['after']['pass']==36
    assert all(r['newTextAt320']>=0 and r['newPin']>=0 for r in pins['visits'])
    assert len(report['photos'])==len(list(pictures()))
    for _,_,_,key,size in pictures():
        assert digest(ROOT/key)==report['photos'][key]
        with Image.open(ROOT/key) as img:
            assert img.size==size
    print('Verified',len(report['photos']),'pictures',report['journal'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('seal','verify'))
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    if args.action=='seal':
        seal(args.folder)
    verify()
