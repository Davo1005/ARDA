"""Gillmark. Two shipping builds and the signed Skythread measurements."""
import gzip
import json
from pathlib import Path
import sys
import reedtip_routes as reed
import skythread_routes as sky
from skythread_routes import QA,ARCHIVE,PHASES,archived,read,require,save,sha,digest,run
WORK=sky.ROOT/'.local-check/gillmark-nav'
sky.WORK=reed.WORK=reed.pin.WORK=reed.old.WORK=reed.gf.WORK=reed.market.WORK=reed.market.old.WORK=WORK

def routes(phase,pub):
    reed.native(pub,phase)
    reed.side(pub,phase)

def paths(phase):
    return WORK/'coil'/('published-'+phase)

def shots(phase,pub):
    """Reuse the exact .NET control and two geometry inspectors. Skip Skythread trial entirely."""
    def run_actual(*args):
        require('--import' not in args,'unexpected pilot loader')
        if args[0]=='node' and args[1]==QA/'skythread_routes.mjs' and phase=='after':
            # Last argument only selects the clear-side assertion for the changed post.
            args=(*args,'expect-clear')
        run(*args)
    sky.run=run_actual
    try:
        sky.coil('published-'+phase,pub)
    finally:
        sky.run=run
    d=paths(phase)
    run('node',QA/'gillmark_routes.mjs',pub,d/'post.json')

def browser(phase,url):
    import pinwing_motion as motion
    b=motion.b
    d=paths(phase)
    room=read(d/'room.json')
    core=archived('skythread/routes/depth')
    controls=archived('skythread/routes/controls')
    primary=set(core['rows'])
    for key in motion.archived():
        name,i=key.rsplit('/0/',1)
        primary.add(name+'/1/0/'+i)
    with b.sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        for mode,keys in [('active',primary),('body',primary.union(controls))]:
            poses={k:motion.configure(k,room['rows'][k]) for k in sorted(keys)}
            result={}
            with chrome.new_page() as page:
                # The equipped pass uses the public scene as delivered. The independent
                # body pass hides held equipment only, reproducing the 656 saved masks.
                if mode=='body':
                    page.route('**/loadout-model.js*',lambda r:b.hook(r,'body'))
                page.goto(url.rstrip('/')+'/health')
                page.evaluate(b.OPEN)
                require(page.evaluate(b.SETUP.replace('montreal',b.COIL),[])['revision']==room['maps']['tokyo'],'wrong server')
                sw=b.SOFTWARE.replace('montreal',b.COIL).replace('result.push({visible,',
                    'result.push({visible,centre:pick(raw,sw.w,sw.h),')
                page.evaluate('()=>{window.pick=(a,w,h)=>[[-1,-1],[0,-1],[-1,0],[0,0]].map(([x,y])=>a[(h/2+y)*w+w/2+x]);}')
                page.evaluate(sw)
                gl=b.ACTOR.replace('[1,.5,0]','[1]').replace('let count=0;',
                    'if(!clearDepth)sample.centre=pick(alpha,480,270);let count=0;')
                page.evaluate('()=>{window.glProbe='+gl+'}')
                for start in range(0,len(poses),40):
                    rows=page.evaluate("""async configs=>{
                        let out=[];
                        for (const cfg of configs) {
                            const [gl]=(await glProbe(cfg)).samples,[sw]=await frostActor(cfg);
                            out.push({gl:{alpha:gl.visible,hash:gl.visibleHash,centre:gl.centre,full:gl.silhouette},sw});
                        }
                        return out;
                    }""",list(poses.values())[start:start+40])
                    result.update(zip(list(poses)[start:start+40],rows,strict=True))
            save(d/(mode+'.json'),result)
            planned=archived('skythread/routes/'+mode)['base' if phase=='before' else 'fit']
            print(phase,mode,len(result),'different from pilot',sum(row!=planned[k] for k,row in result.items()),flush=True)

LEGACY=ARCHIVE/'reedtip/routes'
SKY='skythread/routes/'
ROUTES=('market','booth','camera','rooms','studio','doors','sprint')

