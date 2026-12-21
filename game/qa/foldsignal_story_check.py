"""Validate the six most recent choices, marks, pressure, timed landings and returns."""
from argparse import ArgumentParser
from collections import Counter
import gzip
import json
from pathlib import Path
from shutil import copyfile

from PIL import Image
from foldsignal_story import (ILLUSTRATIONS, MODES, NAMES, PREVIOUS, ROOT, ROWS, SCRATCH,
    SECTORS, STAGES, TIMED, digest, inspect, jobs, landmarks, read, unpack, write)
from wayfinder_cover_check import fits, match, metrics


def history(labels,visits):
    items=[[n,action,s['title']] for n,(action,s) in enumerate(zip(labels,visits),1)]
    return dict(visible=True,filter='all',title=visits[-1]['title'],items=items[-6:][::-1])


def wheel(actions):
    level=0
    stage='idle'
    for label in actions:
        if label in ('Pump air','Again'):
            level=0
            stage='idle'
        elif label=='Pump':
            level=min(level+1,5)
            stage='pump'
        elif label=='Bleed':
            level=max(level-1,0)
            stage='bleed'
        elif label=='Lock':
            stage='under' if level<3 else 'over' if level>3 else 'bloom'
        else:
            assert label=='Replay' and stage=='bloom'
    return dict(stage=stage,level=level)


def check_steps(raw,x):
    world=raw['world']
    touch=raw['mode']=='webgl'
    job=x['job']
    labels=job['actions']
    visits=x['visits']
    graph=raw['graph']
    trail=job['branch']
    assert raw['origin']['branches'][trail]==labels[0]
    assert len(visits)==len(labels)
    assert set(x['logs'])=={str(i) for i in landmarks(job)}
    transitions={r['n']:r for r in x['transitions']}
    assert len(transitions)==(2 if job['kind']=='timed' else 0)
    last={}
    step=0
    for n,(label,v) in enumerate(zip(labels,visits),1):
        assert v['title'] and v['buttons']
        if n>1:
            old=visits[n-2]['buttons']
            assert label in old.values()
            if label==old.get('hall'):
                assert job['id']=='branch' and trail=='thread'
                trail,step='hall',0
            else:
                to=dict(graph[trail][step])[label]
                last[(trail,step,label,to)]=n
                step=to
        if n in transitions:
            arrival=transitions[n]
            initial=arrival['initial']
            title,landed,moving,final,_=TIMED[world]
            assert step==moving and v['title']==landed and initial['focus']=='inspect-view'
            if touch:
                assert initial['title']==title and not initial['marks']
                assert arrival['initialLog']==history(labels,visits[:n-1]+[initial])
                assert arrival['landedLog']==history(labels,visits[:n])
                assert v['focus']=='journal-toggle'
            else:
                assert initial==v and v['title']==landed
            step=final
        else:
            assert v['focus']=='inspect-view',(job['id'],n,v['focus'])
        expected=[]
        choices=graph[trail][step]
        assert [label for k,label in v['buttons'].items() if k.startswith('story')]==[a for a,b in choices]
        for name,dest in choices:
            recent=last.get((trail,step,name,dest))
            if recent and n-recent<6:
                note=f"Tried here on choice {recent} → {visits[recent-1]['title']}"
                expected.append([name,str(recent),note,note])
        assert v['marks']==expected,(job['id'],n,v['marks'],expected)
        if labels[0]=='Pump air':
            assert v['pressure']==wheel(labels[:n]),(job,n,v['pressure'])
        if str(n) in x['logs']:
            assert x['logs'][str(n)]==history(labels,visits[:n])
    if job['kind']=='expiry':
        stamp=labels[5]
        near=job['last']
        assert len(labels)==13 and near in (10,11)
        assert visits[4]['buttons']==visits[near-1]['buttons']==visits[11]['buttons']
        assert any(m[:2]==[stamp,'6'] for m in visits[near-1]['marks'])
        assert not any(m[0]==stamp for m in visits[11]['marks'])
        assert labels[12]==stamp and visits[5]['title']==visits[12]['title']
        assert x['logs']['12']['items'][-1][0]==7
        assert x['logs']['13']['items'][0][:2]==[13,stamp]
    if job['id'] in ROWS:
        old=ROWS[job['id']]
        assert labels[:5]==old['sequence']
        assert visits[4]['title']==old['clue'].split(' · ')[0]
        assert list(visits[4]['buttons'].values())==old['choices']
    assert x['clear'] and x['back']['focus']=='inspect-view' and x['back']['entrance']
    assert not x['back']['marks'] and not x['back']['objects']
    match(raw['origin'],x['back'])
    fits(x['back'],touch)


def screens(raw,x):
    touch=raw['mode']=='webgl'
    job=x['job']
    steps={job['last'],12} if job['kind']=='expiry' else {len(job['actions'])-1}
    widths=(559,560) if touch else (1120,)
    assert set(x['screens'])=={f'{i}-{w}' for i in steps for w in widths}
    for i in steps:
        v=x['visits'][i-1]
        for w in widths:
            row=x['screens'][f'{i}-{w}']
            assert row['size']==[w,320 if touch else 720] and row['renderer']==raw['mode']
            assert row['branches']==v['buttons'] and row['clue'].startswith(v['title']+' · ')
            assert row['edge']==[w==559]*len(v['marks'])
            assert [[row['branches'][k],*metadata] for k,*metadata in row['marks']]==v['marks']
            assert {'inspect-magnify','inspect-frontline','inspect-postcard','journal-toggle'}<=set(row['controls'])
            if not row['canvas']:
                # The absolute canvas extends under an overflow:hidden wrapper to keep
                # the brass handle and ink wells reachable. The centre still receives taps.
                assert touch and job['id']=='timed-melbourne' and row['objects']['imprint']['stage']=='proof'
                assert row['view'][0]==336
                fits(dict(row,canvas=True))
            else:
                fits(row,touch)
            match(x['screens'][f'{i}-{widths[0]}'],row)
            yield row


