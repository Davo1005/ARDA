"""Check Echofoil fifth choices against Turnleaf, screen geometry, the game graph and the crew log."""
from argparse import ArgumentParser
from collections import Counter
import gzip
import json
from pathlib import Path
from shutil import copyfile

from PIL import Image
from echofoil_story import (MODES, PREVIOUS, REPEATS, ROOT, SCRATCH, SECTORS, STAGES,
                            digest, inspect, order, paths, read, slug, write)
from wayfinder_cover_check import fits, match, metrics

NAMES={k:slug(v['name']) for k,v in SECTORS.items()}
CLOUD='cloudbell-conservatory'


def unpack(folder):
    return json.loads(gzip.decompress((folder/'observations.json.gz').read_bytes()))


def expected_marks(graph,x):
    job=x['path']
    # The first action enters a branch at index 0. Only an action taken
    # from that very index can mark it on a return.
    route=graph[job['branch']]
    step=0
    recent={}
    for number,label in enumerate(job['labels'][1:],2):
        moves=dict(route[step])
        assert label in moves,(job,step,moves)
        dest=moves[label]
        recent[step,label,dest]=number
        step=dest
    choices=x['panel']['branches']
    assert [v for k,v in choices.items() if k.startswith('story')]==[a for a,b in route[step]],(job,step,choices,route[step])
    expected=[]
    for button,label in choices.items():
        if not button.startswith('story'):
            continue
        last=recent.get((step,label,dict(route[step])[label]))
        if last:
            destination=x['log']['items'][5-last][2]
            title=f'Tried here on choice {last} → {destination}'
            expected.append([button,str(last),title,title])
    return expected


def check_log(x):
    actions=x['path']['labels']
    arrivals=[s.split(' · ')[0] for s in x['trail']+[x['panel']['clue']]]
    entries=[[i,a,b] for i,(a,b) in enumerate(zip(actions,arrivals),1)]
    assert len(entries)==5 and x['clear']
    assert x['log']==dict(visible=True,filter='all',title=arrivals[-1],items=entries[::-1]),(x['path'],x['log'])


def bellows(labels):
    level=0
    for choice in labels[1:]:
        if choice=='Pump':
            stage='pump'
            level=min(5,level+1)
        elif choice=='Bleed':
            stage='bleed'
            level=max(0,level-1)
        else:
            assert choice=='Lock'
            stage='under' if level<3 else 'bloom' if level==3 else 'over'
    return {'bellows':dict(stage=stage,level=level)}


def objects(row):
    if row['objects'].get('clinicLoad',{}).get('stage')=='half':
        # The single rising sling is mid-tween on immediate motion-enabled frames.
        level=row['objects']['clinicLoad']['level']
        assert 0<=level<=1
        if row['renderer']=='canvas':
            assert level==1
        return {'clinicLoad':dict(stage='half')}
    return row['objects']


def same(a,b,frame=False):
    match(a,b)
    for k in ('branches','entrance','focus','badges','returnLabel'):
        assert a[k]==b[k],(k,a[k],b[k])
    assert objects(a)==objects(b),(a['clue'],a['objects'],b['objects'])
    if frame:
        for k in ('size','frame','controls','renderer'):
            assert a[k]==b[k],(k,a[k],b[k])


def probe(raw,job,after):
    mode=raw['mode']
    touch=mode=='webgl'
    origin=raw['origin']
    x=raw['actions'][job['id']]
    panel=x['panel']
    back=x['back']
    assert job==x['path'] and origin['branches'][job['branch']]==job['labels'][0]
    assert origin['pose']==dict(raw['start']['pose'],yaw=0)
    assert not panel['entrance'] and panel['clue'] and panel['branches']
    assert back['entrance'] and not back['objects'] and not back['badges']
    assert not back.get('marks') and not origin.get('marks')
    check_log(x)
    same(origin,back,True)
    expected=expected_marks(raw['graph'],x) if after else []
    widths=[(panel,[568,320] if touch else [1120,720])]
    if touch:
        widths.append((x['narrow'],[480,320]))
    for row,size in widths+[(back,widths[0][1])]:
        assert row['renderer']==mode and row['size']==size
        assert row['focus']=='inspect-view' and not row['journal']
        assert {'inspect-magnify','inspect-frontline','inspect-postcard','journal-toggle'}<=set(row['controls'])
        fits(row,touch)
    for row,_ in widths:
        same(panel,row)
        assert row.get('marks',[])==expected,(job,row.get('marks'),expected)
        if job['labels'][0]=='Pump air':
            assert row['objects']==bellows(job['labels'])
    return panel


