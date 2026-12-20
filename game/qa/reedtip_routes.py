"""Reedtip · Coil Market entrance and A8 overtake regression."""
import json,sys,gzip
from pathlib import Path
import pinwing_routes as pin
from pinwing_routes import old,gf,market,QA,ARCHIVE,PHASES,read,require,save,run,tw,sha
WORK=pin.WORK=old.WORK=gf.WORK=market.WORK=market.old.WORK=old.ROOT/'.local-check/reedtip-nav'
PRIOR=ARCHIVE/'pinwing/routes'

def native(pub,phase):
    pin.production(pub,phase)
    pin.doors(pub,phase)
    pin.sprint(pub,phase)
    run('node',QA/'pinwing_routes.mjs',pub/'wwwroot',WORK/phase,WORK/phase/'shoulder.json')

def check(pub,phase):
    import pinwing_motion as motion
    motion.WORK=WORK/'moving'
    motion.native(pub,phase)
    new=read(motion.WORK/phase/'room.json')
    ref=json.loads(gzip.decompress((PRIOR.parent/'motion/room.json.gz').read_bytes()))
    require(dict(new,maps=ref['maps'],server=ref['server'])==ref,'room mismatch')

def side(pub,phase):
    folder=WORK/('overtake-'+phase)
    folder.mkdir(parents=True,exist_ok=True)
    src=(QA/'nutfall_routes.cs').read_text(encoding='utf8')
    prefix=src[:src.index('object Ray(')]
    prefix=prefix.replace('bool raises','bool swap').replace('Team("cyan"),Team("amber")',
        'Team(swap?"amber":"cyan"),Team(swap?"cyan":"amber")')
    prefix=gf.splice(prefix,'..front.Cover.Select',',..plates]','..front.Cover')
    hooks=src[src.index('[UnsafeAccessor(UnsafeAccessorKind.Field,Name="clock")]'):src.index('[UnsafeAccessor(UnsafeAccessorKind.Method,Name="FindDeviceTarget")]')]
    code=folder/'Side.cs'
    code.write_text(prefix+(QA/'reedtip_routes.cs').read_text(encoding='utf8')+hooks)
    runner=tw.build(folder,pub,[code,QA/'BotNavigationChecks/RoomDamageReplay.cs'])
    (folder/'room.json').write_bytes(old.archived('rooms'))
    run('dotnet',runner,pub,folder/'room.json',WORK/phase/'overtake.json')

def digest(d):
    return sha(json.dumps(d,sort_keys=True,separators=(',',':')).encode())

def packed(dest,key,raw):
    (dest/(key+'.json.gz')).write_bytes(gzip.compress(raw,mtime=0))

def seal(dest):
    dest.mkdir(exist_ok=True,parents=True)
    packages={}
    for p in PHASES:
        path=WORK/p
        meta=packages[p]=read(path/'production.json')
        for k in ('doors','sprint','rooms','booth','market','camera','studio','verts','shoulder','overtake'):
            raw=(path/(k+'.json')).read_bytes()
            meta[k+'Sha256']=sha(raw)
            if k in ('verts','shoulder','overtake'):packed(dest,p+'-'+k,raw)
        meta['motion']=digest(read(WORK/'moving'/p/'room.json'))
    pilots={}
    for k in ('mitre','hinge'):
        trial=WORK/(k+'.json')
        raw=trial.read_bytes() if trial.exists() else gzip.decompress((ARCHIVE/'reedtip/routes'/(k+'.json.gz')).read_bytes())
        packed(dest,k,raw)
        pilots[k]=sha(raw)
    save(dest/'comparison.json',audit(dest,packages,pilots))
    verify(dest)

