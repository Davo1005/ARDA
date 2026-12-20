"""Springseal. Test a preserved shelf approach against two native publications."""
from pathlib import Path
import gzip
import hashlib
import math
import json
import shutil
import sys
from goldspoke_nav import QA, require, run, read, save
import drawell_rooms as drawell

ROOT=QA.parents[1]
WORK=ROOT/'.local-check/springseal-nav'
LEDGER=WORK/'sealed'
PHASES=('before','after')
WINDOWS={(2,3):18,(4,1):34,(7,1):40}


def single(phase):
    # Use both archived tracks, including every approach step. The room
    # driver will compare the feet to each generated sample before firing.
    openings=read(LEDGER/f'{phase}-salt-openings.json')
    tracks=drawell.read(LEDGER/f'{phase}-salt-tracks.json.gz')
    require(tracks['mapRevision']==openings['mapRevision'],'trigger map')
    assignments=[]
    for r in openings['contacts']:
        if r['cyanToAmber'][0][1]!=r['first']:
            continue
        first=WINDOWS[r['cyan'],r['amber']]
        require(r['cyanToAmber'][0]==r['amberToCyan'][0]==[first,first],'one-step witness')
        def actor(key,t):
            seat=r[key]
            track=tracks['tracks'][key[0]+str(seat)+'-'+r[key+'Mark']]
            return dict(seat=seat,**dict(zip(('x','y','z','yaw','torsoY'),track[t],strict=True)))
        rows=[]
        for t in range(first+2):
            sight=dict(pulseReaches=t==first)
            rows.append(dict(cyan=actor('cyan',t),amber=actor('amber',t),
                             cyanToAmber=sight,amberToCyan=sight))
        assignments.append(dict(cyanMark=r['cyanMark'],samples=rows))
    require(len(assignments)==6,'single-tick count')
    save(LEDGER/f'{phase}-salt-single.json',dict(world='salt-archive',tickRate=60,
         mapRevision=tracks['mapRevision'],assignments=assignments))


def driver(name,phase,pub):
    tmp=WORK/f'{phase}-{name}'
    tmp.mkdir(exist_ok=True,parents=True)
    if name in ('early','approach','single','shelf'):
        spec=(QA/'wellmark_arrivals.csproj').read_text().replace(
            '<Compile Include="','<Compile Include="'+QA.as_posix()+'/')
        project=tmp/'pilot.csproj'
        cs=QA/'springseal_routes.cs'
        if name in ('early','approach','single'):
            # Extend the original timing probe only in scratch. Keep the
            # canonical 944-shot acceptance run and its ledger untouched.
            probe=(QA/'wellmark_arrivals.cs').read_text()
            first=probe.index('int[] ticks =')
            last=probe.index('if (ticks.Length',first)
            probe=probe[:first]+'int[] ticks = cyan==5 && amber==2 && !onA ? Enumerable.Range(230,33).ToArray() : [];\n'+probe[last:]
            if name=='approach':
                probe=probe.replace('new[] { "contact", "parked", "release" }','new[] { "contact" }')
                probe=probe.replace('Enumerable.Range(230,33)','Enumerable.Range(0,230)')
                probe=probe.replace('for (int tick = 1;', 'for (int tick = 0;').replace('tape.Add(', 'if(tick>0) tape.Add(')
            if name=='single':
                single(phase)
                probe=probe.replace('new[] { "contact", "parked", "release" }','new[] { "contact" }')
                probe=probe.replace('var ledgerName = policy == "release" ? "parked" : policy;', 'var ledgerName = "single";')
                probe=probe.replace('cyan==5 && amber==2 && !onA ? Enumerable.Range(230,33).ToArray() : []',
                                    'Enumerable.Range(frames.GetArrayLength()-3,3).ToArray()')
            count={'single':18,'approach':230,'early':99}[name]
            probe=probe.replace('rows.Count != 236',f'rows.Count != {count}').replace('-reopening.json','-'+name+'.json')
            probe=probe.replace(', C5/A2 BA open from tick 268 moving, 313 braking or 314 held.',f' in {name}.')
            cs=tmp/'early.cs'
            cs.write_text(probe)
        project.write_text(spec.replace((QA/'wellmark_arrivals.cs').as_posix(),cs.as_posix()))
    else:
        project=QA/(name+'.csproj')
    run('dotnet','build',project,'-c','Release','--artifacts-path',tmp/'obj','-o',tmp/'bin',
        '-p:GameDir='+str(pub),'-v:q')
    run('dotnet',tmp/'bin/BotNavigationChecks.dll',pub,LEDGER,phase)


