"""Seal and verify third-screen comparisons with separate 480 and 511 px results."""
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
from PIL import Image

from bridgeview_touch_report import load
from gatefold_touch_report import score
from turnleaf_touch import (EDGES,PROFILES,ROOT,SCRATCH,SECTORS,STAGES,WIDE,
                            faults,manifest,read,same_camera,schedule,slug,write)
from waystitch_story import digest


def selected(folder,side,base,boundaries):
    raw=load(folder,base,'boundaries' if boundaries else 'webgl',side)
    if not boundaries:
        # Never score the exploratory extra rotations with inherited cutouts.
        raw['rows']=[r for r in raw['rows'] if tuple(r['size']) not in EDGES]
    return raw


def log_check(row,control,branch):
    panel=row['log']
    assert panel and panel['lines'] and panel['reachable'] and not panel['clip'],(row['step'],panel)
    trail=panel['items']
    assert [entry[0] for entry in trail]==[3,2,1]
    assert [entry[1] for entry in trail]==[control['second'],control['first'],branch],trail
    assert panel['title']==trail[0][2]==control['clue'].split(' · ')[0]
    if row['size']==list(WIDE) and not row['step'].endswith('safe'):
        assert row['review']


def pair(folder,key,choices,boundaries):
    base=slug(SECTORS[key]['name'])
    a,b=(selected(folder,s,base,boundaries)for s in STAGES)
    assert a['name']==b['name']==SECTORS[key]['name']
    assert a['revision']==b['revision'] and a['branches']==b['branches']
    assert len(a['rows'])==len(b['rows'])==2+(11 if boundaries else 23)*len(choices)
    titles={}
    for row in a['rows']:
        if row['filter'] and row.get('titleSize'):
            titles[(tuple(row['size']),row['step'].endswith('safe'))]=row['titleSize'][0]
    if not boundaries and len(titles)<len(PROFILES):
        # Older captures lack the font measurement. Recheck the same first path in the same build.
        anchor=read(folder/'titles'/(base+'.json'))
        assert anchor['revision']==a['revision'] and anchor['name']==a['name']
        for row in anchor['rows']:
            if row['filter']:
                titles[(tuple(row['size']),row['step'].endswith('safe'))]=row['titleSize'][0]
    for old,new in zip(a['rows'],b['rows']):
        for k in ('step','size','clue','choices','filter','focus','list'):
            assert old[k]==new[k],(base,k,old[k],new[k])
        assert same_camera(old['pose'],new['pose'])
        assert [x[0] for x in old['buttons']]==[x[0] for x in new['buttons']]
        assert not faults(new),(base,new['step'],new['size'],faults(new))
        assert new['focus']==('field-journal' if new['filter'] else 'inspect-view')
        if not new['step'].startswith('panel-'):
            continue
        i=int(new['step'].split('-')[1])
        branch,_,_,control=choices[i]
        if new['step'].endswith('return'):
            assert same_camera(new['pose'],b['rows'][1]['pose'])
            continue
        assert new['readable'] and new['clue']==control['clue']
        if old.get('titleSize') and new.get('titleSize'):
            assert old['titleSize'][0]==new['titleSize'][0]
        if new['filter']:
            log_check(new,control,b['branches'][branch])
            if not boundaries:
                assert old['frame']==new['frame'],(base,new['step'],old['frame'],new['frame'])
                k=tuple(new['size']),new['step'].endswith('safe')
                assert new['titleSize'][0]==titles[k],(base,k,new['titleSize'],titles[k])
        else:
            assert not new.get('log')
            assert new['choices']==list(control['branches'].values())
    return a,b


