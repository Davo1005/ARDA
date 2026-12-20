"""Two-team Coalclay transit and private Coil Market lateral controls."""
import json, sys, os, hashlib, gzip, math, subprocess
from pathlib import Path
from inkflight_routes import gf, market, tw, QA, PHASES, ARCHIVE, run, read, save, require, archived
import clasp_nav, punchmark_nav as old
ROOT=QA.parents[1]
WORK=ROOT/'.local-check/quillfire-nav'
PIN=ARCHIVE/'pinwing/routes'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def native(pub,phase):
    # Generate fresh room reports, then replay the original ping driver on the
    # same publication. Only the archive comparison may normalise metadata.
    d=WORK/phase
    clasp_nav.play(phase,pub,WORK)
    exe=old.build('imprint_nav',pub,WORK/(phase+'-pings'))
    subprocess.run(['dotnet',exe,pub,d],env=dict(os.environ,IMPRINT_BENCH='0'),check=True)
    identity=read(d/'identity.json')
    require(identity['serverSha256']==sha((pub/'PrismYard.Server.dll').read_bytes()),'wrong server')
    ref=old.expected_for(identity,old.replay_inputs())
    print('identity',identity)
    print('changed', [key for key,v in ref.items() if v!=(d/(key+'.json')).read_bytes()])

def side(pub,phase):
    # Reuse the established room setup, angle sampling and route serialisation.
    # The generated harness and both in-memory layouts are private to the test.
    folder=WORK/('side-'+phase)
    folder.mkdir(parents=True,exist_ok=True)
    prior=(QA/'nutfall_routes.cs').read_text(encoding='utf8')
    base=gf.splice(prior,'object Ray(', 'var plates=', '')
    base=base[:base.index('foreach(var variant in new[]')]
    base=base.replace('bool raises','bool swap').replace('Team("cyan"),Team("amber")',
        'Team(swap?"amber":"cyan"),Team(swap?"cyan":"amber")')
    base=gf.splice(base,'..front.Cover.Select',',..plates]','..front.Cover')
    layout=(QA/'inkflight_routes.cs').read_text().split('ArenaBlock[] Six')[0]
    orders=(QA/'gatefoil_routes.cs').read_text()
    hooks=prior[prior.index('[UnsafeAccessor(UnsafeAccessorKind.Field,Name="clock")]'):]
    source=folder/'Side.cs'
    source.write_text('\n'.join([base,layout,(QA/'quillfire_routes.cs').read_text(),orders,hooks]))
    runner=tw.build(folder,pub,[source,QA/'BotNavigationChecks/RoomDamageReplay.cs'])
    (folder/'room.json').write_bytes(archived('rooms'))
    run('dotnet',runner,pub,folder/'room.json',folder/'sides.json')

def deck(pub,phase):
    # Query this package first. Even the three pin centres moved between builds.
    d=WORK/phase
    tmp=WORK/('deck-'+phase)
    tmp.mkdir(exist_ok=True,parents=True)
    spec=(QA/'sunplume_routes.csproj').read_text().replace('sunplume_routes.cs','quillfire_routes_deck.cs')
    project=tmp/'deck.csproj'
    project.write_text(spec.replace('<Compile Include="','<Compile Include="'+QA.as_posix()+'/'))
    run('dotnet','build',project,'-c','Release','--artifacts-path',tmp/'obj','-o',tmp/'bin','-v:q','-p:GameDir='+str(pub))
    run('node',QA/'quillfire_routes.mjs',pub,d,'targets')
    run('dotnet',tmp/'bin/BotNavigationChecks.dll',pub,d)
    run('node',QA/'quillfire_routes.mjs',pub,d,'lines')

