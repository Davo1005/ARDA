"""Compare two builds and seal the touch screenshots and crossing scores."""
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
from statistics import median

from PIL import Image
from bridgeview_touch import (CAPTIONS,EXAMPLE,ROOT,SCRATCH,SCREENS,STAGES,manifest,
                              same_camera,slug,write)
from bridgeview_touch_actions import CASES as ACTIONS, MODES
from bridgeview_touch_edges import CASES as BOUNDARIES,SAMPLES
from chartfold_pin import name
from waystitch_story import digest,read

EXTRA={
    'webgl':('breakwater-forward-568-closed','opal-viaduct-forward-568-journal',
             'opal-viaduct-forward-320-journal','switchyard-reverse-320-closed',
             'frostwheel-reverse-568-closed','cloudbell-conservatory-reverse-568-journal'),
    'canvas':('breakwater-reverse-320-closed',),
    'actions':('webgl-breakwater-tall','webgl-breakwater-wide')
}


def check(row):
    return dict(overflow=any(row['overflow']),scrolled=bool(row['scroll'] or row['journalScroll']),
                missed=bool(row['tapMiss']),clipped=bool(row['clipped'] or row['outside']),
                small=bool(row['small']),hiddenClue=not row['readable'],hiddenHint=not row['hint'],
                frameOutside=not row['viewVisible'],missedCanvas=not row['centre'])


def score(rows):
    details=[check(r) for r in rows]
    heights=[r['frame'][1] for r in rows]
    buttons=[b for r in rows for b in r['buttons']]
    result={key:sum(flags[key] for flags in details) for key in details[0]}
    return {**result,'total':len(rows),'pass':sum(not any(problems.values()) for problems in details),
            'maximumOverflow':max(max(r['overflow']) for r in rows),
            'targets':len(buttons),'minimumTarget':min(min(b[1:]) for b in buttons),
            'minimumHeight':min(heights),'medianHeight':median(heights),'maximumHeight':max(heights)}


def load(folder,base,mode,side):
    loc=folder/side/mode
    run=read(loc/(base+'.json'))
    assert run['exitFocus']=='inspect-lobby' and not run['errors']
    for photo,sha in run['photos'].items():
        assert digest(loc/photo)==sha
    for card in run['cards']:
        assert card['exactFrame'] and card['sha256']==digest(loc/card['file'])
    return run


def pair(folder,base,mode):
    a,b=(load(folder,base,mode,stage) for stage in STAGES)
    assert a['revision']==b['revision'] and a['name']==b['name']
    assert len(a['rows'])==len(b['rows'])==42
    assert a['renderer']==b['renderer']==mode
    for old,new in zip(a['rows'],b['rows']):
        for k in ('step','size','filter','clue','reverse','choices'):
            assert old[k]==new[k],(base,k,old[k],new[k])
        assert [v[0] for v in old['buttons']]==[v[0] for v in new['buttons']]
        assert same_camera(old['pose'],new['pose'])
        assert not any(check(new).values()),(base,new['step'],new['size'],check(new))
    for run in (a,b):
        assert len(run['cards'])==4
        for index,caption in enumerate(CAPTIONS):
            batch=run['rows'][20*index:20*(index+1)]
            for j in (0,8):
                assert [r['size'] for r in batch[j:j+8]]==[list(size) for size in SCREENS]
            for level,row in enumerate((batch[0],batch[17])):
                card=run['cards'][index*2+level]
                assert card['caption']==caption and card['frame']==row['frame']
                assert row['pose']['zoom']==bool(level)
                for key,x in zip(('x','y','z','yaw'),card['pose']):
                    assert abs(x-row['pose'][key])<1e-10
        assert run['rows'][0]['clue']!=run['rows'][20]['clue']
    return a,b


def compare(folder):
    batches={mode:{tag:[] for tag in STAGES} for mode in MODES}
    followups={tag:[] for tag in STAGES}
    pairs=[]
    for item in manifest():
        base=item['slug']
        for mode in MODES:
            if mode=='canvas' and base not in EXAMPLE:
                continue
            a,b=pair(folder,base,mode)
            for stage,run in zip(STAGES,(a,b)):
                for row in run['rows']:
                    selected=batches[mode][stage] if row['step'] in ('closed','open') else followups[stage]
                    selected.append(row)
            if mode=='webgl':
                pairs.append(dict(name=item['name'],revision=b['revision'],beforeFrame=a['rows'][0]['frame'],
                                  afterFrame=b['rows'][0]['frame'],beforeReverse=a['rows'][20]['frame'],
                                  afterReverse=b['rows'][20]['frame']))
    scores={mode:{k:score(v) for k,v in groups.items()} for mode,groups in batches.items()}
    scores['followups']={k:score(v) for k,v in followups.items()}
    viewports=[]
    for size in SCREENS:
        for st in ('closed','open'):
            by_tag={stage:score([r for r in batches['webgl'][stage] if r['size']==list(size) and r['step']==st])
                    for stage in STAGES}
            viewports.append(dict(size=list(size),journal=st,**by_tag))
    return scores,pairs,viewports