def boundaries(pub):
    assets=pub/'wwwroot/assets'
    blocks=read(assets/'maps/salt-archive.json')['blocks']+read(assets/'frontlines.json')['salt-archive']['cover']
    for index,x,z in ((19,22.375,.15),(20,22.325,-3.385)):
        box=blocks[index]
        require(abs(box['x']+box['w']/2-x)<1e-9 and abs(box['z']-box['d']/2-z)<1e-9 and
                box['h']>1.21,'A2 interception boundary')


def capture(phase,pub,prior=None):
    boundaries(pub)
    LEDGER.mkdir(parents=True,exist_ok=True)
    label='Gatefoil' if phase=='before' else 'Springseal'
    if prior:
        require(phase=='before','reuse baseline only')
        for path in (prior/'sealed').glob('before-*'):
            shutil.copyfile(path,LEDGER/path.name)
        require(read(LEDGER/'before-salt.json')['serverSha256']==drawell.digest(pub/'PrismYard.Server.dll'),
                'different baseline')
    else:
        run(sys.executable,'-B',QA/'ParallaxArrivals/run.py',phase,pub,WORK,label,'--world','salt')
        driver('wellmark_arrivals',phase,pub)
    for name in ('drawell_rooms','early','approach','shelf','single'):
        driver(name,phase,pub)


EXTRA=('shelf','single','early','approach','salt-returns','salt-openings')


def packet(name):
    return name+'.json'+('.gz' if name.startswith('salt-') else '')


def analytics(dest):
    data={k:drawell.read(dest/packet(k)) for k in EXTRA}
    r=data['shelf']
    paths=[leg for row in r['people'] for leg in row['legs']]
    stops=[v for row in r['people'] for v in row['visits']]
    bots=[leg for row in r['bots'] for leg in row['legs']]
    require({(q['team'],q['low']) for q in r['people']}==
            {(side,low) for side in ('amber','cyan') for low in (False,True)},'stance and team')
    require(len(paths)==80 and len(stops)==44 and len(r['rays'])==48 and
            all(p['wallContactSequence']==0 for p in r['people']),'shelf walks')
    require(all(math.dist(tuple(p['goal'].values()),tuple(p['feet'].values()))<.0021 and p['minGap']>0
                for p in paths),'precise approach')
    require(len(bots)==256 and len(r['bots'])==16 and
            all(math.dist(tuple(p['target'].values()),tuple(p['feet'].values()))<.5 for p in bots),
            'all assigned orders')
    retry=[p for p in r['bots'] if p['redirects']]
    require(len(retry)==1 and (retry[0]['team'],retry[0]['seat'])==('amber',1) and
            [(m['kind'],m['tick']) for m in retry[0]['redirects']]==[('touch',47),('replan',121)] and
            retry[0]['redirects'][0]['closest']['index']==19,'known A1 corner')
    require(sum(p['contacts'] for p in bots)==1 and sum(p['plans'] for p in bots)==257,'retry count')
    require(all((q['hit'] is not None)==(q['x']<32.287) and
                q['canPass']==(q['x']>32.737) for q in r['rays']),'shelf edge')
    trials={k:data[k]['samples'] for k in ('single','early','approach')}
    for k,size in (('single',18),('early',99),('approach',230)):
        require(len(trials[k])==size and data[k]['acceptedShots']==size*4,'additional live shots '+k)
    for row in trials['early']:
        require(all(v is None for mode in ('duel','occupied') for v in row[mode].values()),'premature hit')
    single=[]
    for row in trials['single']:
        cyan,amber=row['cyan'],row['amber']
        hit=row['tick']==WINDOWS[cyan,amber]
        for mode in ('duel','occupied'):
            recipient=4 if mode=='occupied' and cyan==7 else cyan
            require(row[mode]==dict(cyanRecipient=f'a{amber}' if hit else None,
                                    amberRecipient=f'c{recipient}' if hit else None),'single opening')
        if hit:
            single.append(row)
    first=[]
    poses=drawell.read(dest/'poses.json.gz')['policies']['contact']['samples']
    for t,row in enumerate(trials['approach']):
        seen=12<=t<=64
        recipient='c2' if 12<=t<=14 else 'c5'
        require(row['tick']==t and row['duel']==dict(cyanRecipient='a2' if seen else None,
                amberRecipient='c5' if seen else None) and row['occupied']==dict(
                cyanRecipient='a2' if seen else None,amberRecipient=recipient if seen else None),'first interception')
        if 11<=t<=15:
            p=poses[t]['players']
            a,c=p['a2'],p['c2']
            yaw=poses[t]['aim']['a2']
            dx,dz=math.sin(yaw),math.cos(yaw)
            along=(c['x']-a['x'])*dx+(c['z']-a['z'])*dz
            lateral=abs((c['x']-a['x'])*dz-(c['z']-a['z'])*dx)
            def margin(x,z):
                return (a['x']+(z-a['z'])*dx/dz-x)*1000
            # These are X offsets at the southern ends of the two shelves,
            # distinct from perpendicular distance to C2's centre.
            first.append(dict(tick=t,yaw=yaw,along=along,sideMm=1000*lateral,
                              east19Mm=margin(22.375,.15),east20Mm=margin(22.325,-3.385),
                              occupied=row['occupied']['amberRecipient']))
    require([s['tick']for s in first if min(s['east19Mm'],s['east20Mm'])>0 and s['sideMm']<450]==
            [12,13,14],'C2 exposure')
    returns=data['salt-returns']
    edges=data['salt-openings']['contacts']
    require(len(edges)==128 and sum(len(row['cyanToAmber'])>1 for row in edges)==109 and
            len(single)==6 and len(returns['trips'])==4 and len(returns['doorReturns'])==32 and
            [len(p['turns']) for p in returns['bots']]==[49,49],'windows and returns')
    return dict(playerSteps=sum(p['ticks'] for p in paths),shelfVisits=len(stops),probeRays=len(r['rays']),
                shelfBotLegs=len(bots),shelfBotTicks=sum(p['ticks'] for p in bots),
                a1=retry[0]['redirects'],first=first,single=single,extraShots=1388)


