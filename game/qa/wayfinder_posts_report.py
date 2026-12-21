"""Compare paired touch checks and verify the Wayfinder album without a browser."""
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile

from PIL import Image
from bridgeview_touch_report import check,load,score
from wayfinder_posts import (ROOT,SCRATCH,STAGES,SECTORS,EXAMPLES,SIZES,gallery,manifest,
                             same_camera,slug,write)
from wayfinder_posts_actions import CASES,MODES
from wayfinder_posts_edges import CASES as EDGE_CASES,PORTS
from waystitch_story import digest,read

LEGS=('near','far')
STOPS=(*LEGS,'crew','machine')


def match(folder,base,mode):
    a,b=(load(folder,base,mode,side) for side in STAGES)
    assert a['name']==b['name'] and a['revision']==b['revision']
    assert a['renderer']==b['renderer']==mode
    assert a['order']==b['order'] and sorted(b['order'])==['crew','machine']
    assert len(a['rows'])==len(b['rows'])==97
    for old,new in zip(a['rows'],b['rows']):
        for k in ('step','size','filter','clue','reverse','choices'):
            assert old[k]==new[k],(base,k,old[k],new[k])
        assert [x[0] for x in old['buttons']]==[x[0] for x in new['buttons']]
        assert same_camera(old['pose'],new['pose'])
        if new['step'] not in ('entrance','end'):
            assert not any(check(new).values()),(base,new['step'],new['size'],check(new))
    assert [c['caption'] for c in a['cards']]==[c['caption'] for c in b['cards']]
    for run in (a,b):
        assert len(run['cards'])==8
        for leg in STOPS:
            for suffix in ('closed','open'):
                regs=[r for r in run['rows'] if r['step']==leg+'-'+suffix]
                assert [r['size'] for r in regs]==[list(size) for size in SIZES]
            for level,suffix in enumerate(('closed','rotatedZoom'),start=1):
                card=next(c for c in run['cards'] if c['file']==f'{base}-{leg}-{level}.png')
                row=next(r for r in run['rows'] if r['step']==leg+'-'+suffix)
                assert row['frame']==card['frame'] and row['pose']['zoom']==(level==2)
                assert all(abs(x-row['pose'][k])<1e-8 for k,x in zip(('x','y','z','yaw'),card['pose']))
    return a,b


def compare(folder):
    groups={mode:{s:[] for s in STAGES} for mode in (*MODES,'followups')}
    pairs=[]
    for item in manifest():
        base=item['slug']
        for mode in MODES:
            if mode=='canvas' and base not in EXAMPLES:
                continue
            a,b=match(folder,base,mode)
            stops={}
            for side,run in zip(STAGES,(a,b)):
                for row in run['rows']:
                    step=row['step']
                    if step in ('entrance','end'):
                        continue
                    group=mode if step.endswith(('-open','-closed')) else 'followups'
                    groups[group][side].append(row)
                    if step.endswith('-closed') and row['size']==[568,320]:
                        stops.setdefault(step.split('-')[0],{})[side]=row['frame']
            if mode=='webgl':
                pairs.append(dict(name=item['name'],revision=b['revision'],order=b['order'],frames=stops))
    scores={k:{s:score(items) for s,items in sides.items()} for k,sides in groups.items()}
    viewports=[]
    for size in SIZES:
        for state in ('closed','open'):
            compare={s:score([r for r in items if r['size']==list(size) and r['step'].endswith('-'+state)])
                     for s,items in groups['webgl'].items()}
            viewports.append(dict(size=list(size),journal=state,**compare))
    return dict(scores=scores,pairs=pairs,viewports=viewports)


def actions(folder):
    data=[]
    for mode in MODES:
        for key in CASES:
            base=mode+'-'+slug(SECTORS[key]['name'])
            a,b=(load(folder,base,'actions',s) for s in STAGES)
            assert a['name']==b['name'] and a['revision']==b['revision']
            assert len(a['targets'])==len(b['targets'])==15
            assert len(a['cards'])==len(b['cards'])==2
            assert all(t['hit'] and not t['offset'] and min(t['h'],t['w'])>=44 for t in b['targets'])
            visits=[]
            for i,leg in enumerate(LEGS):
                v,w=a['visits'][i],b['visits'][i]
                assert v['leg']==w['leg']==leg
                assert len(w['filters'])==6 and w['offsets'][-1]==0
                assert all(t['list']==v['filters'][k]['list'] for k,t in w['filters'].items())
                assert all(not any(t['overflow']) and t['hint'] for t in w['filters'].values())
                assert w['trip']['distance']>0 and w['trip']['direct'] and w['trip']['stopped']
                assert w['pin']['ready']['scroll']==[0,0]
                for orientation in ('landscape','portrait'):
                    assert w[orientation]['readable'] and w[orientation]['scroll']==[0,0]
                    for control in ('pin','recent','filter','atlas'):
                        confirm(w[orientation][control])
                status=w['pin']['done']['statusBox']
                confirm(status,False)
                visits.append(dict(leg=leg,oldOffsets=v['offsets'],newOffsets=w['offsets'],
                    oldDirect=v['trip']['direct'],distance=w['trip']['distance'],
                    sha256=b['cards'][i]['sha256'],pinEdge=w['landscape']['pin']['edge'],
                    statusEdge=status['edge']))
            data.append(dict(name=b['name'],mode=mode,taps=len(b['targets']),
                oldMisses=[r['id'] for r in a['targets'] if not r['hit']],
                newMisses=[r['id'] for r in b['targets'] if not r['hit']],visits=visits))
    return data