def outcome(world,x,prev):
    job=x['path']
    row=x['panel']
    earlier=prev['trail']+[prev['stop']]
    assert x['trail']==[v['clue'] for v in earlier]
    assert list(earlier[-1]['branches'].values())[job['index']]==job['labels'][-1]
    prior=[i for i,v in enumerate(earlier,1)
           if v['clue']==row['clue'] and v['branches']==row['branches']]
    choices=list(row['branches'].values())
    item=dict(id=job['id'],source=job['source'],index=job['index'],world=world,
        name=SECTORS[world]['name'],slug=NAMES[world],branch=job['branch'],launch=job['labels'][0],
        answers=job['labels'][1:],sequence=job['labels'],stage=5,clue=row['clue'],choices=choices,
        matches=prior,outcome=['new','first','second','third','repeat'][max(prior,default=0)],
        ending='Replay' in choices and 'Again' in choices)
    if job['photo'] or job['id'] in REPEATS:
        for side in STAGES:
            item[side]=side+'-'+REPEATS.get(job['id'],item['slug'])+'.jpg'
    return item


def verify_stage(data,prior,after):
    rows=[]
    screens={'webgl568':[],'webgl480':[],'canvas1120':[]}
    pressure=0
    levels=Counter()
    for world,jobs in paths().items():
        key=NAMES[world]
        web=data['webgl'][key]
        keyboard=data['canvas'][key]
        assert web['revision']==keyboard['revision']
        if after:
            assert web['graph']==keyboard['graph']
        for mode in MODES:
            raw=data[mode][key]
            assert raw['world']==world and raw['mode']==mode
            assert set(raw['actions'])=={job['id'] for job in jobs}
        for job in jobs:
            tag=job['id']
            x=web['actions'][tag]
            y=keyboard['actions'][tag]
            a=probe(web,job,after)
            b=probe(keyboard,job,after)
            same(a,b)
            assert x['log']==y['log'] and x['trail']==y['trail']
            assert a.get('marks',[])==b.get('marks',[])
            screens['webgl568'].append(a)
            screens['webgl480'].append(x['narrow'])
            screens['canvas1120'].append(b)
            rows.append(outcome(world,x,prior[key]['runs'][job['source']]))
            if job['labels'][0]=='Pump air':
                pressure+=1
                levels[a['objects']['bellows']['stage']]+=1
    assert pressure==81 and levels['bloom']==1
    assert len(rows)==528 and len({r['source'] for r in rows})==256
    panels=screens['webgl568']
    score=dict(decisions=len(rows),worlds=len(data['webgl']),
        fromNew=sum(x['path']['novel'] for d in data['webgl'].values() for x in d['actions'].values()),
        sixth=sum(len(r['choices']) for r in rows),
        sixthFromNew=sum(len(r['choices']) for r in rows if r['outcome']=='new'),
        outcomes=dict(Counter(r['outcome'] for r in rows)),
        endings=sum(r['ending'] for r in rows),
        markedPanels=sum(bool(r.get('marks')) for r in panels),
        marks=sum(len(r.get('marks',[])) for r in panels),
        multiMarkPanels=sum(len(r.get('marks',[]))>1 for r in panels),
        bellows=dict(levels),numberedLogs=2*len(rows),returns=2*len(rows),
        screens={k:metrics(v) for k,v in screens.items()})
    return sorted(rows,key=lambda x:x['id']),score


def load(folder):
    data={side:{mode:{k:read(folder/side/mode/(k+'.json')) for k in NAMES.values()}
                for mode in MODES} for side in STAGES}
    # The before repeat portraits were requested after the main run.
    # Store the exact recorded cases used for those three images.
    extra=folder/'before/repeat'/(CLOUD+'.json')
    if extra.exists():
        original=data['before']['webgl'][CLOUD]
        rerun=read(extra)
        assert rerun['revision']==original['revision']
        assert set(rerun['actions'])==set(REPEATS)
        for tag,r in rerun['actions'].items():
            same(original['actions'][tag]['panel'],r['panel'],True)
            original['actions'][tag]=r
    data['boundary']={p.stem:read(p) for p in sorted((folder/'boundary').glob('*.json'))}
    data['clearance']={k:read(folder/k/'clearance.json') for k in ('centre','r3')}
    return data


def gallery(data,rows,folder):
    photos={}
    chosen=[r for r in rows if 'before' in r]
    main=[r for r in chosen if r['id'] not in REPEATS]
    extra=[r for r in chosen if r['id'] in REPEATS]
    assert len(main)==24 and {r['slug'] for r in main}==set(NAMES.values())
    assert len(extra)==3 and {r['id'] for r in extra}==set(REPEATS)
    assert main==read(folder/'manifest.json') and extra==read(folder/'repeats.json')
    for item in chosen:
        key=REPEATS.get(item['id'],item['slug'])
        info=photos[key]={}
        for side in STAGES:
            r=data[side]['webgl'][item['slug']]['actions'][item['id']]['panel']
            file=folder/item[side]
            assert digest(file)==r['photo']
            with Image.open(file) as im:
                assert im.format=='JPEG' and im.size==(568,320)
                im.verify()
            info[side]=r['photo']
    return photos