def unpack(d,name):
    return json.loads(gzip.decompress((d/(name+'.json.gz')).read_bytes()))

def routes_proof(packages):
    ref=read(LEGACY/'comparison.json')
    retained=ref['controls']
    for k in ROUTES:
        if k in ('market','booth','camera','rooms'):
            raw=reed.old.archived(k)
        else:
            folder=reed.pin.INK if k=='studio' else reed.PRIOR
            raw=gzip.decompress((folder/(k+'.json.gz')).read_bytes())
        for phase,m in packages.items():
            expected=raw if k=='camera' else reed.market.restored(raw,m)
            require(m['routes'][k]==sha(expected),'route drift '+k+' '+phase)
    for m in packages.values():
        require(m['crossing']==digest(unpack(LEGACY,'after-overtake')['variants']),'moving interceptor')
        require(m['shoulder']==digest(unpack(LEGACY,'after-shoulder')['cases']),'clothing clearance')
    return dict(prior=retained,
        botLegs=sum(retained[k]['botLegs'] for k in ('market','doors','printWorkshop'))+retained['booth']['boothLegs'],
        botTicks=sum(retained[k]['botTicks'] for k in ('market','doors','printWorkshop'))+retained['booth']['boothTicks'],
        assignedOvertakeMs=ref['overtakeMs'])

def check_posts(before,after):
    same=('gate','block99','blocks','unchanged','instances','other','vertexCount','faces','passage')
    require(all(before[k]==after[k] for k in same),'other geometry moved')
    require(before['gate']['width']==2.04 and before['block99']['w']==.18,'gate')
    require(before['original']!=after['original'],'unchanged timber')
    require(len(before['seams'])==len(after['seams'])==4,'timber edge vertices')
    for a,b in zip(before['seams'],after['seams']):
        require(a[0]==b[0] and a[2:]==b[2:] and a[1]==45.3585 and b[1]==45.36,'outer face trim')
    a,b=before['boxes'],after['boxes']
    require(a[1:]==b[1:] and a[0]['mat']=='kasaTimber' and a[0]['sign']==-1 and
            a[0]['z']==b[0]['z'] and a[0]['x'][0]==45.3585 and b[0]['x'][0]==45.36 and
            abs(a[0]['x'][1]-b[0]['x'][1])<1e-10,'feet, caps, posts')
    passes=before['passage']
    require(len(passes)==12 and before['print'] is None and after['print']['count']==1
            and after['print']['triangles']==440 and len(after['print']['colors'])==8,'rates and printed canopy')
    require({(p['hz'],p['side'],p['key'])for p in passes}==
            {(hz,side,k)for hz in (30,60)for side in (-1,1)for k in ('walk','KeyC','ShiftLeft')},'crossing modes')
    for p in passes:
        spans=p['spans']
        require([s['passed'] for s in spans]==[False,True,False] and
                [(s['from'],s['to']) for s in spans]==[(-571,-571),(-570,570),(571,571)],'passing interval')
    return dict(samples=1143*len(passes),passages=sum(r['spans'][1]['to']-r['spans'][1]['from']+1 for r in passes),
        firstOpenMm=passes[0]['spans'][1]['from'],lastOpenMm=passes[0]['spans'][1]['to'],
        postVertices=4,southMm=[183,181.5],unchangedNorthMm=183,openingMm=2040)

def stamp(phase):
    r=WORK/phase
    d=paths(phase)
    publication=read(r/'production.json')
    m={k:publication[k] for k in ('server','mapRevision')}
    m['routes']={k:sha((r/(k+'.json')).read_bytes())for k in ROUTES}
    for key,name,part in [('shoulder','shoulder','cases'),('crossing','overtake','variants')]:
        tape=read(r/(name+'.json'))
        require(all(tape[f]==m[f]for f in ('server','mapRevision')),name+' build')
        m[key]=digest(tape[part])
    room=read(d/'room.json')
    require(m['server']==room['server'] and m['mapRevision']==room['maps']['tokyo'],'rooms and routes build')
    require(len(room['rows'])==89884 and len(room['sweeps'])==832,'server entries')
    m['roomSha256']=sha((d/'room.json').read_bytes())
    head=read(d/'depth.json')
    require(all(v['native']==room['rows'][k] for k,v in head['rows'].items()),'native camera angles')
    m['replay']={n:digest(read(d/(n+'.json'))) for n in ('depth','reedtip','body','active','post')}
    return m