def seal(dest):
    drawell.seal(WORK,dest)
    report=read(dest/'comparison.json')
    report['sourceDigests']={}
    for name in EXTRA:
        raw=[(LEDGER/f'{phase}-{name}.json').read_bytes() for phase in PHASES]
        for blob,pub in zip(raw,report['publications'],strict=True):
            d=json.loads(blob)
            require(d.get('revision',d.get('mapRevision'))==pub['mapRevision'] and
                    d['serverSha256']==pub['serverSha256'],'wrong assembly '+name)
        report['sourceDigests'][name]=[hashlib.sha256(b).hexdigest() for b in raw]
        target=dest/packet(name)
        target.write_bytes(gzip.compress(raw[1],mtime=0) if target.suffix=='.gz' else raw[1])
        report['sha256'][target.name]=drawell.digest(target)
    report['shelf']=analytics(dest)
    save(dest/'comparison.json',report)
    verify(dest)


def verify(dest):
    drawell.verify(dest)
    report=read(dest/'comparison.json')
    for name in EXTRA:
        path=dest/packet(name)
        raw=gzip.decompress(path.read_bytes()) if path.suffix=='.gz' else path.read_bytes()
        for pub,digest in zip(report['publications'],report['sourceDigests'][name],strict=True):
            copy=raw
            for key in ('mapRevision','serverSha256','release'):
                # The nested race in the openings record carries its own
                # copy of the map revision alongside the one on the envelope.
                copies=2 if name=='salt-openings' and key=='mapRevision' else 1
                copy=copy.replace(report['publications'][1][key].encode(),pub[key].encode(),copies)
            require(hashlib.sha256(copy).hexdigest()==digest,'different paired controls '+name)
    require(report['shelf']==analytics(dest),'new controls')
    print('PASS shelf walks, patrols, return controls, six one-tick windows and 1,388 supplemental shots.')


if __name__=='__main__':
    op=sys.argv[1]
    if op in PHASES:
        capture(op,Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve() if len(sys.argv)>3 else None)
    elif op in ('shelf','early','approach','single'):
        driver(op,sys.argv[2],Path(sys.argv[3]).resolve())
    elif op=='seal':
        seal(Path(sys.argv[2]))
    elif op=='verify':
        verify(Path(sys.argv[2]))
    else:
        raise ValueError(op)