def compare(folder):
    jobs=schedule()
    results={side:{k:[] for k in ('journal','closed','openEdges','closedEdges')}for side in STAGES}
    shifts={'openEdges':[],'closedEdges':[]}
    cases=[]
    reviewed=0
    for item in manifest():
        base=item['slug']
        key=next(k for k,v in SECTORS.items() if v['name']==item['name'])
        records=jobs[key]
        a,b=pair(folder,key,records,False)
        for side,run in zip(STAGES,(a,b)):
            for row in run['rows']:
                if row['filter']:
                    results[side]['journal'].append(row)
                elif row['step'].endswith('-start'):
                    results[side]['closed'].append(row)
        reviewed+=sum(bool(r.get('review')) for r in b['rows'])
        x,y=pair(folder,key,records,True)
        for side,run in zip(STAGES,(x,y)):
            for row in run['rows']:
                if tuple(row['size'])in EDGES:
                    results[side]['openEdges' if row['filter'] else 'closedEdges'].append(row)
        for old,new in zip(x['rows'],y['rows']):
            if tuple(old['size']) in EDGES:
                shifts['openEdges' if old['filter'] else 'closedEdges'].append(
                    (old['size'],new['frame'][1]-old['frame'][1]))
        log=b['rows'][3]['log']
        cases.append(dict(name=item['name'],revision=b['revision'],screens=len(records),headline=log['title'],
                          choices=[step[1] for step in reversed(log['items'])],
                          frame=b['rows'][3]['frame'],fontPx=b['rows'][3]['titleSize'][0]))
    scores={key:{side:score(results[side][key]) for side in STAGES} for key in results['before']}
    sizes=[]
    for key,ranges in [('journal',PROFILES),('openEdges',[(s,None)for s in EDGES]),
                       ('closedEdges',[(s,None)for s in EDGES])]:
        for size,insets in ranges:
            stats={side:score([r for r in results[side][key] if r['size']==list(size)
                              and r['step'].endswith('-safe')==bool(insets)])for side in STAGES}
            dh=[delta for screen,delta in shifts.get(key,[]) if screen==list(size)]
            changes=dict(minPx=min(dh),maxPx=max(dh),shorter=sum(x<0 for x in dh)) if dh else None
            sizes.append(dict(group=key,size=list(size),insets=insets,heightChange=changes,**stats))
    return dict(cases=cases,scores=scores,viewports=sizes,reviewed=reviewed,
                additional=limits(folder),r3=supplement(folder,jobs))


def supplement(folder,jobs):
    records=[]
    for key,choices in jobs.items():
        base=slug(SECTORS[key]['name'])
        older,latest=[selected(d,'after',base,True)for d in (folder,folder/'r3')]
        assert older['revision']==latest['revision'] and older['branches']==latest['branches']
        assert len(older['rows'])==len(latest['rows'])
        for old,new in zip(older['rows'],latest['rows']):
            for k in ('step','size','focus','clue','choices','filter','list'):
                assert old[k]==new[k],(base,k,old[k],new[k])
            assert same_camera(old['pose'],new['pose']) and not faults(new),(base,new['step'],faults(new))
            if tuple(new['size']) in EDGES:
                assert new['readable'] and old['titleSize'][0]==new['titleSize'][0]
                records.append((new,old['frame']==new['frame'],old['buttons']==new['buttons']))
                if new['filter']:
                    branch,_,_,control=choices[int(new['step'].split('-')[1])]
                    log_check(new,control,latest['branches'][branch])
    summaries=[]
    for size in EDGES:
        for opened in (False,True):
            views=[(r,f,b) for r,f,b in records if tuple(r['size'])==size and bool(r['filter'])==opened]
            summaries.append(dict(size=size,opened=opened,sameFrame=sum(f for r,f,b in views),
                                  sameButtons=sum(b for r,f,b in views),**score([r for r,f,b in views])))
    return dict(edges=summaries,**limits(folder/'r3'))



def limits(folder):
    skiff,stress=(load(folder,k,'limits','') for k in ('saffron','stress'))
    rows=skiff['rows']
    widths=[]
    for size in ((512,320),(559,320),(512,332),(560,320)):
        selected=[r for r in rows if r['size']==list(size)]
        active=sum(r['skiff'] is not None for r in selected)
        assert active==8 and len(selected)==16
        assert all(not r['filter'] and r['readable'] for r in selected)
        assert sum(bool(r['pose']['zoom'])for r in selected)==8
        widths.append(dict(size=size,skiff=active,**score(selected)))
    case,=stress['rows']
    return dict(saffron=widths,stress=dict(name=stress['name'],size=case['size'],insets=[0,47,21,47],
                                          overlap=case['overlaps'],tapMiss=case['tapMiss'],
                                          clue=case['clue'],**score([case])))



