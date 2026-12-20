"""Replay the market routes with the two rooftop stories on the wall."""
import argparse
from pathlib import Path
import quilltip_routes as base
from quilltip_routes import prior, gate, samples, frames

WORK=gate.ARCHIVE.parents[2]/'.local-check/nightpost-routes'
OUT=gate.ARCHIVE/'nightpost/routes'
for helper in (prior,gate,gate.sky,gate.reed,gate.reed.pin,gate.reed.old,gate.reed.gf,gate.reed.market,gate.reed.market.old):
    helper.WORK=WORK
prior.OUT=OUT
PREVIOUS=gate.ARCHIVE/'quilltip/routes'
base.PREVIOUS=PREVIOUS
previous_renders=base.previous_renders

def verify_routes(packages,posts):
    previous=prior.read(PREVIOUS/'routes.json.gz')
    ref=previous['packages']['after']
    assert packages['before']==ref
    assert posts['before']==previous['posts']['after']
    other=packages['after']
    atlas=gate.read(OUT.parent/'atlas.json')['sectors']['tokyo']
    assert other['mapRevision']==atlas['after']!=atlas['before']==ref['mapRevision']
    for k in ('shoulder','crossing','canonicalRooms'):
        assert ref[k]==other[k]
    for k in ('body','active'):
        assert ref['replay'][k]==other['replay'][k]
    for stage,meta in packages.items():
        assert meta['triangles']==(125219 if stage=='before' else 125554)
        for item,suffix in [('depth',''),('reedtip','-wide')]:
            fit=gate.archived('skythread/routes/fit'+suffix)
            assert gate.digest(dict(fit,triangles=meta['triangles']))==meta['replay'][item]
        assert gate.digest(posts[stage])==meta['replay']['post']
    assert dict(posts['after'],other=posts['before']['other'])==posts['before']
    retained=gate.read(PREVIOUS/'comparison.json')['retained']
    assert gate.routes_proof(packages)==retained['travel']
    return dict(retained,triangles={k:p['triangles'] for k,p in packages.items()})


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
            # The buildings behind the target can change the contrast along its edge.
            # Preserve every visible body, its footprint and all depth results.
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
        name,port=('quilltip',5081) if stage=='before' else ('nightpost',7261)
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