def compare_walk(rows):
    shots=json.loads(rows['grazing'])+json.loads(rows['probes'])['shots']
    surfaces=clasp_nav.geometry(rows,shots,json.loads(rows['van']),json.loads(rows['fan']))
    require(not any(g['missing'] for g in surfaces['fan'].values()),'van edges')
    require(all(not surfaces[k]['missingIndices'] for k in ('sunplume','additional')),'unmarked shots')
    walk=json.loads(rows['walk'])['tracks']
    require(len({(x['team'],x['crouch'],x['direction']) for x in walk})==8,'directions')
    require(all(not t['bumps'] and len(t['arrivals'])==10 for t in walk),'route')
    goals=[a for t in walk for a in t['arrivals']]
    bots=json.loads(rows['probes'])['bots']
    require(len(bots)==84 and sum(p['outside'] for p in bots)==42,'bot count')
    require(all(p['plans']==1 and not p['bumps'] and p['error']<.3 for p in bots),'bot visits')
    returns=json.loads(rows['return'])
    require(len(returns['seats'])==32 and all(len(t['doors'])==7 for t in returns['seats']),'doors')
    require(len(returns['bots'])==2 and all(len(b['legs'])==30 for b in returns['bots']),'patrol')
    rooms=json.loads(rows['rooms'])
    require(len(rooms)==9 and sum(r['ping'] for r in rooms)==4 and not any(r['bumps'] for r in rooms),'rooms')
    ping=json.loads(rows['departure'])
    require(len(ping['cases'])==14 and all(not t['contacts'] for t in ping['cases']),'ping turns')
    require(len(ping['offsets'])==192 and all(not t['bumps'] for t in ping['offsets']),'offsets')
    tangents=json.loads(rows['triangles'])['fan']
    return dict(trajectories=len(walk),moves=sum(len(t['frames'])-1 for t in walk),
      atJarMetres=min(t['jarMargin'] for t in goals),passageMetres=min(t['passageMargin'] for t in goals),
      maxStopError=max(t['error'] for t in goals),botVisits=len(bots),maxBotError=max(t['error'] for t in bots),
      doors=sum(len(t['doors']) for t in returns['seats']),patrolLegs=sum(len(b['legs']) for b in returns['bots']),
      rooms=len(rooms),turns=len(ping['cases']),offsets=len(ping['offsets']),shots=surfaces,
      gateTangents={k:sum(g[k] for g in tangents) for k in ('probes','clear','loweredIntersections')})

def analyse_deck(deck,lines):
    quads=lines['quads']
    require(len(quads)==3 and len(lines['results'])==144,'quads')
    for q in quads:
        require(math.dist(q['centre'],[sum(axis)/4 for axis in zip(*q['pts'])])<1e-10,'centre')
    checks=iter(lines['results'])
    legs=deck['legs']
    require(len({(t['team'],t['crouch']) for t in legs})==4,'team or stance')
    for t in legs:
        require(len(t['stops'])==12 and t['home']<=.002 and t['bumps']==0,'return')
        for p in t['stops']:
            require(p['error']<=.002 and abs(p['y']-1.4)<1e-8,'deck')
            require(len(p['pins'])==3,'pin count')
            for i,ray in enumerate(p.pop('pins')):
                hit=next(checks)
                require(hit['team']==t['team'] and hit['low']==t['crouch'] and hit['view']==p['view']
                    and hit['index']==i and hit['side']==p['side'] and hit['ahead']==p['ahead'],'pairing')
                require(hit['first'][1:]==[quads[i]['id'],'rkNick'] and hit['exposed'] and ray['clear'],'hidden pin')
                x,y,z=quads[i]['centre']
                sn,cs=math.sin(p['yaw']),math.cos(p['yaw'])
                dz=(x-p['x'])*sn+(z-p['z'])*cs
                dx=(x-p['x'])*cs-(z-p['z'])*sn
                point=(562.5*dx/dz,562.5*(p['eye']-y)/dz)
                require(dz>0 and abs(point[0])<200 and abs(point[1])<112.5,'2x field')
                require(math.dist(point,hit['angle'])<1e-6 and math.dist(point,[ray['sx'],ray['sy']])<1e-6,'projection')
                corners=[]
                for x,y,z in quads[i]['pts']:
                    scale=562.5/((x-p['x'])*sn+(z-p['z'])*cs)
                    corners.append((scale*((x-p['x'])*cs-(z-p['z'])*sn),scale*(p['eye']-y)))
                edges=list(zip(corners,corners[1:]+corners[:1]))
                area=.5*abs(sum(a*d-b*c for (a,b),(c,d) in edges))
                width=area/max(math.dist(a,b) for a,b in edges)
                require(abs(width-hit['width'])<1e-7 and abs(area-hit['projectedPx'])<1e-7,'quad width')
    widths=[r['width'] for r in lines['results']]
    return dict(views=sum(len(t['stops']) for t in legs),clearCentres=len(widths),width1xPx=[min(widths),max(widths)],
        centres=[q['centre'] for q in quads],outAndBackTicks=[t['started']+t['visits']+t['returnTicks'] for t in legs]),legs

