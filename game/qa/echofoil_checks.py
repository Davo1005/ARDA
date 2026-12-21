"""Verify Turnleaf and Echofoil with the public releases and native room clocks."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

import turnleaf_checks as history
from turnleaf_checks import (
    BOTH, HERE, benchmark, bridge, entrances, log_trip, prior, read, release, save,
    sync_playwright, tools, trips, pier, digest, WORLD, goldrim, crossing_report, entrance_report,
)

PREVIOUS=HERE.parent/'verification/arda-worlds/turnleaf'


@contextmanager
def release_names():
    saved=prior.EDITIONS
    try:
        prior.EDITIONS=('Turnleaf','Echofoil')
        yield
    finally:
        prior.EDITIONS=saved


STAGE='assets/lobby-look/world-stage.js'
CHANGED={STAGE,'client.js','crew-log.js','yard.css','assets/frontline-art.js'}
ADDED='assets/survey-craft.js'


def extra_file(root,tag,url):
    # Both releases already include the illustrated crew log.
    history.extra_file(root,tag,url)
    path=root/(tag+'-extra.json')
    key='crew-log.js' if tag=='before' else ADDED
    values=read(path)
    for name in (key,STAGE):
        with urlopen(url+'/'+name,timeout=12) as response:
            values[name]=sha256(response.read()).hexdigest()
    save(path,values)


def atlas_files(root,folders,urls):
    from PIL import Image
    old,new=[f/'wwwroot' for f in folders]
    changed=[p.relative_to(new).as_posix() for p in (new/'assets/sector-atlas').glob('*-now.webp')
             if p.read_bytes()!=(old/p.relative_to(new)).read_bytes()]
    for key in changed:
        with Image.open(old/key) as a,Image.open(new/key) as b:
            assert a.size==b.size and a.format==b.format=='WEBP'
            a.load()
            b.load()
    for tag,url in zip(BOTH,urls):
        plates={}
        for key in sorted(changed):
            with urlopen(url+'/'+key,timeout=12) as response:
                plates[key]=sha256(response.read()).hexdigest()
        save(root/(tag+'-plates.json'),plates)


def delivery(load,folders):
    web={}
    served={}
    catalog={}
    for tag,folder in zip(BOTH,folders):
        public=folder/'wwwroot'
        web[tag]={p.relative_to(public).as_posix():sha256(p.read_bytes()).hexdigest()
                  for p in public.rglob('*') if p.is_file()}
        data=load(tag+'-catalog')
        served[tag]=data.pop('served')|load(tag+'-resources')|load(tag+'-extra')|load(tag+'-plates')
        assert CHANGED<=served[tag].keys()
        assert all(web[tag][key]==value for key,value in served[tag].items())
        catalog[tag]=data
    versions=[c.pop('versions') for c in catalog.values()]
    assert catalog['before']==catalog['after']
    assert versions[0]==read(PREVIOUS/'release.json')['worlds'] and len(versions[1])==24
    assert versions[0].keys()==versions[1].keys()
    revisions={k:[v[k] for v in versions] for k in versions[0]}
    assert all(a!=b for a,b in revisions.values())
    assert ADDED in served['after']
    old,new=web['before'],web['after']
    added=sorted(new.keys()-old.keys())
    assert old.keys()<=new.keys() and set(added)=={ADDED+s for s in ('','.br','.gz')}
    changed=sorted(k for k in old if old[k]!=new[k])
    plates=set(load('after-plates'))
    assert len(plates)==22 and plates==set(load('before-plates'))
    assert all(k.startswith('assets/sector-atlas/') and k.endswith('-now.webp') for k in plates)
    assert set(changed)==plates|{k+suffix for k in CHANGED for suffix in ('','.br','.gz')}
    return catalog['after'],dict(files=len(new),changed=changed,added=added),served,revisions


CASES=('exit','return','late','offline','revised','history')


def journals(root,tag,url,resume=False):
    dest=root/(tag+'-crew')
    dest.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        for mode in ('webgl','canvas'):
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            with pw.chromium.launch(channel='chrome',args=args) as browser:
                for case in CASES:
                    path=dest/(mode+'-'+case+'.json')
                    if resume and path.exists():
                        continue
                    sample=log_trip(browser,url,dest,mode,case,True)
                    save(path,sample)
                    print(tag,mode,case,sample['visible'],flush=True)


def itinerary_report(load):
    results={}
    prior_rows=read(PREVIOUS/'checks/regression.json')['itineraries']
    for mode in ('webgl','canvas'):
        cases=results[mode]={}
        for case in CASES:
            before,after=[load(tag+'-crew/'+mode+'-'+case) for tag in BOTH]
            expected=prior_rows[mode][case]
            assert before['start']==expected['start']
            assert before['reopened'] and before['restored']==expected['restored']
            assert before['visible']==expected['after']
            assert before==after,(case,before,after)
            cases[case]=dict(before=before['visible'],after=after['visible'],reopened=True,
                             restored=after['restored'],start=after['start'])
    assert results['webgl']==results['canvas']
    return results


def refresh(root,old,final,url):
    # Optional last stylesheet pass. Compare the entire package before keeping
    # the matching R2 recordings and exercising the repeated-choice views again.
    def manifest(folder):
        web=folder/'wwwroot'
        return {item.relative_to(web).as_posix():sha256(item.read_bytes()).hexdigest()
                for item in web.rglob('*') if item.is_file()}
    a,b=manifest(old),manifest(final)
    assert a.keys()==b.keys()
    deltas={k:dict(r2=a[k],r3=b[k]) for k in sorted(a) if a[k]!=b[k]}
    assert set(deltas)=={'yard.css'+s for s in ('','.br','.gz')}
    server=(final/'PrismYard.Server.dll').read_bytes()
    assert server==(old/'PrismYard.Server.dll').read_bytes()
    initial=root/'r2-catalog.json'
    if not initial.exists():
        save(initial,read(root/'after-catalog.json'))
    prior.resources(root,final,'after',url)
    extra_file(root,'after',url)
    pier.arena_shapes(root,final,'after',url)
    before,after=read(initial),read(root/'after-catalog.json')
    assert before['served'].pop('yard.css')==deltas['yard.css']['r2']
    assert after['served'].pop('yard.css')==deltas['yard.css']['r3']
    assert before==after
    dest=root/'r3-crew'
    dest.mkdir(exist_ok=True)
    trials={}
    with sync_playwright() as pw:
        for mode in ('webgl','canvas'):
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            with pw.chromium.launch(channel='chrome',args=args) as browser:
                run=log_trip(browser,url,dest,mode,'history',True)
                assert run==read(root/f'after-crew/{mode}-history.json')
                trials[mode]=digest(run)
    save(root/'refresh.json',dict(files=len(a),server=sha256(server).hexdigest(),changed=deltas,trials=trials))


def wire(load,hashes,revisions,previous):
    def checked(name):
        data=load(name)
        i=BOTH.index(name.split('-')[0])
        for row in data['samples']:
            key=row['key']
            assert row['mapRevision']==revisions[key][i]
            row['mapRevision']=revisions[key][0]
        return data
    result=release.verify_wire(checked,hashes,previous)
    samples=load('after-wire')['samples']
    for row in samples:
        del row['fields'],row['marked']
    return dict(result,matches=digest(samples))


def atlas(root,load,revisions,previous):
    # Bind each reset request to its issued ID, then compare both ways to keep
    # the original digest and publish the current one for the next release.
    def recorded(name):
        row=load(name)
        if name.endswith('-revised'):
            index=BOTH.index(name.split('-')[0])
            assert row['issued']==[revisions[index]]
            row['issued']=[identity]
        return row
    identity=revisions[0]
    history.verify_atlas(root,recorded,previous)
    identity=revisions[1]
    rows=history.atlas_report(root,recorded)
    for trials in rows.values():
        trials['revised']['issuedBefore']=[revisions[0]]
    return rows


def actor_control(root,url,previous):
    # Replay the new client and map with just the old sky module. This isolates
    # artwork from actor poses, colour hashes and collision checks.
    old,new=[read(root/(tag+'-actors.json'))['samples'] for tag in BOTH]
    changed=[key for key in new if old[key]['colour']!=new[key]['colour']]
    if not changed:
        return
    src=(previous/'wwwroot/assets/frontline-art.js').read_bytes()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.route('**/assets/frontline-art.js',lambda route:route.fulfill(body=src,content_type='text/javascript'))
        page.goto(url+'/health')
        page.evaluate(pier.view.OPEN)
        page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
        scene=page.evaluate(pier.CAMERAS,read(root/'after-return.json')['trips'][0]['views'])
        assert scene['revision']==read(root/'after-actors.json')['revision']
        control={}
        for key in changed:
            zoom=int(key[-1])
            page.evaluate('''z=>{view.exploreMagnified=z===2;view.depot.stillReady=false;
                               view.depot.lastView=null;view.movement.reset()}''',zoom)
            config=new[key]['config']
            control[key]=[page.evaluate(goldrim.COLOUR,dict(config,low=low)) for low in (False,True)]
            assert control[key]==old[key]['colour'],key
    save(root/'actor-control.json',dict(sha256=sha256(src).hexdigest(),samples=control))


def actor_report(load,folders):
    old,new=[load(tag+'-actors')['samples'] for tag in BOTH]
    assert old.keys()==new.keys()
    differences={}
    for key,row in new.items():
        assert all(row[k]==value for k,value in old[key].items() if k!='colour')
        if row['colour']==old[key]['colour']:
            continue
        control=load('actor-control')
        assert control['sha256']==sha256((folders[0]/'wwwroot/assets/frontline-art.js').read_bytes()).hexdigest()
        assert control['samples'][key]==old[key]['colour']
        counts={'WebGL':0,'Canvas':0}
        for original,stance in zip(old[key]['colour'],row['colour'],strict=True):
            assert all(v==stance[k] for k,v in original.items() if k!='frames')
            assert original['frames'].keys()==stance['frames'].keys()==counts.keys()
            for mode,frames in stance['frames'].items():
                before=original['frames'][mode]
                assert frames[0]!=frames[1] and before[0]!=before[1]
                counts[mode]+=sum(x!=y for x,y in zip(frames,before,strict=True))
        differences[key]=dict(previous=digest(old[key]['colour']),final=digest(row['colour']),changed=counts)
    return differences


# Read the actual server spawns, including yaw, in every assembly and web combination.
# The metadata reader also reports the version and IL digest of each assembly.
NATIVE="""
var identity = typeof(PrismYard.Server.WorldCatalog).Assembly.Location;
var tests = args.Skip(3).Take(2).Select(webRoot =>
    new PrismYard.Server.WorldCatalog(webRoot).Worlds.ToDictionary(w=>w.Key,w=>new {
        revision=w.MapRevision, walls=PrismYard.Server.ArenaVersion.ComputeGeometryHash(w.HalfSize,w.Blocks),
        starts=(from side in new[]{"cyan","amber"} from slot in Enumerable.Range(0,8)
                let s=w.Spawn(side,slot) select new {side,slot,s.X,s.Z,s.Yaw}).ToArray()
    })).ToArray();