def audit(dest,packages,pilots):
    ref=json.loads(gzip.decompress((PRIOR.parent/'motion/room.json.gz').read_bytes()))
    def load(key,stamp):
        raw=gzip.decompress((dest/(key+'.json.gz')).read_bytes())
        require(sha(raw)==stamp,key)
        return json.loads(raw)
    samples={k:load(k,s)for k,s in pilots.items()}
    crossings={}
    for p in PHASES:
        m=packages[p]
        for k in ('market','booth','camera','rooms','studio','doors','sprint'):
            raw=old.archived(k) if k in ('market','booth','camera','rooms') else gzip.decompress(((pin.INK if k=='studio' else PRIOR)/(k+'.json.gz')).read_bytes())
            stamped=raw if k=='camera' else market.restored(raw,m)
            require(sha(stamped)==m[k+'Sha256'],p+k)
        require(m['motion']==digest(dict(ref,server=m['server'],maps={'tokyo':m['mapRevision']})),p+' motion')
        samples[p]=load(p+'-verts',m['vertsSha256'])
        shoulder=load(p+'-shoulder',m['shoulderSha256'])
        require(shoulder['cases']==read(PRIOR/'shoulder.json')['cases'],p+' shoulder')
        case=load(p+'-overtake',m['overtakeSha256'])
        require(case['server']==m['server'] and case['mapRevision']==m['mapRevision'],p+' server')
        crossings[p]=case['variants']
    require(crossings['before']==crossings['after'],'changed overtake')
    first={}
    for key,group in crossings['after'].items():
        require(len(group)==8 and sum(len(s['rows']) for s in group)==168,'timing')
        for s in group:
            t=next((r['ms'] for r in s['rows'] if r['recipient']==s['intended']),None)
            expect=None if not s['advance'] else 750 if s['hz']==20 else 716.66667 if s['side']==-1 else 733.33333
            require(t==expect or (t and expect and abs(t-expect)<.001),'A8')
            first[f"{key}/{s['hz']}/{s['side']}/{s['advance']}"]=t

    stats={}
    for k,d in samples.items():
        b=samples['before']
        require(d['market']==b['market'] and d['counterControls']==b['counterControls'],'counter')
        require(not d['blocked'] and d['open']==dict(direct=400,gapOffset=108,doorOffset=38),'opening')
        require(len(d['sweep'])==832 and len(d['edges'])==54,'sweep')
        states=d['sweep']
        diff=[(key,i) for key,s in states.items() for i,c in enumerate(s) if c!=b['sweep'][key][i]]
        require(all(states[key][i]=='-' and i!=8 and b['sweep'][key][i]=='#' for key,i in diff),'ray changes')
        totals=d['totals']
        require(len(diff)==totals['openGap'] and totals['hits']==11564 and totals['hitMesh']==30,'visibility')
        stats[k]=dict(totals=totals,open=d['open'],blockedEyes={stance:sum(bool(e[stance])for e in d['edges'])for stance in ('sc','cc')},
             gaps={s:sum(key.split('/')[3]==s for key,i in diff)for s in ('SS','SC','CS','CC')},
             poses=len(set(key for key,i in diff)),direct=sum(key+'/'+str(i) in ref['rows'] for key,i in diff))
    require(stats['mitre']['totals']['openGap']==655 and stats['hinge']['totals']['openGap']==238,'pilot')
    require(samples['after']['sweep']==samples['before']['sweep'],'final ray comparison')
    require(stats['after']['blockedEyes']==dict(sc=26,cc=20),'leading seam')
    refcase=read(PRIOR/'comparison.json')
    return dict(packages=packages,pilots=pilots,statistics=stats,overtakeMs=first,
                controls={k:refcase[k] for k in ('market','booth','printWorkshop','doors','sprint','mantle')})

def verify(dest):
    summary=read(dest/'comparison.json')
    require(summary==audit(dest,summary['packages'],summary['pilots']),'summary')
    print('Reedtip paired controls passed.')

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op in PHASES:native(arg,op)
    elif op=='check':check(arg,sys.argv[3])
    elif op=='side':side(arg,sys.argv[3])
    elif op=='seal':seal(arg)
    elif op=='verify':verify(arg)
    else:raise ValueError(op)