def boundary(data):
    """R3 moves only the checkmark at widths below 560 px."""
    full=data['after']['webgl']
    runs=data['boundary']
    expected={key:{tag for tag,x in record['actions'].items() if x['panel']['marks']}
              for key,record in full.items()}
    assert {key:set(d['actions']) for key,d in runs.items()}=={k:v for k,v in expected.items() if v}
    widths={'panel':568,'narrow':480,'559':559,'560':560}
    measured={w:[] for w in widths}
    for key,rerun in runs.items():
        prior=full[key]
        assert prior['revision']==rerun['revision'] and prior['graph']==rerun['graph']
        for tag,x in rerun['actions'].items():
            old=prior['actions'][tag]
            probe(rerun,old['path'],True)
            assert old['trail']==x['trail'] and old['log']==x['log']
            for field in ('panel','narrow','back'):
                same(old[field],x[field],True)
            for field,width in widths.items():
                row=x[field]
                same(old['panel'],row)
                fits(row)
                assert row['size']==[width,320] and row['renderer']=='webgl'
                assert row['marks']==old['panel']['marks']
                assert row['edge']==[width<560]*len(row['marks'])
                measured[field].append(row)
    counts={str(width):metrics(measured[tag]) for tag,width in widths.items()}
    assert all(v['count']==231 for v in counts.values())
    return counts


def clearance(data):
    from echofoil_story_clearance import CASES,measure
    observed={tag:(raw['revision'],x) for raw in data['after']['webgl'].values()
              for tag,x in raw['actions'].items()}
    centred,corner=(data['clearance'][k] for k in ('centre','r3'))
    assert set(CASES)==set(centred)==set(corner)
    wrapped={tag for tag,(_,x) in observed.items() if any(g<0 for g in x['narrow']['markSpace'])}
    assert wrapped=={tag for tag,v in corner.items() if v['width']==480}
    pairs=[]
    for tag,label in CASES.items():
        revision,x=observed[tag]
        before,after=centred[tag],corner[tag]
        marked={x['panel']['branches'][k]:step for k,step,*_ in x['panel']['marks']}
        for r in (before,after):
            assert r['revision']==revision and r['label']==label and r['step']==marked[label]
            assert r['pixels']==measure(r) and r['pixels']['ink']==35
        a,b=(r['pixels']['distanceSquared'] for r in (before,after))
        if tag in wrapped:
            assert a<=2 and b>=16
        else:
            assert before['width']==after['width']==1120 and a==b and b>=8
        pairs.append(dict(id=tag,button=label,width=after['width'],centred=round(a**.5,2),r3=round(b**.5,2)))
    return pairs


def report(data,folder):
    prior=unpack(PREVIOUS)['after']['webgl']
    scores={}
    for side in STAGES:
        items,scores[side]=verify_stage(data[side],prior,side=='after')
        assert items==read(folder/'outcomes.json')
    assert len({tuple(r['sequence']) for r in items})==528
    for key in NAMES.values():
        for mode in MODES:
            a,b=(data[s][mode][key] for s in STAGES)
            assert a['revision']!=b['revision']
            for tag,x in a['actions'].items():
                y=b['actions'][tag]
                assert x['log']==y['log'] and x['trail']==y['trail']
                for field in ('panel','back','narrow'):
                    if field in x:
                        same(x[field],y[field],True)
    return dict(scores=scores,photos=gallery(data,items,folder),boundary=boundary(data),clearance=clearance(data),
        observations=digest(folder/'observations.json.gz'),outcomes=digest(folder/'outcomes.json'),
        manifest=digest(folder/'manifest.json'),repeats=digest(folder/'repeats.json'))


def archive(folder,out):
    data=load(folder)
    items,_=verify_stage(data['after'],unpack(PREVIOUS)['after']['webgl'],True)
    out.mkdir(parents=True,exist_ok=True)
    write(out/'outcomes.json',items)
    write(out/'manifest.json',[r for r in items if 'before' in r and r['id'] not in REPEATS])
    write(out/'repeats.json',[r for r in items if r['id'] in REPEATS])
    for item in items:
        if 'before' not in item:
            continue
        for side in STAGES:
            filename=REPEATS.get(item['id'],item['slug'])+'.jpg'
            source=folder/side/'webgl'/filename
            if item['id'] in REPEATS and side=='before' and (folder/side/'repeat'/filename).exists():
                source=folder/side/'repeat'/filename
            copyfile(source,out/item[side])
    raw=json.dumps(data,separators=(',',':'),ensure_ascii=False).encode()
    (out/'observations.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    write(out/'report.json',report(data,out))


def verify(out=ROOT):
    result=report(unpack(out),out)
    assert result==read(out/'report.json')
    print('Verified',len(result['photos']),'pairs',result['scores']['after'])
    return result


def live(url,folder,mode='webgl'):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    jobs=[job for job in order()[CLOUD] if job['id'] in REPEATS or job['photo']]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        raw=inspect(browser,url,CLOUD,mode,folder,jobs)
    levels={}
    for job in jobs:
        panel=probe(raw,job,True)
        levels[REPEATS.get(job['id'],'fresh')]=dict(panel['objects']['bellows'],marks=panel['marks'])
    return levels


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('archive','verify'),nargs='?',default='verify')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    p.add_argument('--out',type=Path,default=ROOT)
    args=p.parse_args()
    if args.action=='archive':
        archive(args.folder,args.out)
    verify(args.out)
