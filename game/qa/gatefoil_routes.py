"""Gatefoil. Reuse Shutterfin rooms, isolate one Nutfall plate at a time."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
import shutterfin_routes as market
from goldspoke_nav import require, save, read, run, QA

ARCHIVE=market.ARCHIVE
WORK=market.WORK=market.old.WORK=market.old.ROOT/'.local-check/gatefoil-nav'
PHASES=market.old.PHASES


def splice(source, start, stop, replacement):
    require(source.count(start)==source.count(stop)==1,'Nutfall harness signature')
    a=source.index(start)
    b=source.index(stop,a)
    return source[:a]+replacement+source[b:]


def isolated(phase,game):
    # Generate in scratch so we exercise exactly the Nutfall cadence,
    # stance combinations, 16-seat selection and advancing probes.
    d=WORK/phase
    d.mkdir(parents=True,exist_ok=True)
    base=(QA/'nutfall_routes.cs').read_text()
    source=splice(base,'foreach(var variant in new[]','    var rows=',"""
// A one millimetre buffer before the expanded footprint would
// reach the next free grid line. Keep the side touching the old box.
double[] widths=[.199,.024,.199,.049,.349,.024];
var shortEnds=plates.Select((p,i)=>p with {
    X=p.X+(widths[i]-p.W)/2*(i is 0 or 1 or 3?-1:1),W=widths[i]
}).ToArray();
var names=new[]{"base","105-west","111-west","105-east","107-west","108-east","110-east","105-wide","108-wide",
    "105-west-fit","111-west-fit","105-east-fit","107-west-fit","108-east-fit","110-east-fit","six-fit"};
