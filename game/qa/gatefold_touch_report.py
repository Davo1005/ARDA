"""Score the paired Gatefold entry and touch evidence and check the archived screenshots."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from shutil import copyfile

from PIL import Image
from bridgeview_touch_report import load
from gatefold_touch import (ROOT,SCRATCH,STAGES,SECTORS,PORTS,WIDE,EXAMPLES,manifest,
                            same_camera,slug,write)
from gatefold_touch_actions import ROTATIONS
from gatefold_touch_expanded import CASES as EXPANDED
from gatefold_touch_safe import SAMPLES
from waystitch_story import digest,read

MOVED={'Frostwheel','Rime Ferry'}


def faults(r):
    flags=[key for key in ('overlaps','unsafe','clipped','small','tapMiss','outside','scroll','journalScroll') if r[key]]
    flags.extend(k for k in ('centre','hint','viewVisible','titleVisible','safeHint') if not r[k])
    if any(r['overflow']):
        flags.append('overflow')
    return flags


def score(rows):
    issues=[faults(r) for r in rows]
    heights=[r['frame'][1] for r in rows]
    return {'total':len(rows),'pass':sum(not x for x in issues),
            'faults':dict(Counter(k for flags in issues for k in flags)),
            'maximumOverflow':max(max(r['overflow']) for r in rows),
            'minimumTarget':min(min(b[1:]) for r in rows for b in r['buttons']),
            'frameHeight':[min(heights),max(heights)]}


def compare(folder,mode,items):
    scores={side:[] for side in STAGES}
    returns={side:[] for side in STAGES}
    pairs=[]
    for item in items:
        name,base=item['name'],item['slug']
        a,b=(load(folder,base,mode,s) for s in STAGES)
        assert a['name']==b['name']==name and a['revision']==b['revision']
        assert len(a['rows'])==len(b['rows'])==(13 if mode=='safe' else 27)
        for old,new in zip(a['rows'],b['rows']):
            for k in ('step','size','filter','clue','choices','reverse'):
                assert old[k]==new[k],(name,k,old[k],new[k])
            assert [b[0] for b in old['buttons']]==[b[0] for b in new['buttons']]
            step=new['step']
            shifted=name in MOVED and step not in ('near','crossing','far')
            assert same_camera(old['pose'],new['pose'])!=shifted,(name,step)
            assert not faults(new),(name,step,new['size'],faults(new))
            if step=='initial':
                continue
            target=scores if step in ('open','closed') else returns
            target['before'].append(old)
            target['after'].append(new)
        if mode=='webgl':
            source,after=a['rows'][0],b['rows'][0]
            sign=after['crew']
            assert sign['name']==name and sign['visible'] and sign['words'] and sign['art']
            assert sign==b['rows'][-1]['crew']
            pairs.append(dict(name=name,revision=a['revision'],beforeFrame=source['frame'],afterFrame=after['frame'],
                              before=source['pose'],after=after['pose'],crew=sign['words'],art=sign['art']))
    entry={s:score(rows) for s,rows in scores.items()}
    follow={s:score(rows) for s,rows in returns.items() if rows}
    viewport=[]
    sizes=[s for s,_ in SAMPLES] if mode=='safe' else PORTS
    for size in sizes:
        for state in ('closed','open'):
            data={s:score([r for r in rows if r['size']==list(size) and r['step']==state]) for s,rows in scores.items()}
            inset=dict(SAMPLES)[size] if mode=='safe' else None
            viewport.append(dict(size=list(size),journal=state,insets=inset,**data))
    return dict(entry=entry,followups=follow,viewports=viewport,pairs=pairs)


def postcard_faults(s):
    problems=[]
    if not s['readable']:
        problems.append('label')
    if any(s['scroll']):
        problems.append('scroll')
    for k in ('atlas','filter','pin','recent','statusBox'):
        box=s[k]
        # A line box can be shorter than its scrollHeight. Check actual text bounds.
        if box['visible']<9 or box['edge']<-.5:
            problems.append(k)
        if k!='statusBox' and (not box['fit'] or min(box['size'])<43.5):
            problems.append(k+'Size')
    if s['text']<-.5:
        problems.append('statusText')
    return problems


def actions(folder):
    records=[]
    series={side:[] for side in STAGES}
    for item in manifest():
        base=item['slug']
        a,b=(load(folder,base,'actions',s) for s in STAGES)
        assert a['name']==b['name']==item['name'] and a['revision']==b['revision']
        for old,new in zip(a['rows'],b['rows']):
            assert old['step']==new['step'] and old['size']==new['size']
            moved=b['name'] in MOVED and new['step'].startswith(('entry','return'))
            assert same_camera(old['pose'],new['pose'])!=moved
            # The saved collection is an independent scrollable list.
            for k in ('tapMiss','outside'):
                new[k]=[v for v in new[k] if v is not None]
            assert not faults(new),(base,new['step'],new['size'],faults(new))
        assert len(a['visits'])==len(b['visits'])==len(a['cards'])==len(b['cards'])
        for i,(u,v) in enumerate(zip(a['visits'],b['visits'])):
            assert u['leg']==v['leg'] and not any(v['reset'])
            assert v['initial']['pin']['visible']==9 and not any(v['ready']['scroll'])
            assert a['cards'][i]['caption']==b['cards'][i]['caption']
            for side,visit in zip(STAGES,(u,v)):
                assert [s['size'] for s in visit['checks']]==[list(s) for s in ROTATIONS]
                series[side].extend(visit['checks'])
            for check in v['checks']:
                assert not postcard_faults(check),(base,v['leg'],check['size'],postcard_faults(check))
            records.append(dict(name=b['name'],leg=v['leg'],download=b['cards'][i]['sha256'],
                oldPin=u['initial']['pin']['edge'],newPin=v['initial']['pin']['edge'],
                oldTextAt512=u['checks'][-1]['text'],newTextAt512=v['checks'][-1]['text']))
    summary={s:{'total':len(items),'pass':sum(not postcard_faults(i) for i in items),
                'minimumTextEdge':min(i['text'] for i in items),
                'minimumPinEdge':min(i['pin']['edge'] for i in items)} for s,items in series.items()}
    return dict(visits=records,summary=summary)


def pictures():
    for side in STAGES:
        for item in manifest():
            yield side,'webgl',item['slug']+'.jpg',item[side],WIDE
        for mode,key,size in (
            ('webgl','opal-viaduct-open-320',(320,568)),
            ('safe','cloudbell-conservatory-open-568',WIDE),
            ('safe','cloudbell-conservatory-closed-390',(390,844)),
            ('actions','frostwheel-near-pinned',(512,320)),
            ('actions','frostwheel-far-pinned',(512,320)),
            ('actions','opal-viaduct-entry-pinned',WIDE)):
            yield side,mode,key+'.jpg',f'examples/{side}-{key}.jpg',size
    for key in ('opal-viaduct','frostwheel'):
        yield 'after','actions',key+'-entry-tall.jpg','examples/after-'+key+'-entry-tall.jpg',(320,568)


def enlarged(folder):
    result=[]
    for key in EXPANDED:
        run=load(folder,slug(SECTORS[key]['name']),'expanded','after')
        assert len(run['cards'])==2 and len(run['rows'])==4
        for row,card in zip(run['rows'][1:3],run['cards']):
            button=next(b for b in row['buttons'] if b[0]=='inspect-postcard')
            assert min(button[1:])>=44 and card['frame']==row['frame'] and row['expanded']
            assert same_camera(row['pose'],run['rows'][0]['pose'])
            result.append(dict(name=run['name'],size=row['size'],button=button[1:],sha256=card['sha256']))
    return result


def seal(folder):
    summary={}
    for mode in ('webgl','canvas','safe'):
        items=[item for item in manifest() if mode!='canvas' or item['slug'] in EXAMPLES]
        summary[mode]=compare(folder,mode,items)
    summary['pairs']=summary['webgl'].pop('pairs')
    for mode in ('safe','canvas'):
        del summary[mode]['pairs']
    summary['postcards']=actions(folder)
    summary['expanded']=enlarged(folder)
    summary['photos']={}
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
    assert len(report['pairs'])==len(set(p['crew'] for p in report['pairs']))==24
    for item,pair in zip(manifest(),report['pairs']):
        assert pair['name']==item['name']
        assert same_camera(pair['before'],pair['after'])==(item['name'] not in MOVED)
        assert pair['afterFrame'][1]>pair['beforeFrame'][1]
    for mode,n,more in [('webgl',528,120),('canvas',110,25),('safe',288,0)]:
        group=report[mode]
        assert group['entry']['before']['total']==group['entry']['after']['pass']==n
        assert group['entry']['after']['minimumTarget']>=44
        assert not group['entry']['after']['faults']
        for row in group['viewports']:
            assert row['after']['pass']==row['before']['total']==row['after']['total']
        if more:
            assert group['followups']['after']['pass']==more
    assert len(set(tuple(item['art']) for item in report['pairs']))==24
    assert len(report['expanded'])==14 and all(min(item['button'])>=44 for item in report['expanded'])
    pins=report['postcards']
    assert len(pins['visits'])==26 and pins['summary']['after']['pass']==130
    assert all(r['newTextAt512']>=0 and r['newPin']>=0 for r in pins['visits'])
    assert len(report['photos'])==len(list(pictures()))
    for _,_,_,key,size in pictures():
        assert digest(ROOT/key)==report['photos'][key]
        with Image.open(ROOT/key) as img:
            assert img.size==size
    print('Verified',len(report['photos']),'pictures',report['webgl']['entry'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('seal','verify'))
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    if args.action=='seal':
        seal(args.folder)
    verify()
