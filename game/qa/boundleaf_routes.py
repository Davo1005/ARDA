"""Boundleaf. Verify physical and visual cover on both sides of the Cinder rack."""
import argparse
from hashlib import sha256
from pathlib import Path
import json
import math
import subprocess
import gzip

import airwave_routes as rack
from tiller_views import read, digest, store
from foilmark_routes import ray_key

PREVIOUS=rack.OUT
WORK=rack.WORK=rack.WORK.parent/'boundleaf-routes'
OUT=rack.OUT=PREVIOUS.parents[1]/'boundleaf/routes'
STAGES=rack.STAGES


def run(stage,pub,url):
    rack.room(stage,pub)
    rack.shelf(stage,pub)
    rack.geometry(stage,pub)
    survey(stage,pub)
    for part in rack.PARTS:
        rack.capture(stage,url,part)


def survey(stage,pub):
    folder=WORK/stage
    subprocess.run(['node',rack.qa/'boundleaf_routes.mjs',pub,folder/'rack/rack.json',folder/'sweep.json'],check=True)


def previous(part):
    rack.tw.OUT=PREVIOUS
    return rack.tw.load_pass('after',part)


def archive():
    OUT.mkdir(parents=True,exist_ok=True)
    baseline=rack.package('before')
    assert baseline==read(PREVIOUS/'after.json.gz')
    candidate=rack.package('after')
    # Reuse the existing shelf replay and actor controls. Keep the native
    # candidate intact so that the next comparison can use these route IDs.
    raw=json.dumps(candidate,separators=(',',':')).encode()
    (OUT/'after.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    store(OUT/'openings.json.gz',rack.load(WORK/'openings.json'))
    store(OUT/'survey.json.gz',dict(native=digest(baseline),
        scans={s:rack.load(WORK/s/'sweep.json')for s in STAGES}))
    for part in rack.PARTS:
        a,b=[read(WORK/s/(part+'.json.gz')) for s in STAGES]
        assert a==previous(part)
        for key in ('chrome','poses','floors'):
            assert a[key]==b[key]
        changed={}
        for mode,rows in b['masks'].items():
            first=a['masks'][mode]
            assert first.keys()==rows.keys()
            changed[mode]={k:v for k,v in rows.items() if v!=first[k]}
        store(OUT/f'after-{part}.json.gz',dict(base=digest(a),revision=b['revision'],
            rows=changed,full=digest(b)))


def load_pass(part):
    a=previous(part)
    d=read(OUT/f'after-{part}.json.gz')
    assert digest(a)==d['base']
    masks={mode:dict(x,**d['rows'][mode])for mode,x in a['masks'].items()}
    b=dict(a,revision=d['revision'],masks=masks)
    assert digest(b)==d['full']
    return a,b


def native(records):
    early,last=records.values()
    book=last['rack']
    assert dict(early['rack'],mapRevision=book['mapRevision'],server=book['server'])==book
    visits=book['visits']
    assert len(book['roster'])==16 and len(visits)==48 and sum(v['ticks']for v in visits)==21145
    assert all(v['contacts']==0 for v in visits)
    for who in book['roster']:
        assert [v['goal'] for v in visits if v['id']==who]==[dict(x=4,z=z) for z in [28,25,28]]
    distances=[math.hypot(v['end']['x']-4,v['end']['z']-v['goal']['z']) for v in visits]
    assert max(distances)<.15
    runs=book['runs']
    block=book['block']
    assert block==dict(x=4.1,z=26.6,w=3.5,d=.36,h=2.2)
    assert len(runs)==8
    gaps=[]
    for run in runs:
        assert len(set(f['actor']['wallContactSequence']for f in run['frames']))==1
        for f in run['frames']:
            p=f['actor']
            assert f['sight'] and p['grounded'] and p['crouching']==run['low']
            gaps.append(1000*((p['z']-block['z'])*run['side']-block['d']/2-.45))
    assert len(gaps)==628 and min(gaps)>18
    a,b=early['art'],last['art']
    assert a['lo']==b['lo'] and a['hi']==b['hi']
    assert a['transforms']!=b['transforms'] and a['source']!=b['source']
    assert a['steps']==b['steps']==628
    rays=book['rays']
    assert len(rays)==len({ray_key(r)for r in rays})==216
    previously={}
    clear=0
    for shot,old,new in zip(rays,a['shot'],b['shot'],strict=True):
        open_line=shot['mm']>0
        assert shot['sight']==shot['reaches']==open_line
        assert shot['recipient']==(shot['target'] if open_line else None)
        if open_line:
            assert shot['entry'] is shot['hit'] is old is new is None
            clear+=1
            continue
        assert abs(shot['entry']-shot['hit'])<1e-6
        assert new and new[0]=='cinder-endpaper-marbling'
        assert new[3]>=shot['entry']-1e-6
        if old is None:
            key=shot['side']
            previously[key]=previously.get(key,0)+1
    assert previously==dict(north=16,south=16,east=16,west=16,seam=8)
    assert clear==96 and sum(bool(s)for s in b['shot'])==120
    # North and south at 180 mm inward designate the same centre line.
    unique={digest({k:v for k,v in r.items() if k not in ('side','mm')}) for r in rays}
    assert len(unique)==208
    return dict(legs=len(visits),ticks=sum(v['ticks']for v in visits),contacts=0,
                reachedWithinMm=round(max(distances)*1000,4),passes=len(runs),closeTicks=len(gaps),
                clearanceMm=round(min(gaps),4),shots=len(rays),distinct=len(unique),hits=clear,blocked=120,
                unmarked=0,closed=72,gapBySide=previously,box=[b['lo'],b['hi']])


def sweep(records):
    both=read(OUT/'survey.json.gz')
    assert digest(records['before'])==both['native']
    grids={}
    for stage,v in records.items():
        tape=both['scans'][stage]
        assert tape['revision']==v['rack']['mapRevision'] and tape['count']==v['art']['count']
        assert len(tape['samples'])==40
        grids[stage]={}
        for k,spans in tape['samples'].items():
            hi=180 if k.startswith('seam/') else -1
            points=set()
            for lo,end in spans:
                assert -180<=lo<=end<=hi
                points.update(range(lo,end+1))
            grids[stage][k]=points
    prior,last=grids.values()
    assert prior.keys()==last.keys()
    assert all(last[name]<=prior[name] for name in prior)
    results={}
    for side in ('north','south','east','west','seam'):
        keys=[k for k in prior if k.startswith(side+'/')]
        assert len(keys)==8
        results[side]={s:sum(len(g[k])for k in keys)for s,g in grids.items()}
    assert sum(map(len,prior.values()))==3188 and not any(last.values())
    return dict(total=14408,outside=5760,inside=8648,misses=results,
        gaps={s:sum(len(g)for g in grid.values()) for s,grid in grids.items()})


def view_summary(a,b,keys):
    footprint=sum(a[k]['bodyHash']!=b[k]['bodyHash'] for k in keys)
    changed=sum(a[k]!=b[k] for k in keys)
    result=dict(samples=len(keys),visible=sum(bool(b[k]['onBody']) for k in keys),
        minimum=min(b[k]['onBody'] for k in keys),changedReadings=changed,
        changedFootprints=footprint,changedPixelCounts=sum(a[k]['body']!=b[k]['body'] for k in keys),
        colourOnly=changed-footprint)
    for name,metric in [('coverageWorst','body'),('worst','onBody')]:
        assert all(a[k][metric] for k in keys)
        key=min(keys,key=lambda k:(b[k][metric]/a[k][metric],k))
        result[name]=dict(key=key,before=a[key][metric],after=b[key][metric],
            retainedPercent=round(100*b[key][metric]/a[key][metric],4))
    return result


def groups(baseline,keys):
    clear,blocked,seam,edges,prior=[],[],[],[],[]
    for ray,hit in zip(baseline['rack']['rays'],baseline['art']['shot'],strict=True):
        key=ray_key(ray)
        if ray['recipient']:
            clear.append(key)
        else:
            blocked.append(key)
            if hit:
                prior.append(key)
            elif ray['side']=='seam':
                seam.append(key)
            else:
                edges.append(key)
    moving={label:[k for k in keys if k.startswith('pass/') and k.endswith('/'+label)]
            for label in ('current','shown')}
    assert len(clear)==96 and len(blocked)==120 and len(seam)==8 and len(edges)==64 and len(prior)==48
    assert all(len(g)==104 for g in moving.values())
    return dict(clear=clear,blocked=blocked,seam=seam,edges=edges,prior=prior,**moving)


def visibility(part,versions,baseline):
    a,b=load_pass(part)
    assert [a['revision'],b['revision']]==[v['revision'] for v in versions.values()]
    assert a['masks'].keys()==b['masks'].keys()==rack.tw.MODES.keys()
    report={}
    for mode,rows in b['masks'].items():
        old=a['masks'][mode]
        assert rows.keys()==old.keys() and len(rows)==512
        shelf=[k for k in rows if k.startswith('shelf/')]
        assert len(shelf)==88 and all(old[k]==rows[k] for k in shelf)
        colours=[k for k in rows if rows[k]!=old[k] and rows[k]['bodyHash']==old[k]['bodyHash']]
        assert all({f for f in old[k] if rows[k][f]!=old[k][f]} <=
                   {'onBody','onBodyDelta','colourDeltaHash','colourSupportHash'} for k in colours)
        data=report[mode]=dict(samples=512,changedReadings=sum(old[k]!=rows[k] for k in rows),
            changedFootprints=sum(old[k]['bodyHash']!=rows[k]['bodyHash'] for k in rows),
            colourOnly=len(colours),changedPixelCounts=sum(old[k]['body']!=rows[k]['body'] for k in rows),shelf={})
        for family in ('current','shown'):
            hits=[k for k in shelf if '/14/' in k
                  and k.endswith('/'+family) and k.split('/')[-2] in ('0','50')]
            assert len(hits)==8
            data['shelf'][family]={k:rows[k]['onBody'] for k in hits}
            if part=='bare' and family=='shown':
                assert not any(data['shelf'][family].values())
        for group,keys in groups(baseline,rows).items():
            data[group]=view_summary(old,rows,keys)
        hidden=sorted(k for k in rows if old[k]['onBody'] and not rows[k]['onBody'])
        assert all(k.startswith(('north/-180/','south/-180/')) for k in hidden)
        data['hidden']=hidden
        assert data['shown']['changedFootprints']==data['current']['changedFootprints']==0
        for expected in ('clear','current','shown'):
            assert data[expected]['visible']==data[expected]['samples']
    return dict(poses=b['poses'],floors=b['floors'],chrome=b['chrome'],controls=report)


def verify(write=False):
    records=dict(before=read(PREVIOUS/'after.json.gz'),after=read(OUT/'after.json.gz'))
    versions={stage:rack.build(v)for stage,v in records.items()}
    assert versions['before']==rack.load(PREVIOUS/'comparison.json')['builds']['after']
    assert versions['after']['revision']=='33336ba5c42823dd913deffd28273b79627fbc970ca643dcd6d4149458c63527'
    assert versions['after']['marbling']=='668232ace08be4ea9a940e3389c41936e79277063d8c7e4dacfef0c43845d1e3'
    masks={k:visibility(k,versions,records['before']) for k in rack.PARTS}
    for key in ('poses','floors','chrome'):
        assert masks['equipped'][key]==masks['bare'][key]
    groups_all=[v for pass_ in masks.values() for v in pass_['controls'].values()]
    coverage={k:sum(v[k] for v in groups_all)for k in ('samples','changedFootprints','changedPixelCounts','colourOnly')}
    coverage['hidden']=sum(len(v['hidden']) for v in groups_all)
    for name in ('clear','blocked','current','shown','edges','seam'):
        coverage[name]=dict(samples=sum(v[name]['samples']for v in groups_all),
                            visible=sum(v[name]['visible']for v in groups_all),
                            minimum=min(v[name]['minimum']for v in groups_all))
    result=dict(builds=versions,visits=native(records),shelf=rack.check_library(records),
                openings=rack.check_openings(versions),sweep=sweep(records),masks=masks,coverage=coverage,
                sha256={p.name:sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.glob('*.json.gz'))})
    target=OUT/'comparison.json'
    if write:
        target.write_bytes((json.dumps(result,indent=2)+'\n').encode())
    assert rack.load(target)==result
    print('Verified 48 bot legs, 628 close steps, 96 clear shots and 120 stops.')
    print('Measured gaps closed in all 72 earlier cases. Verified 4,096 paired views and 14,408 diagnostic rays.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('capture','verify'))
    parser.add_argument('--before',type=Path,default=WORK.parent/'airwave-live')
    parser.add_argument('--after',type=Path,default=WORK.parent/'boundleaf-live')
    parser.add_argument('--baseline-url',default='http://127.0.0.1:5081')
    parser.add_argument('--candidate-url',default='http://127.0.0.1:7263')
    args=parser.parse_args()
    if args.mode=='capture':
        pubs=[args.before.resolve(),args.after.resolve()]
        for stage,pub,url in zip(STAGES,pubs,[args.baseline_url,args.candidate_url]):
            run(stage,pub,url)
        rack.opening(*pubs)
        archive()
    verify(args.mode=='capture')