File.WriteAllBytes(args[5], JsonSerializer.SerializeToUtf8Bytes(new {
    server=Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(identity))), tests
}));
"""


def server_report(root,folders,hashes,revisions,previous):
    from reedwax_rooms import build
    source=root/'catalog.cs'
    source.write_text((HERE/'moorleaf_checks_methods.cs').read_text()+'\n'+NATIVE,encoding='utf8')
    cross={}
    layout=None
    for i,tag in enumerate(BOTH):
        binary=build(root/('matrix-'+tag),folders[i],[source])
        out=root/('matrix-'+tag+'.json')
        tools.invoke('dotnet',binary,*(f/'PrismYard.Server.dll' for f in folders),root/'methods.json',
                     *(f/'wwwroot' for f in folders),out)
        matrix=read(out)
        assert matrix['server']==hashes[i] and len(matrix['tests'])==2
        for j,rows in enumerate(matrix['tests']):
            assert rows.keys()==revisions.keys()
            versions={key:row.pop('revision') for key,row in rows.items()}
            cross[tag+'-'+BOTH[j]]=versions
            if i==j:
                assert versions=={k:p[i] for k,p in revisions.items()}
            layout=layout or rows
            assert rows==layout and all(len(row['starts'])==16 for row in rows.values())
    assert all(len({v[k] for v in cross.values()})==4 for k in revisions)
    samples=read(root/'methods.json')
    assert [row.pop('assembly') for row in samples]==hashes
    versions={tag:row.pop('version') for tag,row in zip(BOTH,samples,strict=True)}
    base,final=samples
    assert all(previous[k]==v for k,v in base.items())
    assert all(base[k]==final[k] for k in ('bodies','definitions','resources'))
    assert base['methods']!=final['methods']
    return dict(versions=versions,**final,prior=base,wallAndSpawnSha256=digest(layout),cross=cross)


def breakwater(load,folders,hashes,revisions,matrix):
    # Bind all mixed releases to independent native catalogs before comparing
    # the room clocks. The earlier driver indexes revisions by web files only.
    sky=actor_report(load,folders)
    def checked(name):
        row=load(name)
        if sky and name=='before-actors':
            final=load('after-actors')['samples']
            for key in sky:
                # Each original colour frame was independently recovered
                # with the old sky. Compare the untouched masks and poses.
                row['samples'][key]['colour']=final[key]['colour']
        if name.startswith('clock/') and not name.endswith('/steps'):
            key=name.split('/')[-1]
            assert row['mapRevision']==matrix[key][WORLD]
            row['mapRevision']=revisions[BOTH.index(key.split('-')[1])]
        if name.startswith('arrivals/sealed/') and name.endswith('-breakwater'):
            tag=name.split('/')[-1].split('-')[0]
            assert row['mapRevision']==revisions[BOTH.index(tag)]
            row['mapRevision']=revisions[0]
        return row
    with release_names():
        result=prior.local_report(checked,folders,hashes,revisions)
    result['silhouettes']['skyControl']=sky
    return result


def rendering(load,revisions,expected):
    raw,light=load('static'),load('lighting')['worlds']
    fixed=raw['sectors']
    assert len(fixed)==len(light)==24
    assert {s['revision'] for s in fixed}=={v[1] for v in revisions.values()}
    assert {s['world']:s['revision'] for s in light}=={w:v[1] for w,v in revisions.items()}
    assert all(s['differences']==0 and s['reference']==s['candidate'] for s in fixed)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0 for s in light for h in s['headings'])
    totals={k:sum(s['candidate'][k] for s in fixed) for k in ('draws','ranges','vertices')}
    assert totals==expected['submissions']
    assert sum(s['frames'] for s in fixed)==480 and sum(len(s['headings']) for s in light)==48
    residence={s['name']:s['residency'] for s in fixed}
    assert len(residence)==24 and all(v['visible'] and v['focused'] for v in residence.values())
    assert len(residence['Rosevault']['tiles'])==8
    rose=load('rose-repeat')['sectors'][0]
    cross=load('rose-poses')['sectors'][0]
    assert rose['differences']==0 and rose['frames']==20 and rose['reference']==rose['candidate']
    assert [cross['before'],cross['after']]==revisions['yerevan'] and rose['revision']==cross['after']
    assert cross['beforeCameras']==cross['afterCameras']
    assert cross['previousAtPrevious']==cross['finalAtFinal']==cross['previousAtFinal']==cross['finalAtPrevious']
    assert cross['previousAtPrevious']==rose['candidate']==next(s['candidate'] for s in fixed if s['name']=='Rosevault')
    assert rose['residency']['tiles']==residence['Rosevault']['tiles']
    return dict(browser=raw['browser'],submissions=totals,residency=residence,
                breakwater=next(s for s in fixed if s['revision']==revisions[WORLD][1]),
                lighting=next(s for s in light if s['world']==WORLD),
                rosevault=dict(repeat=rose,cross=cross),alternating=prior.benchmark_report(load))


def verify(root,folders):
    def load(name):
        value=read(root/(name+'.json'))
        if name in ('before-nav','after-nav'):
            assert {r['world'] for r in value['results']}==set(revisions)
            value['results'].sort(key=lambda row:row['world'])
        return value

    old=read(PREVIOUS/'checks/regression.json')
    data,assets,served,revisions=delivery(load,folders)
    hashes=[sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest() for folder in folders]
    assert hashes[0]==old['assemblies']['after']
    if (root/'refresh.json').exists():
        stamp=assets['intermediate']=load('refresh')
        assert stamp['files']==assets['files'] and stamp['server']==hashes[1]
        assert stamp['changed']['yard.css']['r3']==served['after']['yard.css']
        for mode in ('webgl','canvas'):
            assert stamp['trials'][mode]==digest(load('after-crew/'+mode+'-history'))
    assert digest(data['layout'])==old['layout']
    for sector in data['meshes'].values():
        sector.pop('details')
    assert data['meshes']==old['geometry']['unchanged']
    baseline=dict(old,motion={'after':old['motion']},chase={'after':old['chase']})
    result=goldrim.gameplay(root,load,revisions,hashes,baseline)
    for key in ('sightSha256','openingsSha256','moving','worlds','starts','cover','openings'):
        assert result[key]==old[key],key
    result.update(assets=assets,served=served,assemblies=dict(zip(BOTH,hashes)),revisions=revisions,
                  layout=old['layout'],geometry=old['geometry'])
    paths=load('paths')
    assert len(paths)==286 and sum(r['matchingFrames'] for r in paths)==196788
    assert load('progress')['total']==98
    for name in ('walks','exit'):
        a,b=[(root/f'{tag}-{name}.txt').read_bytes() for tag in BOTH]
        assert a==b and (name!='walks' or b'22 walks, 76 stops, 9002 matching camera frames' in a)
    result['server']=server_report(root,folders,hashes,revisions,old['server'])
    result['wire']=wire(load,hashes,revisions,old['wire'])
    result['breakwater']=breakwater(load,folders,hashes,revisions[WORLD],result['server']['cross'])
    result.update(pier.controls(load,revisions[WORLD]))
    assert all(r['waitingRoom']['profileStatus']==200 and r['waitingRoom']['roomAfterClosingExplore']=='silent'
               for r in result['audio'].values())
    result['breakwater']['entrySound']={tag:load(tag+'-silent') for tag in BOTH}
    for rows in result['breakwater']['entrySound'].values():
        assert [(item['bed'],item['steps']) for item in rows]==[(False,False),(True,False),(False,True),(True,True)]
        for item in rows:
            assert item['context']==(item['bed'] or item['steps'])
            assert (item['ambient']>0)==item['bed'] and item['requestMs']>=0
    result['mobile']=history.verify_mobile(root,load,old['mobile'])
    result['atlas']=atlas(root,load,revisions[WORLD],old['atlas'])
    result['itineraries']=itinerary_report(load)
    result['crossings']=crossing_report(load,old['crossings'])
    result['entrances']=entrance_report(load,revisions,old['entrances'])
    result['rendering']=rendering(load,revisions,old['rendering'])
    floors=sum(s['floorSamples'] for s in load('static')['sectors'])
    assert floors==old['floorChecks']
    result.update(light=48,static=480,floorChecks=floors,guidedWalks=22,stops=76,guidedFrames=9002,
                  directedPaths=286,pairedFrames=196788,walkProgress=98)
    (root/'verified').mkdir(exist_ok=True)
    save(root/'verified/regression.json',result)
    print('Passed',result['moving'],result['breakwater']['silhouettes'])


def static_pair(root,urls):
    from echofoil_draw import static_check
    static_check(urls[1],urls[0],root/'static.json')
    static_check(urls[1],urls[0],root/'rose-repeat.json',only=['yerevan'],compare_poses=root/'rose-poses.json')
    tools.run('frontline_lighting_check',urls[1],'--output',root/'lighting.json')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('before','after','scratch'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--refresh-from',type=Path,help='Previous CSS package for optional recheck')
    parser.add_argument('--old',default='http://127.0.0.1:5081')
    parser.add_argument('--new',default='http://127.0.0.1:7333')
    parser.add_argument('--suite',choices=('all','native','benchmark','browser','verify'),default='all')
    args=parser.parse_args()
    root=args.scratch.resolve()
    root.mkdir(parents=True,exist_ok=True)
    folders=[args.before.resolve(),args.after.resolve()]
    urls=[args.old,args.new]
    if args.suite in ('all','native'):
        with release_names():
            for i in range(2):
                prior.captures(root,folders,i)
    if args.suite in ('all','benchmark'):
        benchmark(root,folders)
    if args.suite in ('all','browser'):
        atlas_files(root,folders,urls)
        for tag,folder,url in zip(BOTH,folders,urls):
            extra_file(root,tag,url)
            release.browser(root,folder,tag,url)
            trips(root,tag,url)
            bridge.traverse(root,tag,url)
            for mode in ('webgl','canvas'):
                entrances(root,tag,url,mode)
            journals(root,tag,url)
        actor_control(root,urls[1],folders[0])
        static_pair(root,urls)
    if args.refresh_from:
        refresh(root,args.refresh_from.resolve(),folders[1],urls[1])
    if args.suite in ('all','verify'):
        verify(root,folders)