def verify_case(raw,job):
    x=raw['runs'][job['id']]
    assert x['job']==job
    check_steps(raw,x)
    return list(screens(raw,x))


def score(data):
    planned=jobs()
    checks=Counter()
    widths={559:[],560:[],1120:[]}
    records=[]
    for world,key in NAMES.items():
        web,desktop=(data[mode][key] for mode in MODES)
        assert web['revision']==desktop['revision'] and web['graph']==desktop['graph']
        for mode in MODES:
            d=data[mode][key]
            assert d['mode']==mode and d['world']==world
            assert set(d['runs'])=={job['id'] for job in planned[world]}
            for job in planned[world]:
                for row in verify_case(d,job):
                    widths[row['size'][0]].append(row)
        for tag,x in web['runs'].items():
            y=desktop['runs'][tag]
            assert x['logs']==y['logs']
            assert [dict(v,focus=None) for v in x['visits']]==[dict(v,focus=None) for v in y['visits']]
            job=x['job']
            visits=x['visits']
            checks['presses']+=len(visits)
            checks['markedChoices']+=sum(len(step['marks']) for step in visits)
            checks['logs']+=len(x['logs'])
            checks['landings']+=len(x['transitions'])
            rec=dict(name=SECTORS[world]['name'],world=world,**job)
            if tag in ROWS:
                rec.update(immediate=ROWS[tag]['outcome']=='repeat',ending=ROWS[tag]['ending'])
            if job['kind']=='expiry':
                rec.update(choice=job['actions'][5],stop=visits[4]['title'],expired=12,
                           renewed=visits[12]['title'])
            records.append(rec)
    assert len(records)==60 and len({r['id'] for r in records})==60
    assert sum(r.get('immediate',False) for r in records)==28
    assert sum(r.get('ending',False) for r in records)==19
    assert sum(r.get('immediate',False) and r['ending'] for r in records)==8
    assert sum(r.get('expired')==12 for r in records)==39
    assert checks['presses']==684 and checks['logs']==308 and checks['landings']==4
    assert all(len(x)==99 for x in widths.values())
    return records,dict(worlds=len(data['webgl']),trips=len(records),perRenderer=dict(checks),
        screens={str(k):metrics(v) for k,v in widths.items()})


def pictures(data,folder):
    shots={}
    for d in data['after']['webgl'].values():
        for tag,x in d['runs'].items():
            for step,r in x['screens'].items():
                if 'photo' not in r:
                    continue
                n=int(step.split('-')[0])
                name=ILLUSTRATIONS[tag,n]
                file=folder/(name+'.jpg')
                assert digest(file)==r['photo']
                with Image.open(file) as photo:
                    assert photo.size==(559,320) and photo.format=='JPEG'
                    photo.verify()
                shots[name]=dict(id=tag,n=n,sha256=r['photo'])
    assert set(shots)==set(ILLUSTRATIONS.values())
    return shots


def report(data,folder):
    stats={}
    for side in STAGES:
        items,stats[side]=score(data[side])
        assert items==read(folder/'paths.json')
    assert stats['before']==stats['after']
    for mode in MODES:
        for key in NAMES.values():
            a,b=(data[side][mode][key] for side in STAGES)
            assert (a['revision']!=b['revision'])==(a['world']=='tokyo')
            assert a['graph']==b['graph']
            for tag,x in a['runs'].items():
                y=b['runs'][tag]
                for field in ('logs','visits','transitions'):
                    assert x[field]==y[field],(key,tag,field)
                for name,r in x['screens'].items():
                    q=y['screens'][name]
                    match(r,q)
                    for field in ('branches','controls','frame','size','focus','badges','marks','edge'):
                        assert r[field]==q[field],(key,tag,name,field)
    return dict(scores=stats,photos=pictures(data,folder),
        paths=digest(folder/'paths.json'),observations=digest(folder/'observations.json.gz'))


def archive(folder,out):
    data={s:{m:{k:read(folder/s/m/(k+'.json')) for k in NAMES.values()} for m in MODES} for s in STAGES}
    items,_=score(data['after'])
    out.mkdir(parents=True,exist_ok=True)
    write(out/'paths.json',items)
    for name in ILLUSTRATIONS.values():
        file=name+'.jpg'
        copyfile(folder/'after/webgl'/file,out/file)
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
    (out/'observations.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    write(out/'report.json',report(data,out))


def verify(out=ROOT):
    result=report(unpack(out),out)
    assert result==read(out/'report.json')
    print('Verified',len(result['photos']),'illustrations',result['scores']['after'])
    return result


def live(url,folder,mode='webgl'):
    from playwright.sync_api import sync_playwright
    planned=jobs()
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    summary={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for world in ('cloudbell-conservatory','tokyo'):
            chosen=[j for j in planned[world] if j['id'] in ('078-2-2','115-0-0')]
            assert len(chosen)==1
            raw=inspect(browser,url,folder,mode,world,chosen)
            summary[NAMES[world]]=len(verify_case(raw,chosen[0]))
    return summary


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('archive','verify'),nargs='?',default='verify')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    p.add_argument('--out',type=Path,default=ROOT)
    args=p.parse_args()
    if args.action=='archive':
        archive(args.folder,args.out)
    verify(args.out)
