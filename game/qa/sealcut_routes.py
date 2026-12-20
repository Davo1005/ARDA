"""Coil Market. Keep the market, workshop and counter controls while isolating the letter."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
import gillmark_routes as gate
import twinfoil_routes as tw
from foilmark_routes import model, question
from tiller_views import OPEN, LOAD, read, store, digest

WORK=gate.ARCHIVE.parents[2]/'.local-check/sealcut-routes'
OUT=gate.ARCHIVE/'sealcut/routes'
QA=gate.QA
for helper in (gate,gate.sky,gate.reed,gate.reed.pin,gate.reed.old,gate.reed.gf,gate.reed.market,gate.reed.market.old):
    helper.WORK=WORK

def native(stage,game):
    gate.routes(stage,game)
    # Both publications postdate Gillmark’s post trim. Ask the original
    # geometry verifier to require the open side on both copies.
    def actual(*args):
        assert '--import' not in args
        if args[0]=='node' and args[1]==QA/'skythread_routes.mjs':
            args=(*args,'expect-clear')
        gate.run(*args)
    gate.sky.run=actual
    try:
        gate.sky.coil('published-'+stage,game)
    finally:
        gate.sky.run=gate.run
    d=gate.paths(stage)
    gate.run('node',QA/'gillmark_routes.mjs',game,d/'post.json')


def scenes(stage,game):
    d=WORK/('actors-'+stage)
    d.mkdir(parents=True,exist_ok=True)
    project=(QA/'sunplume_routes.csproj').read_text().replace('sunplume_routes.cs','sealcut_routes.cs')
    project=project.replace('<Compile Include="','<Compile Include="'+QA.as_posix()+'/')
    path=d/'Test.csproj'
    path.write_bytes(project.encode())
    gate.run('dotnet','build',path,'-c','Release','--artifacts-path',d/'obj','-o',d/'bin',
             '-p:GameDir='+str(game),'-v:q')
    gate.run('dotnet',d/'bin/BotNavigationChecks.dll',game,d/'figures.json')

STAGES=('before','after')
PARTS=('equipped','bare')


def posekey(s):
    return f"{s['name']}/{s['src']}/"+''.join('C' if s[k] else 'S' for k in ('low','targetLow'))


def samples(book):
    views={}
    for s in book['rows']:
        src,dst=s['src'],s['dst']
        roster=s['roster']
        key=posekey(s)
        cam=model(roster[src])
        views[key]=question(roster,cam,dst,4500,{})
        if s['name'].startswith('letter') and src=='c1':
            # Direct controls keep the published gate or shelter camera and
            # the same target at the wall. Do not fire an extra shot.
            left=s['name'].startswith('letter-gate')
            camera=dict(cam,x=53.075 if left else 48.75,z=-11.36,yaw=-1.5707963267948966 if left else 0)
            views['fixed/'+key]=question(roster,camera,dst,4500,{})
    assert len(views)==304
    return views


def capture(stage,url,part='equipped'):
    folder=WORK/('actors-'+stage)
    book=gate.read(folder/'figures.json')
    queries=samples(book)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
        if part=='bare':
            page.route('**/loadout-model.js*',lambda route:tw.f.hook(route,'body'))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'tokyo')
        page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
        assert revision==book['mapRevision']
        points=[[p[k] for k in ('x','z')] for q in queries.values()
                for p in (q['camera'],next(r for r in q['actors'] if r['id']==q['target']))]
        floors=page.evaluate("""pts=>pts.map(([x,z])=>[x,z,view.floorAt(x,z),view.floorAt.heightAt(x,z),
            view.layout.blocks.some(b=>Math.abs(x-b.x)<.45+b.w/2-1e-6 && Math.abs(z-b.z)<.45+b.d/2-1e-6)])""",points)
        assert all(not p[-1] for p in floors)
        result=dict(revision=revision,chrome=browser.version,poses=digest(queries),floors=digest(floors),masks={})
        for engine,mode in tw.MODES.items():
            tw.f.prepare(page,mode if engine!='canvas' else '800-off')
            if engine=='canvas':
                page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",tw.f.SOFTWARE)
            readings=result['masks'][engine]=tw.f.distinct(page,queries)
            print(stage,part,engine,len(readings),'visible',sum(bool(r['body']) for r in readings.values()),flush=True)
        page.close()
    store(folder/(part+'.json.gz'),result)


BASE=gate.ARCHIVE/'gillmark/routes'


def verify_routes(packages,posts):
    old=gate.read(BASE/'comparison.json')
    original=old['packages']['after']
    reference=gate.read(BASE/'posts.json')['after']
    # The independent opening and movement records retain each build's identity.
    # Gillmark checks the old raw route stamps after changing only those IDs.
    assert gate.routes_proof(packages)==old['travel']
    for stage,meta in packages.items():
        assert all(meta[k]==original[k] for k in ('shoulder','crossing'))
        assert all(meta['replay'][k]==original['replay'][k] for k in ('active','body'))
        assert meta['triangles']==(125215 if stage=='before' else 125217)
        for item,suffix in [('depth',''),('reedtip','-wide')]:
            fit=gate.archived('skythread/routes/fit'+suffix)
            assert gate.digest(dict(fit,triangles=meta['triangles']))==meta['replay'][item]
        assert meta['canonicalRooms']==original['roomSha256']
        assert gate.digest(posts[stage])==meta['replay']['post']
        assert dict(posts[stage],other=reference['other'])==reference
    assert packages['before']['mapRevision']!=packages['after']['mapRevision']
    g=old['geometry']['allNative']['fit']
    assert g['+']==11564 and g['X']==g['-']==0
    return dict(travel=old['travel'],aperture=old['aperture'],historicalHits={k:dict(count=v['total'],minimum=v['minAfter']) for k,v in old['visibility']['accepted'].items()},
                intersections=g)


def record():
    OUT.mkdir(parents=True,exist_ok=True)
    old=gate.read(BASE/'comparison.json')['packages']['after']
    packages={}
    posts={}
    for stage in STAGES:
        meta=packages[stage]=gate.stamp(stage)
        folder=gate.paths(stage)
        room=(folder/'room.json').read_bytes()
        for k in ('server','mapRevision'):
            assert room.count(meta[k].encode())==1
            room=room.replace(meta[k].encode(),old[k].encode(),1)
        meta['canonicalRooms']=gate.sha(room)
        meta['triangles']=gate.read(folder/'depth.json')['triangles']
        posts[stage]=gate.read(folder/'post.json')
        book=gate.read(WORK/('actors-'+stage)/'figures.json')
        # The order of the roster drives the actor draw order.
        raw=json.dumps(book,separators=(',',':')).encode()
        (OUT/f'{stage}-figures.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    verify_routes(packages,posts)
    store(OUT/'routes.json.gz',dict(packages=packages,posts=posts))
    for part in PARTS:
        a,b=[read(WORK/('actors-'+s)/(part+'.json.gz')) for s in STAGES]
        assert a['poses']==b['poses'] and a['floors']==b['floors'] and a['chrome']==b['chrome']
        store(OUT/f'before-{part}.json.gz',a)
        delta={m:{k:v for k,v in rows.items() if v!=a['masks'][m][k]} for m,rows in b['masks'].items()}
        store(OUT/f'after-{part}.json.gz',dict(revision=b['revision'],base=digest(a),full=digest(b),changes=delta))


def readings(part):
    a=read(OUT/f'before-{part}.json.gz')
    diffs=read(OUT/f'after-{part}.json.gz')
    assert digest(a)==diffs['base']
    b=dict(a,revision=diffs['revision'],masks={k:dict(v,**diffs['changes'][k])for k,v in a['masks'].items()})
    assert digest(b)==diffs['full']
    return a,b


def figures(versions):
    books=[read(OUT/f'{stage}-figures.json.gz') for stage in STAGES]
    for stage,book in zip(STAGES,books):
        assert book['mapRevision']==versions[stage]['revision'] and book['server']==versions[stage]['server']
    rows=books[0]['rows']
    assert len(rows)==232 and rows==books[1]['rows']
    assert {v['name'] for v in rows if not v['sight']}=={'east-post','west-post','kitchen-wall','lane-wall'}
    outcomes={posekey(v):v['recipient'] for v in rows}
    assert len(outcomes)==232 and sum(bool(r) for r in outcomes.values())==200
    for s in rows:
        assert s['sight']==s['reaches']==(s['first'] is None)
        assert s['recipient']==(s['dst'] if s['sight'] else None)
        assert len(s['roster'])==16 and s['roster'][s['src']]['crouching']==s['low']
        assert s['roster'][s['dst']]['crouching']==s['targetLow']
    return books[0],outcomes


def visibility(part,versions,book,outcomes):
    first,second=readings(part)
    assert first['poses']==second['poses']==digest(samples(book))
    assert [first['revision'],second['revision']]==[versions[stage]['revision'] for stage in STAGES]
    result={}
    for m,rows in second['masks'].items():
        prior=first['masks'][m]
        assert len(rows)==304 and rows.keys()==prior.keys()
        changes={}
        for k,v in rows.items():
            old=prior[k]
            assert old.keys()==v.keys()
            changed={q for q in old if old[q]!=v[q]}
            assert changed<={'onBody','onBodyDelta','colourSupportHash','colourDeltaHash'},(k,changed)
            assert bool(v['onBody'])==bool(old['onBody'])
            if m!='smooth':
                assert not changed.intersection({'colourSupportHash','onBody'})
            if m=='canvas':
                assert not changed
            assert abs(v['onBody']-old['onBody'])<=2
            if old['onBody']!=v['onBody']:
                changes[k]=[old['onBody'],v['onBody']]
        record=result[m]=dict(changed=sum(rows[k]!=prior[k] for k in rows),counts=changes)
        for group,keys in [('clear',[k for k,v in outcomes.items() if v]),
                           ('blocked',[k for k,v in outcomes.items() if not v]),
                           ('fixed',[k for k in rows if k.startswith('fixed/')])]:
            visible=[k for k in keys if rows[k]['onBody']]
            assert len(visible)==(5 if group=='blocked' else len(keys))
            record[group]=dict(samples=len(keys),visible=len(visible),
                minimum=min((rows[k]['onBody'],k) for k in visible))
    assert set(result)==set(tw.MODES)
    return dict(poses=first['poses'],floors=first['floors'],chrome=first['chrome'],controls=result)


def report():
    data=read(OUT/'routes.json.gz')
    packages,posts=data['packages'],data['posts']
    for stage in STAGES:
        assert packages[stage]['replay']['post']==gate.digest(posts[stage])
    legacy=verify_routes(packages,posts)
    versions={s:dict(server=m['server'],revision=m['mapRevision']) for s,m in packages.items()}
    book,outcomes=figures(versions)
    readings={p:visibility(p,versions,book,outcomes) for p in PARTS}
    assert readings['equipped']['poses']==readings['bare']['poses']
    return dict(builds=versions,retained=legacy,shots=dict(accepted=len(outcomes),
        targets=sum(bool(v) for v in outcomes.values()),blocked=sum(v is None for v in outcomes.values())),
        masks=readings,sha256={f.name:sha256(f.read_bytes()).hexdigest() for f in sorted(OUT.glob('*.json.gz'))})


def check(write=False):
    target=OUT/'comparison.json'
    if write:
        record()
    summary=report()
    if write:
        target.write_bytes((json.dumps(summary,indent=2)+'\n').encode())
    assert json.loads(json.dumps(summary))==gate.read(target)
    print('Verified 1,312 bot legs, 90,688 moving-room trials and 232 additional shots with both actor passes.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=(*STAGES,'seal','verify'))
    parser.add_argument('--publication',type=Path)
    parser.add_argument('--url')
    parser.add_argument('--only',choices=('native','scenes','legacy',*PARTS))
    args=parser.parse_args()
    if args.task in STAGES:
        stage=args.task
        name,port=('reedwax',5081) if stage=='before' else ('sealcut',7257)
        pub=(args.publication or WORK.parent/(name+'-live')).resolve()
        url=args.url or f'http://127.0.0.1:{port}'
        if args.only in (None,'native'):
            native(stage,pub)
        if args.only in (None,'scenes'):
            scenes(stage,pub)
        if args.only in (None,'legacy'):
            gate.browser(stage,url)
        for part in PARTS:
            if args.only in (None,part):
                capture(stage,url,part)
    else:
        check(args.task=='seal')