def shot_counts(rows):
    probes=json.loads(rows['probes'])['shots']
    groups=[('gate',json.loads(rows['grazing'])),('van',json.loads(rows['van']))]
    groups.extend((f'block{n}',[r for r in probes if r['index']==n]) for n in (11,47))
    outcomes={}
    for label,items in groups:
        for who in ['a1','c1']:
            for low in [False,True]:
                subset=[r for r in items if r['from']==who and r['low']==low]
                hits=sum(r['to']==r['victim'] for r in subset)
                outcomes[label+'/'+who+('/low' if low else '/upright')]=dict(hits=hits,blocked=len(subset)-hits)
    require(sum(r['hits'] for r in outcomes.values())==80 and sum(r['blocked'] for r in outcomes.values())==140,'directions')
    return outcomes

def analysis(data):
    prior=(PIN/'depth.json.gz').read_bytes()
    require(sha(prior)=='7589666394a24081849112278c49553032d7ea80d5cba2072a5e0636da6bc41a','Pinwing reference')
    reference=json.loads(gzip.decompress(prior))['variants']
    variants=data['variants']
    require(set(variants)=={'home','home25','exchange','exchange25'},'variants')
    trial={}
    for name,v in variants.items():
        swap=name.startswith('exchange')
        layout='pair25' if name.endswith('25') else 'base'
        def opposite(s):
            return (('c' if s[0]=='a' else 'a')+s[1:]) if swap and s else s
        require(reference[layout]['add']==v['add'],'plate')
        require({opposite(k):p for k,p in v['paths'].items()}==reference['base']['paths'],'route changed')
        require(len(v['paths'])==48 and len(v['series'])==40,'variants')
        require(all(r['arrived'] for r in v['paths'].values()),'48 bot legs')
        shots=angles=hits=others=0
        windows={}
        for key,seq in v['series'].items():
            a,b,policy,move=key.split('/')
            source,target=opposite(a),opposite(b)
            pair=source+'/'+target
            normal=pair+'/'+policy+'/'+move
            original=reference[layout]['rows'][pair]['sweep'][8]
            require([r['ms'] for r in seq]==list(range(400,1001,50)),'steps')
            require(seq[0]['found']==original['yaws'] and seq[0]['reachable']==original['clear'],'400ms')
            require(seq[0]['atNear']==[0,1.21,-22.275] and seq[0]['nearContact']==1,'near')
            nominal={'hold':0,'left':-3,'right':3,'leftTap':-.05625,'rightTap':.05625}[move]
            require(abs(seq[-1]['atNear'][0]-nominal)<1e-8,'endpoint')
            intended=[]
            redirected={}
            for i,r in enumerate(seq):
                hit=r['recipient']==b
                require(r['atNear'][2]==-22.275 and r['nearContact']==1,'movement past wall')
                require(r['atNear']==variants[name]['series'][f'{b}/{a}/{policy}/{move}'][i]['atNear']
                    and r['atFar']==variants[name]['series'][f'{b}/{a}/{policy}/{move}'][i]['atFar'],'reciprocal feet')
                if move in ('hold','leftTap','rightTap'):
                    require(hit==(target=='c8'),'stationary and short steps')
                require(hit==bool(r['found']) and r['count']>=r['reachable']>=len(r['found']),'recipient')
                require(r['chosen']==(r['found'][0] if hit else r['centre']),'aim')
                same=variants[name.replace('exchange','home')]['series'][normal][i]
                require(dict(r,recipient=opposite(r['recipient']))==same,'swapped direction')
                shots+=1
                angles+=r['count']
                if hit:
                    hits+=1
                    intended.append(r['ms'])
                elif r['recipient']:
                    others+=1
                    redirected[str(r['ms'])]=r['recipient']
            if not swap:
                windows[key]=dict(hitsMs=intended,intercepts=redirected)
        require((shots,hits,others)==((520,287,4) if name.endswith('25') else (520,289,6)),'lateral damage')
        trial[name]=dict(shots=shots,intended=hits,intercepted=others,noDamage=shots-hits-others,
            testedHeadings=angles,matchedRoutes=len(v['paths']),windows=windows)
    for key,w in trial['home']['windows'].items():
        if key.startswith('a'):
            require(w==trial['home25']['windows'][key],'changed inbound window')
    return trial