def pictures():
    yield '','limits','saffron.jpg','examples/r2-saffron.jpg',(512,320)
    yield '','limits','stress.jpg','examples/r2-stress.jpg',(480,320)
    yield 'r3','limits','stress.jpg','examples/r3-stress.jpg',(480,320)
    for side in STAGES:
        for item in manifest():
            yield side,'webgl',item['slug']+'.jpg',item[side],WIDE
        for label,width in [('opal-viaduct-480-closed',480),('opal-viaduct-511-closed',511),
                            ('cloudbell-conservatory-480-open',480),('cloudbell-conservatory-511-open',511),
                            ('reedline-conservatory-480-closed',480),('salt-archive-511-open',511)]:
            yield side,'boundaries',label+'.jpg',f'examples/{side}-{label}.jpg',(width,320)
        yield side,'webgl','rain-gardens-tray.jpg',f'examples/{side}-rain-gardens-tray.jpg',WIDE


def seal(folder):
    report=compare(folder)
    report['photos']={}
    (ROOT/'examples').mkdir(exist_ok=True,parents=True)
    for side,mode,source,target,size in pictures():
        path=folder/side/mode/source
        with Image.open(path) as img:
            assert img.size==size
        copyfile(path,ROOT/target)
        report['photos'][target]=digest(path)
    write(ROOT/'manifest.json',manifest())
    write(ROOT/'measurements.json',report)


def verify():
    data=read(ROOT/'measurements.json')
    assert read(ROOT/'manifest.json')==manifest()
    assert len(data['cases'])==24 and sum(s['screens'] for s in data['cases'])==124
    assert data['reviewed']==248
    for sector,item in zip(data['cases'],manifest()):
        assert sector['name']==item['name'] and len(sector['choices'])==3 and sector['headline']
    assert len(data['viewports'])==14
    profiles=[('journal',list(size),list(insets) if insets else None) for size,insets in PROFILES]
    profiles+=[(group,list(size),None) for group in ('openEdges','closedEdges')for size in EDGES]
    assert [(v['group'],v['size'],v['insets'])for v in data['viewports']]==profiles
    for row in data['viewports']:
        assert row['after']['pass']==row['after']['total']==row['before']['total']==248
    for group,n in [('journal',2480),('closed',124),('openEdges',496),('closedEdges',496)]:
        sizes=data['scores'][group]
        assert sizes['after']['pass']==sizes['after']['total']==sizes['before']['total']==n
        assert not sizes['after']['faults'] and sizes['after']['minimumTarget']>=44
    samples=data['additional']['saffron']
    assert len(samples)==4
    for row in samples:
        assert row['total']==row['pass']==16 and row['skiff']==8
    stress=data['additional']['stress']
    assert stress['total']==1 and stress['size']==[480,320] and stress['insets']==[0,47,21,47]
    supplement=data['r3']
    assert [(row['size'],row['opened'])for row in supplement['edges']]==[
        (list(size),opened)for size in EDGES for opened in (False,True)]
    for row in supplement['edges']:
        assert row['total']==row['pass']==row['sameFrame']==row['sameButtons']==248
        assert row['minimumTarget']>=44
    assert supplement['saffron']==samples
    assert supplement['stress']['pass']==1 and supplement['stress']['clue']==stress['clue']
    assert len(data['photos'])==len(list(pictures()))
    for _,_,_,key,size in pictures():
        assert digest(ROOT/key)==data['photos'][key]
        with Image.open(ROOT/key) as img:
            assert img.size==size
    print('Verified',len(data['photos']),'images and',sum(g['after']['total']for g in data['scores'].values()),'paired views plus 992 R3 repeats, 128 Saffron checks and two stress examples')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('seal','verify'))
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    if args.action=='seal':
        seal(args.folder)
    verify()