def confirm(box,button=True):
    assert box['visible']==9 and box['edge']>=-.5 and box['fit'],box
    if button:
        assert min(box['size'])>=43.5,box


def edges(folder):
    levels={s:[] for s in PORTS}
    for key in EDGE_CASES:
        run=load(folder,slug(SECTORS[key]['name']),'edges','after')
        assert len(run['rows'])==len(run['controls'])==len(PORTS)*2
        assert len(run['scrolls'])==2 and all(a==b==47 for a,b in run['scrolls']),run['scrolls']
        for size,leg,flags,controls,readable in run['issues']:
            assert run['name']=='Frostwheel' and size==[512,320] and not flags and controls==['statusBox'] and readable
        for row,status in zip(run['rows'],run['controls']):
            assert status['readable'] and status['scroll']==[0,0]
            for c in ('pin','recent','filter','atlas','statusBox'):
                if c=='statusBox' and run['name']=='Frostwheel' and row['size']==[512,320]:
                    assert status[c]['visible']==9 and status[c]['edge']>=-1 and status[c]['fit']
                    assert status['statusTextEdge']>=-1
                else:
                    confirm(status[c],c!='statusBox')
                    if c=='statusBox':
                        assert status['statusTextEdge']>=-.5,(key,row['size'],status['statusTextEdge'])
            levels[tuple(row['size'])].append((row,status))
    return [dict(size=list(s),total=len(items),minFrame=min(r['frame'][1] for r,v in items),
                 minStatusEdge=min(v['statusBox']['edge'] for r,v in items),
                 minTextEdge=min(v['statusTextEdge'] for r,v in items),
                 statusOverhangs=sum(v['statusBox']['edge']<-.5 for r,v in items),
                 minPinEdge=min(v['pin']['edge'] for r,v in items))
            for s,items in levels.items()]


def pictures():
    for side in STAGES:
        for item in gallery():
            for leg in LEGS:
                yield side,'webgl',item['slug']+'-'+leg+'.jpg',item[leg][side],(568,320)
        for mode,key in [('webgl','opal-viaduct-far-open-320'),('webgl','frostwheel-crew-open-568'),
                         ('canvas','cloudbell-conservatory-machine-closed-568'),('actions','webgl-breakwater-near-wide')]:
            size=(320,568) if key.endswith('320') else (568,320)
            yield side,mode,key+'.jpg',f'examples/{side}-{key}.jpg',size
    yield 'after','edges','frostwheel-far-512-miss.jpg','examples/pinned-frostwheel-far-512.jpg',(512,320)
    for w,h in [(320,568),(568,320)]:
        key=f'opal-viaduct-far-{w}.jpg'
        yield 'after','edges',key,'examples/pinned-'+key,(w,h)


def seal(folder):
    data=compare(folder)
    data.update(actions=actions(folder),edges=edges(folder),photos={},preservedScroll=[47,47])
    for leg in LEGS:
        (ROOT/leg).mkdir(exist_ok=True,parents=True)
        write(ROOT/leg/'manifest.json',manifest())
    (ROOT/'examples').mkdir(exist_ok=True)
    for side,mode,source,target,size in pictures():
        path=folder/side/mode/source
        with Image.open(path) as img:
            assert img.size==size
        copyfile(path,ROOT/target)
        data['photos'][target]=digest(path)
    write(ROOT/'manifest.json',gallery())
    write(ROOT/'measurements.json',data)


def verify():
    data=read(ROOT/'measurements.json')
    assert read(ROOT/'manifest.json')==gallery()
    assert len(data['pairs'])==24 and len(data['viewports'])==20
    for leg in LEGS:
        assert read(ROOT/leg/'manifest.json')==manifest()
    for item,pair in zip(gallery(),data['pairs']):
        assert item['name']==pair['name'] and sorted(pair['order'])==['crew','machine']
        for leg in STOPS:
            assert pair['frames'][leg]['after'][1]>pair['frames'][leg]['before'][1]
    for mode,n in [('webgl',1920),('canvas',400),('followups',435)]:
        group=data['scores'][mode]
        assert group['before']['total']==group['after']['total']==group['after']['pass']==n
        assert group['after']['minimumTarget']>=44
    assert len(data['actions'])==6 and sum(x['taps'] for x in data['actions'])==90
    assert all(not x['newMisses'] and all(not v['newOffsets'][-1] for v in x['visits']) for x in data['actions'])
    assert len(data['edges'])==len(PORTS) and all(x['total']==12 for x in data['edges'])
    assert len(data['photos'])==len(list(pictures()))
    for _,_,_,target,size in pictures():
        assert data['photos'][target]==digest(ROOT/target)
        with Image.open(ROOT/target) as img:
            assert img.size==size
    print('Verified',len(data['photos']),'images',data['scores']['webgl'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('seal','verify'))
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    if args.action=='seal':
        seal(args.folder)
    verify()
