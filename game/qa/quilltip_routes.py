"""Coil Market. Replay both teams and test the Market walk close to the seal."""
import argparse
from math import atan2
import json
from pathlib import Path
import sealcut_routes as prior
from sealcut_routes import samples as original_samples

gate=prior.gate
WORK=gate.ARCHIVE.parents[2]/'.local-check/quilltip-routes'
OUT=gate.ARCHIVE/'quilltip/routes'
for helper in (prior,gate,gate.sky,gate.reed,gate.reed.pin,gate.reed.old,gate.reed.gf,gate.reed.market,gate.reed.market.old):
    helper.WORK=WORK
prior.OUT=OUT


# Market walk camera indices. Crouching has two 60 Hz steps per standing step.
STEPS={(False,False):(474,475,476),(False,True):(939,941,943),
       (True,False):(82,83,84,85),(True,True):(163,165,167,168)}


def frames():
    camera=json.loads(gate.reed.old.archived('camera'))
    poses={}
    for run in camera['runs']:
        reverse,low=run['reverse'],run['crouch']
        direction='reverse' if reverse else 'forward'
        for tick in STEPS[reverse,low]:
            _,x,y,z,_,_=run['frames'][tick-1]
            x,z=round(x,4),round(z,4)
            assert y==0 and 52.85<=x<=53.075 and z==-11.36
            poses[direction+'/'+str(tick)]=dict(x=x,y=y,z=z,crouching=low,
                yaw=atan2(48.75-x,-9.95-z))
    assert len(poses)==14
    return poses


def samples(book):
    queries=original_samples(book)
    visits=frames()
    for s in book['rows']:
        if s['src']!='c1' or not s['name'].startswith('letter-gate-'):
            continue
        pose=prior.posekey(s)
        reference=queries[pose]
        # Keep each measured rival where they stood. Follow the wall with
        # the wall-facing bearing used to inspect the seal at steps 474-476.
        for frame,camera in visits.items():
            if s['low']==camera['crouching']:
                queries[frame+'/'+pose]=dict(reference,camera=dict(reference['camera'],**camera))
    assert len(queries)==304+14*18
    return queries


PREVIOUS=gate.ARCHIVE/'sealcut/routes'


def verify_routes(packages,posts):
    previous=prior.read(PREVIOUS/'routes.json.gz')
    ref=previous['packages']['after']
    assert packages['before']==ref
    assert posts['before']==previous['posts']['after']
    other=packages['after']
    # Both private and final stamp designs add two triangles. Pin the final layout.
    assert other['mapRevision']=='edff7fba508b72582b1fc3392ae3b66c17809d6db1fbe48f31dee231448505c9'
    for k in ('shoulder','crossing','canonicalRooms'):
        assert ref[k]==other[k]
    for k in ('body','active'):
        assert ref['replay'][k]==other['replay'][k]
    for stage,meta in packages.items():
        assert meta['triangles']==(125217 if stage=='before' else 125219)
        for item,suffix in [('depth',''),('reedtip','-wide')]:
            fit=gate.archived('skythread/routes/fit'+suffix)
            assert gate.digest(dict(fit,triangles=meta['triangles']))==meta['replay'][item]
        assert gate.digest(posts[stage])==meta['replay']['post']
    assert dict(posts['after'],other=posts['before']['other'])==posts['before']
    retained=gate.read(PREVIOUS/'comparison.json')['retained']
    assert gate.routes_proof(packages)==retained['travel']
    return dict(retained,triangles={k:p['triangles'] for k,p in packages.items()})


def previous_renders(part):
    original=prior.read(PREVIOUS/f'before-{part}.json.gz')
    changes=prior.read(PREVIOUS/f'after-{part}.json.gz')
    assert prior.digest(original)==changes['base']
    rendered={k:dict(v,**changes['changes'][k]) for k,v in original['masks'].items()}
    assert prior.digest(dict(original,masks=rendered,revision=changes['revision']))==changes['full']
    return rendered


def visibility(part,versions,book,outcomes):
    first,second=prior.readings(part)
    assert first['poses']==second['poses']==prior.digest(samples(book))
    assert [first['revision'],second['revision']]==[versions[stage]['revision'] for stage in prior.STAGES]
    result={}
    controls=previous_renders(part)
    for m,rows in second['masks'].items():
        earlier=first['masks'][m]
        assert len(rows)==556 and rows.keys()==earlier.keys()
        assert all(earlier[k]==v for k,v in controls[m].items())
        changes={}
        for k,v in rows.items():
            old=earlier[k]
            assert old.keys()==v.keys()
            changed={q for q in old if old[q]!=v[q]}
            assert changed<={'onBody','onBodyDelta','colourSupportHash','colourDeltaHash'},(k,changed)
            assert bool(v['onBody'])==bool(old['onBody'])
            if m!='smooth':
                assert not changed.intersection({'colourSupportHash','onBody'})
            if m=='canvas':
                assert not changed
            assert abs(v['onBody']-old['onBody'])<=1
            if old['onBody']!=v['onBody']:
                changes[k]=[old['onBody'],v['onBody']]
        record=result[m]=dict(changed=sum(rows[k]!=earlier[k] for k in rows),counts=changes)
        groups={'clear':[k for k,v in outcomes.items() if v],
                'blocked':[k for k,v in outcomes.items() if not v]}
        for p in ('fixed','forward','reverse'):
            groups[p]=[k for k in rows if k.startswith(p+'/')]
        for group,keys in groups.items():
            visible=[k for k in keys if rows[k]['onBody']]
            assert len(visible)==(5 if group=='blocked' else len(keys))
            record[group]=dict(samples=len(keys),visible=len(visible),
                minimum=min((rows[k]['onBody'],k) for k in visible))
        motion=record['motion']={}
        for name in frames():
            visit=[k for k in rows if k.startswith(name+'/')]
            assert len(visit)==18
            diff=[rows[k]['onBody']-earlier[k]['onBody'] for k in visit]
            motion[name]=dict(minimum=min(rows[k]['onBody'] for k in visit),
                contrastCountDelta=[min(diff),max(diff)],
                changed=sum(rows[k]!=earlier[k] for k in visit))
    assert set(result)==set(prior.tw.MODES)
    return dict(poses=first['poses'],floors=first['floors'],chrome=first['chrome'],controls=result)


# Bind the local variant to the original runner without editing its source.
prior.samples=samples
prior.visibility=visibility
prior.verify_routes=verify_routes


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=(*prior.STAGES,'seal','verify'))
    parser.add_argument('--publication',type=Path)
    parser.add_argument('--url')
    parser.add_argument('--only',choices=('native','scenes','legacy',*prior.PARTS))
    args=parser.parse_args()
    if args.task in prior.STAGES:
        stage=args.task
        name,port=('sealcut',5081) if stage=='before' else ('quilltip',7258)
        pub=(args.publication or WORK.parent/(name+'-live')).resolve()
        url=args.url or f'http://127.0.0.1:{port}'
        if args.only in (None,'native'):
            prior.native(stage,pub)
        if args.only in (None,'scenes'):
            prior.scenes(stage,pub)
        if args.only in (None,'legacy'):
            gate.browser(stage,url)
        for part in prior.PARTS:
            if args.only in (None,part):
                prior.capture(stage,url,part)
    else:
        prior.check(args.task=='seal')