def trace_rows(depth,fit,body,active):
    rows=[]
    for key in depth['cases']:
        old,new=depth['rows'][key],fit['rows'][key]
        a,b=old['shot']['before']
        rec=old['native']
        require(new['native']==rec and not new['shot']['before'] and not new['camera']['before'],'cleared')
        readings={}
        for kind,ledger in [('body',body),('equipped',active)]:
            values=[ledger[k][key] for k in ('base','fit')]
            readings[kind]=[[r['gl']['alpha'],r['sw']['visible']]for r in values]
        rows.append(dict(key=key,native=rec,
            entryGapMm=round((rec['entry']-old['shot']['staticDepth'])*1000,6),
            woodMm=round((b[3]-a[3])*1000,6),clearanceMm=round((45.36-a[5])*1000,6),
            pulseJoint=new['shot']['actor'][0],
            centreJoint=(new['camera']['actor'] or [None])[0],masks=readings))
    return rows

def review(packages,posts):
    # Each field below must independently match the saved Skythread observations.
    # The published-build pass never rewrites the timber or any other scene model.
    depth,fit,wide,trim,body,active,controls=[archived(SKY+n) for n in
        ('depth','fit','reedtip','fit-wide','body','active','controls')]
    for phase,k in zip(PHASES,('base','fit')):
        added=0 if k=='base' else posts[phase]['print']['triangles']
        trial=dict(depth=depth if k=='base' else dict(fit,triangles=fit['triangles']+added),
                   reedtip=wide if k=='base' else dict(trim,triangles=trim['triangles']+added),
                   body=body[k],active=active[k],post=posts[phase])
        require({name:digest(x) for name,x in trial.items()}==packages[phase]['replay'],
                phase+' differs from archived preflight')
    geometry=sky.geometry(depth,fit,wide,trim)
    captures=sky.screen_stats(controls,body,active,depth)
    crossings=check_posts(posts['before'],posts['after'])
    controls=routes_proof(packages)
    require(controls['botLegs']==1312,'goal count')
    return dict(packages=packages,travel=controls,aperture=crossings,geometry=geometry,
            corner=trim['market'],open=trim['open'],visibility=captures,
            headings=trace_rows(depth,fit,body,active))

def seal(dest):
    packages={p:stamp(p) for p in PHASES}
    # Room output includes the publication's own identifiers. Retain them
    # separately and compare every other byte including all 89,884 entries.
    left=(paths('before')/'room.json').read_bytes()
    for key in ('server','mapRevision'):
        left=left.replace(packages['before'][key].encode(),packages['after'][key].encode(),1)
    require(left==(paths('after')/'room.json').read_bytes(),'room drift')
    posts={p:read(paths(p)/'post.json') for p in PHASES}
    report=review(packages,posts)
    dest.mkdir(exist_ok=True,parents=True)
    save(dest/'posts.json',posts)
    save(dest/'comparison.json',report)
    verify(dest)

def verify(dest):
    recorded=read(dest/'comparison.json')
    require(review(recorded['packages'],read(dest/'posts.json'))==recorded,'stored report')
    print('Verified',recorded['travel']['botLegs'],'bot legs',recorded['aperture'],
          recorded['geometry']['allNative'],recorded['visibility']['accepted'])

if __name__=='__main__':
    op=sys.argv[1]
    if op=='routes':routes(sys.argv[2],Path(sys.argv[3]).resolve())
    elif op=='shots':shots(sys.argv[2],Path(sys.argv[3]).resolve())
    elif op=='browser':browser(sys.argv[2],sys.argv[3])
    elif op=='seal':seal(Path(sys.argv[2]))
    elif op=='verify':verify(Path(sys.argv[2]))
    else:raise ValueError(op)