def ledger(reference,meta):
    # A larger distant scene changes only index sizes. Retain every hit record
    # and compare the exact bytes produced by the two fresh native runs.
    rows=old.expected_for(meta['identity'],reference)
    for key,field in (('nose','count'),('triangles','triangles')):
        stamp='"'+field+'":'
        previous=str(json.loads(rows[key])[field])
        rows[key]=rows[key].replace((stamp+previous).encode(),(stamp+str(meta['triangles'])).encode(),1)
    require({name:sha(raw) for name,raw in rows.items()}==meta['hashes'],'changed production ledger')
    return rows

def check_archive(dest,pair):
    ref=old.replay_inputs()
    decks={}
    sides=gzip.decompress((dest/'sides.json.gz').read_bytes())
    for phase in PHASES:
        meta=pair[phase]
        rows=ledger(ref,meta)
        identity=meta['identity']
        side=meta['market']
        require(side['sha256']==sha(market.restored(sides,side)) and side['server']==identity['serverSha256'],'Coil edition')
        payload={}
        for key in ('deck','lines'):
            raw=gzip.decompress((dest/(phase+'-'+key+'.json.gz')).read_bytes())
            require(meta[key]==sha(raw),key)
            payload[key]=json.loads(raw)
        require(all(payload['deck'][k]==identity[k] for k in ('serverSha256','mapRevision')),'deck identity')
        decks[phase],path=analyse_deck(**payload)
        # Badge-relative projection is allowed to change. The walking path is not.
        if phase=='before':
            original=path
        else:
            require(original==path,'movement changed')
    require(pair['before']['market']['mapRevision']==pair['after']['market']['mapRevision'],'Coil revision')
    require(pair['before']['identity']['mapRevision']!=pair['after']['identity']['mapRevision'],'Coalclay revision')
    return dict(walk=compare_walk(rows),directed=shot_counts(rows),deck=decks,market=analysis(json.loads(sides)))

def seal(dest):
    dest.mkdir(exist_ok=True,parents=True)
    ref=old.replay_inputs()
    pair={}
    for phase in PHASES:
        result=WORK/phase
        data={k:(result/(k+'.json')).read_bytes() for k in ref}
        sides=(WORK/('side-'+phase)/'sides.json').read_bytes()
        s=json.loads(sides)
        pair[phase]=meta=dict(identity=read(result/'identity.json'),triangles=json.loads(data['triangles'])['triangles'],
            hashes={k:sha(b) for k,b in data.items()},market=dict(server=s['server'],mapRevision=s['mapRevision'],sha256=sha(sides)))
        ledger(ref,meta)
        for key in ('deck','lines'):
            raw=(result/(key+'.json')).read_bytes()
            meta[key]=sha(raw)
            (dest/(phase+'-'+key+'.json.gz')).write_bytes(gzip.compress(raw,mtime=0))
    (dest/'sides.json.gz').write_bytes(gzip.compress(sides,mtime=0))
    summary=check_archive(dest,pair)
    save(dest/'comparison.json',dict(publications=pair,results=summary))
    print('Verified both editions',summary['deck'])

def verify(dest):
    report=read(dest/'comparison.json')
    summary=check_archive(dest,report['publications'])
    require(report['results']==summary,'summary mismatch')
    print('Verified',summary['walk']['moves'],'movement updates,',sum(v['shots'] for v in summary['market'].values()),'lateral room shots')

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op in PHASES:
        native(arg,op)
        deck(arg,op)
    elif op=='deck':deck(arg,sys.argv[3])
    elif op=='side':side(arg,sys.argv[3])
    elif op=='seal':seal(arg)
    elif op=='verify':verify(arg)
    else:raise ValueError(op)