foreach(var variant in names){
    var index=Array.IndexOf(names,variant);
    ArenaBlock[] add=index switch{
        0=>[],
        7=>[plates[0] with {X=-6.13,W=.76}],
        8=>[plates[4] with {X=-3.3,W=.6}],
        15=>shortEnds,
        >=9=>[shortEnds[index-9]],
        _=>[plates[index-1]]};
    var w=index==0?original:Trial(add,false);
""")
    source=splice(source,'async Task<object> Tracks','[UnsafeAccessor(UnsafeAccessorKind.Field,Name="clock")]',
                  (QA/'gatefoil_routes.cs').read_text()+'\n')
    (d/'plate.cs').write_text(source)
    spec=(QA/'goldfold_checks.csproj').read_text().replace('<Compile Include="','<Compile Include="'+QA.as_posix()+'/')
    spec=spec.replace((QA/'goldfold_checks.cs').as_posix(),(d/'plate.cs').as_posix())
    (d/'plate.csproj').write_text(spec)
    run('dotnet','build',d/'plate.csproj','-c','Release','--artifacts-path',d/'plate-obj',
        '-o',d/'plate-bin','-p:Publication='+str(game),'-v:q')
    original=gzip.decompress((ARCHIVE/'shutterfin/routes/rooms.json.gz').read_bytes())
    (d/'reference.json').write_bytes(original)
    run('dotnet',d/'plate-bin/BotNavigationChecks.dll',game,d/'reference.json',d/'isolation.json')


def walks(phase,game,url):
    market.old.capture(phase,game,url)
    market.guide(phase,url)
    print('GPU FREE',flush=True)
    market.booth(phase,game)
    market.native(phase,game)


def delta(first,later,plates):
    # One-based ticks match the 60 Hz controller. Keep the steering
    # decision separate from the later branch in the grid plan.
    def differing(which):
        return next(i for i,(a,b) in enumerate(zip(first[which],later[which])) if a!=b)
    step=differing('turns')
    node=differing('grid')
    a,b=first['turns'][step],later['turns'][step]
    require(a['tick']==b['tick'] and a['feet']==b['feet'],'initial steering pose')
    # Arena.InsideSpan uses strict comparisons on the expanded rectangle.
    # An old grid point can remain usable even if the path planner now
    # prefers a different turn. Do not classify all reroutes as collisions.
    def occupied(point):
        for p in plates:
            if all(p[axis]-(p[size]/2+.45)<point[axis]<p[axis]+(p[size]/2+.45)
                   for axis,size in (('x','w'),('z','d'))):
                return True
        return False
    firstLost=next((p for p in first['grid'] if occupied(p)),None)
    require(not any(occupied(p) for p in later['grid']),'reroute through trial plate')
    return dict(tick=a['tick'],feet=a['feet'],aim=[a['aim'],b['aim']],
                step=step,gridIndex=node,cell=[first['grid'][node],later['grid'][node]],
                oldCellCovered=firstLost,ticks=later['ticks']-first['ticks'],deck=later['entered']-first['entered'])


def summarize(raw):
    data=json.loads(raw)
    variants=data['variants']
    prior=json.loads(gzip.decompress((ARCHIVE/'nutfall/routes/coil.json.gz').read_bytes()))['variants']['base']
    base=variants['base']
    require(prior['rows']==base['rows'] and len(base['paths'])==48 and len(variants)==16,'control set')
    for key,row in prior['paths'].items():
        require(all(base['paths'][key][k]==v for k,v in row.items()),'Nutfall bot trace')
    results={}
    for name,trial in variants.items():
        changed={}
        require(trial['paths'].keys()==base['paths'].keys(),'all three goals per seat')
        for key,row in trial['paths'].items():
            require(row['arrived'] and not row['wallContactSequence'] and row['plans']==1 and
                    row['error']<.5 and len(row['grid'])>0,'failed bot goal')
            old=base['paths'][key]
            if row!=old:
                require(row['ticks']!=old['ticks'] and row['sha256']!=old['sha256'],'trace vs time')
                changed[key]=delta(old,row,trial['add'])
        rows=trial['rows']
        require(rows.keys()==base['rows'].keys(),'ten directed pairs')
        live=advancing=returns=forced=frozen=0
        exposed=[]
        for pair,row in rows.items():
            _,target=pair.split('/')
            seq=row['sequence']
            require(row['edge']['yaw']==base['rows'][pair]['edge']['yaw'] and
                    not row['centre']['clear'] and
                    [q['ms'] for q in seq[:5] if q['accepted']]==[0,300,600],'cadence')
            require(row['edge']['clear']==(seq[0]['armor']==0),'recorded delivery')
            live+=int(seq[0]['armor']==0)
            if len(seq)==6:
                require(seq[-1]['accepted'] and seq[-1]['spawn']==row['initial']+1 and
                        seq[-1]['ms']==600 and seq[-1]['shooter']!=seq[0]['shooter'],'return shot')
                returns+=int(seq[-1]['armor']==0)
                forced+=int(row['insertedRespawn'])
            require(len(row['angular'])==12,'stance/model')
            frozen+=sum(row['angular'].values())
            sweep=row['sweep']
            require([m['ms'] for m in sweep]==list(range(0,601,50)) and
                    all(m['damaged'] in (None,target) and bool(m['damaged'])==bool(m['selectable'])
                        for m in sweep),'fresh live shots')
            if target=='c8':
                require(sweep[7]['contacts']==0 and sweep[8]['contacts']==1 and
                        abs(sweep[8]['target'][2]+22.275)<1e-7,'C8 turn at #111')
            if sweep[0]['damaged']:
                exposed.append(pair)
            advancing+=sum(m['damaged'] is not None for m in sweep[1:])
        first=min(changed,key=lambda k:(changed[k]['tick'],k)) if changed else None
        results[name]=dict(widthMm=[round(p['w']*1000) for p in trial['add']],
                           static=frozen,recorded=live,otherAimAvailable=exposed,advancing=advancing,
                           handoffs=returns,forced=forced,changed=len(changed),
                           oldRoutesCrossed=sum(r['oldCellCovered'] is not None for r in changed.values()),
                           deckChanges=sum(d['deck']!=0 for k,d in changed.items() if not k.endswith('door')),
                           first=first,divergence=changed)
    fit=results['six-fit']
    require((fit['static'],fit['recorded'],len(fit['otherAimAvailable']),fit['advancing'],
             fit['handoffs'],fit['changed'])==(981,0,7,73,2,0),'combined fit')
    return results


def seal(dest):
    market.seal(dest)
    report=read(dest/'comparison.json')
    for phase in PHASES:
        raw=(WORK/phase/'isolation.json').read_bytes()
        meta=report['packages'][phase]
        require(market.restored(raw,meta)==raw,'publication stamp')
        meta['isolationSha256']=hashlib.sha256(raw).hexdigest()
    (dest/'isolation.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    save(dest/'plates.json',summarize(raw))
    save(dest/'comparison.json',report)
    verify(dest)


def verify(dest):
    market.verify(dest)
    raw=gzip.decompress((dest/'isolation.json.gz').read_bytes())
    report=read(dest/'comparison.json')
    for phase in PHASES:
        meta=report['packages'][phase]
        digest=hashlib.sha256(market.restored(raw,meta)).hexdigest()
        require(digest==meta['isolationSha256'],'divergent plate tests '+phase)
    require(market.restored(raw,report['packages']['after'])==raw,'after stamp')
    require(read(dest/'plates.json')==summarize(raw),'plate measures')
    print('PASS paired geometry and steering at 16 layouts, 48 orders per layout.')


if __name__=='__main__':
    op=sys.argv[1]
    if op in PHASES:
        game=Path(sys.argv[2]).resolve()
        walks(op,game,sys.argv[3])
        isolated(op,game)
    elif op=='isolate':
        isolated(sys.argv[2],Path(sys.argv[3]).resolve())
    elif op=='walks':
        walks(sys.argv[2],Path(sys.argv[3]).resolve(),sys.argv[4])
    elif op=='seal':
        seal(Path(sys.argv[2]))
    elif op=='verify':
        verify(Path(sys.argv[2]))
    else:
        raise ValueError(op)