def actions(folder):
    records=[]
    for mode in MODES:
        for key in ACTIONS:
            base=mode+'-'+slug(name(key))
            a,b=(load(folder,base,'actions',stage) for stage in STAGES)
            assert a['name']==b['name'] and a['revision']==b['revision']
            assert len(b['targets'])==8 and len(b['filters'])==6
            assert all(t['hit'] and not t['offset'] and min(t['h'],t['w'])>=44 for t in b['targets'])
            assert len(a['cards'])==len(b['cards'])==1
            assert a['cards'][0]['caption']==b['cards'][0]['caption']==CAPTIONS[1]
            assert all(v['list']==a['filters'][k]['list'] for k,v in b['filters'].items())
            assert all(not any(v['overflow']) and v['hint'] for v in b['filters'].values())
            assert b['trip']['stopped'] and b['trip']['distance']>0
            assert b['pin']['ready']['scroll']==[0,0]
            for place in ('landscape','portrait'):
                assert b[place]['readable'] and b[place]['scroll']==[0,0]
                for button in ('pin','recent','atlas','filter'):
                    box=b[place][button]
                    assert box['visible']==9 and box['fit'] and box['edge']>=-.5 and min(box['size'])>=43.5
            status=b['pin']['done']['statusBox']
            assert status['visible']==9 and status['edge']>=-.5
            records.append(dict(name=b['name'],mode=mode,taps=len(b['targets']),
                oldMisses=[t['id'] for t in a['targets'] if not t['hit']],
                newMisses=[t['id'] for t in b['targets'] if not t['hit']],
                distance=b['trip']['distance'],sha256=b['cards'][0]['sha256'],
                pinEdge=b['portrait']['pin']['edge'],statusEdge=status['edge']))
    return records


def edges(folder):
    rows=[]
    for key in BOUNDARIES:
        run=load(folder,slug(name(key)),'edges','after')
        assert len(run['rows'])==len(SAMPLES)*4
        for start in range(0,len(run['rows']),len(SAMPLES)):
            block=run['rows'][start:start+len(SAMPLES)]
            assert [r['size'] for r in block]==[list(s) for s in SAMPLES]
            assert all(same_camera(block[0]['pose'],r['pose']) for r in block)
        rows.extend(run['rows'])
    return [dict(size=list(size),**score([r for r in rows if r['size']==list(size)])) for size in SAMPLES]


def pictures():
    for stage in STAGES:
        for item in manifest():
            yield stage,'webgl',item['slug']+'.jpg',item[stage],(320,568)
        for mode,examples in EXTRA.items():
            for key in examples:
                size=(568,320) if '-568-' in key or key.endswith('-wide') else (320,568)
                yield stage,mode,key+'.jpg',f'examples/{stage}-{mode}-{key}.jpg',size


def seal(folder):
    scores,pairs,viewports=compare(folder)
    report=dict(scores=scores,pairs=pairs,viewports=viewports,actions=actions(folder),edges=edges(folder),photos={})
    (ROOT/'examples').mkdir(exist_ok=True,parents=True)
    for side,mode,source,key,size in pictures():
        path=folder/side/mode/source
        with Image.open(path) as image:
            assert image.size==size
        copyfile(path,ROOT/key)
        report['photos'][key]=digest(path)
    write(ROOT/'manifest.json',manifest())
    write(ROOT/'measurements.json',report)


def verify():
    data=read(ROOT/'measurements.json')
    assert read(ROOT/'manifest.json')==manifest()
    assert len(data['pairs'])==24 and len(data['viewports'])==16
    for item,row in zip(manifest(),data['pairs']):
        assert row['name']==item['name']
        assert row['afterFrame'][1]>row['beforeFrame'][1]
        assert row['afterReverse'][1]>row['beforeReverse'][1]
    for mode,n in [('webgl',768),('canvas',160),('followups',290)]:
        scores=data['scores'][mode]
        assert scores['before']['total']==scores['after']['total']==scores['after']['pass']==n
        assert scores['after']['minimumTarget']>=44
    assert len(data['actions'])==6 and sum(row['taps'] for row in data['actions'])==48
    assert len(data['edges'])==len(SAMPLES) and all(row['pass']==row['total']==24 for row in data['edges'])
    assert len(data['photos'])==len(list(pictures()))
    for _,_,_,key,size in pictures():
        assert data['photos'][key]==digest(ROOT/key)
        with Image.open(ROOT/key) as image:
            assert image.size==size
    print('Verified',data['scores'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('seal','verify'))
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    if args.action=='seal':
        seal(args.folder)
    verify()
