"""Rosevault movement and occupied corner controls, with isolated Salt trials."""
from pathlib import Path
import sys, json, gzip, hashlib, shutil
from drawell_rooms import read as unpack
from goldspoke_nav import QA,read,save,require,run
import claywing_routes as clay
import threadwell_routes as tw

ROOT=QA.parents[1]
WORK=ROOT/'.local-check/larkstamp-nav'
SERVER=tw.SERVER
EXPERIMENT=WORK/'lab'

def compile_salt():
    tmp=EXPERIMENT/'src'
    tmp.mkdir(parents=True,exist_ok=True)
    for p in SERVER.rglob('*.cs'):
        rel=p.relative_to(SERVER)
        if rel.parts[0] in ('obj','bin','wwwroot') or p.name in ('BotRoute.cs','Program.cs'):continue
        dest=tmp/rel
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(p,dest)
    # The settled branch from Threadwell, gated by an in-process QA switch.
    source=(SERVER/'BotRoute.cs').read_text(encoding='utf8')
    source,code=tw.variant(source,True)
    code=code.replace('if (position.Distance(waypoint) > .5',tw.BOUNDARY+'                if (tangent && position.Distance(waypoint) > .5')
    source=source.replace('private int watched=', 'internal static bool Enabled;\n    private bool redirect;\n    private int watched=')
    source=source.replace('watched=-1; Cells = mesh.Plan','redirect=destination is { } old && old!=goal; watched=-1; Cells = mesh.Plan')
    code=code.replace('if (Cursor > 0', 'if (Enabled && !redirect && Cursor > 0')
    marker='        var movementYaw = Math.Atan2(waypoint.X - bot.X, waypoint.Z - bot.Z);'
    require(source.count(marker)==1 and 'Enabled && !redirect' in code,'pilot hook')
    source=source.replace(marker,code+marker).replace('private int avoid =','internal int avoid =')
    (tmp/'BotRoute.cs').write_text(source,encoding='utf8')
    shutil.copyfile(QA/'larkstamp_routes.cs',tmp/'Program.cs')
    project=tmp/'PrismYard.Server.csproj'
    shutil.copyfile(SERVER/project.name,project)
    run('dotnet','build',project,'-c','Release','--artifacts-path',EXPERIMENT/'obj','-o',EXPERIMENT/'bin',
        '-p:CheckoutPricingFile='+str(ROOT/'finance/shop-usd-v1.json'),'-v:q')

def salt(pub,kind):
    run('dotnet',EXPERIMENT/'bin/PrismYard.Server.dll',pub,WORK,kind)

WITNESS="""
    object Shoot(Player source,Player target,double angle) {
        double dx=Math.Sin(angle),dz=Math.Cos(angle);
        if(!Arena.TryTargetDistance(source,target,dx,dz,out var entry,out var along)) throw new InvalidDataException("Missed radius");
        var slope=(target.TorsoY-source.TorsoY)/along;
        var solid=world.TracePulse(source.X,source.TorsoY,source.Z,dx,dz,slope,entry);
        int? blocker=null;
        for(int j=0;solid.HasValue&&j<world.Blocks.Count;j++){
            var b=world.Blocks[j];
            if(Arena.PulseBlockEntry(source.X,source.Z,dx,dz,entry,b) is {} d&&Math.Abs(d-solid.Value.Distance)<1e-9){blocker=j;break;}
        }
        var received=room.FireAt(source,angle,source.Crouching);
        if((received==null)!=(solid!=null)||solid!=null&&blocker!=(site=="north"?72:70))
            throw new InvalidDataException("Unexpected shot or blocker");
        var block=world.Blocks[site=="north"?72:70];
        var x=block.X+block.W/2*(site=="north"?-1:1);
        var z=block.Z+block.D/2*(site=="north"?1:-1);
        var cornerOffsetMm=((x-source.X)*dz-(z-source.Z)*dx)*1000;
        return new{angle,entry,along,slope,received,blocker,solid,cornerOffsetMm};
    }
    evidence[$"{site}/{stance}/{step}"]=new{
        direct=Shoot(player,rival,centre),graze=Shoot(player,rival,yaw),
        reverse=Shoot(rival,player,centre+Math.PI),reverseGraze=Shoot(rival,player,centre+Math.PI+Math.Asin(offset/gap))
    };
"""

def capture(pub,phase,reference):
    tmp=WORK/phase
    tmp.mkdir(parents=True,exist_ok=True)
    src=(QA/'gatefoil_edges.cs').read_text()
    src=src.replace('var rows =','var evidence = new Dictionary<string,object>();\nvar rows =')
    pos=src.index('\n}\nFile.WriteAllText')
    src=src[:pos]+'\n'+WITNESS+src[pos:]
    src=src.replace('void Place(','''File.WriteAllText(args[2],JsonSerializer.Serialize(evidence,new JsonSerializerOptions(JsonSerializerDefaults.Web)));
void Place(''')
    hit=tmp/'probes.cs'
    hit.write_text(src)
    exe=tw.build(tmp/'shot',pub,[hit,QA/'BotNavigationChecks/RoomDamageReplay.cs'])
    run('dotnet',exe,pub,tmp/'room.json',tmp/'rays.json')
    if reference:
        require((tmp/'room.json').read_bytes()==reference.read_bytes(),'prior samples mismatch')
    clay.native(tmp,pub)
    path=read(tmp/'camera.json')
    path['path']=[[-36.55,57.15],[-36.55,61.25],[-34.99,61.25],[-36.55,61.25],[-42.6,61.25],
                  [-42.6,53.60],[-36.55,53.60],[-36.55,55.99],[-36.55,57.15]]
    save(tmp/'bend.json',path)
    shots={k:[r['x'],r['z'],r['centre']] for k,r in read(tmp/'room.json')['rows'].items() if k.endswith('/SS/0')}
    shots.update({k+'-return':[r['tx'],r['tz'],r['heading']]for k,r in read(tmp/'room.json')['rows'].items() if k.endswith('/SS/0')})
    save(tmp/'shots.json',shots)
    run('dotnet',tmp/'bin/BotNavigationChecks.dll',pub,tmp/'loop.json',tmp/'bend.json',tmp/'shots.json')

def compact(d):
    return json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()

def digest(d):
    return hashlib.sha256(d).hexdigest()

def packed(path,value):
    path.write_bytes(gzip.compress(compact(value),mtime=0))

def extract(pub):
    def summary(walk):
        doc=read(pub/(walk+'.json'))
        return {k:doc[k] for k in ('mapRevision','server')}, {k:v for k,v in doc.items() if k not in ('mapRevision','server')}
    publication,station=summary('station')
    other,loop=summary('loop')
    meta,room=summary('room')
    require(publication==other==meta,'different local builds')
    camera=read(pub/'camera.json')
    stats=clay.compare(station,camera)
    for part in (station,loop):
        for v in part['human']:
            for leg in v['legs']:
                leg['frameHash']=digest(compact(leg.pop('frames')))
    for leg in camera['runs']:
        leg['frameHash']=digest(compact(leg.pop('frames')))
    return publication,dict(station=station,loop=loop,camera=camera,room=room,
                             rays=read(pub/'rays.json'),prior=stats)

def inspect(doc):
    walk=doc['loop']
    rows=doc['room']['rows']
    require(len(rows)==120 and doc['room']['radius']==.45 and rows.keys()==doc['rays'].keys(),'pose count')
    edge={}
    for site,solid in (('north',72),('shelf',70)):
        for stance in ('SS','SC','CS','CC'):
            marks={}
            for step in [-5,-1,*range(13)]:
                key=f'{site}/{stance}/{step}'
                row,rays=rows[key],doc['rays'][key]
                require(row['stance']==stance and not row['contacts'],'wrong pose')
                require(rays['direct']['received']==row['centreVictim'] and rays['graze']['received']==row['victim'],'legacy result')
                for ray,r in rays.items():
                    target=row['id'] if ray.startswith('reverse') else row['subject']
                    require(r['received']==(None if r['solid'] else target),'shot geometry')
                    require(r['blocker']==(solid if r['solid'] else None),'wrong corner')
                    if r['received']:
                        marks.setdefault(ray,[]).append(step)
            first=7 if site=='north' else 11 if stance[0]=='C' else 10
            require(marks['direct']==marks['reverse']==list(range(first,13)) and
                    marks['graze']==list(range(0 if site=='north' else -1,13)),'corner threshold')
            edge[site+'/'+stance]=marks
    walkers=walk['human']
    require([(x['team'],x['crouch'])for x in walkers]==[(t,c)for t in ('cyan','amber')for c in (False,True)],'teams')
    steps=[p for w in walkers for p in w['legs']]
    require(len(steps)==8 and all(p['min']>.573 for p in steps) and
            all(not w['replans'] and len(w['stops'])==4 and w['error']<.003 for w in walkers),'extra walks')
    bots=[p for w in walk['bots'] for p in w['legs']]
    require(len(bots)==288 and len(walk['bots'])==16 and all(p['plans']==1 and not p['contacts'] for p in bots),'extra orders')
    return dict(legacy=doc['prior'],extraWalkTicks=sum(p['t'] for p in steps),extraMinGap=min(p['min'] for p in steps),
        extraOrders=len(bots),extraOrderTicks=sum(p['ticks'] for p in bots),
        origins=len(rows),legacyDirect=sum(r['centreVictim'] is not None for r in rows.values()),
        legacyGrazing=sum(r['victim'] is not None for r in rows.values()),hitsAtCoveredCentre=sum(
            r['victim'] is not None and r['centreVictim'] is None for r in rows.values()),hitSteps=edge)

def pilot_report(salt):
    from statistics import median
    import collections
    p=salt['pilot']
    require(p['mapRevision']==salt['bench']['mapRevision'] and
            salt['source']==salt['reference']['turnSource'],'steering source')
    rows=p['paths']
    require(len(rows)==576 and all(x['arrived'] and x['gap']<.5 for x in rows),'pilot goals')
    before,after=rows[:288],rows[288:]
    keys=('mode','hz','seat','team')
    key=lambda r:tuple(r[k] for k in keys)
    require(len(set(map(key,before)))==288 and list(map(key,before))==list(map(key,after)),'retarget pairing')
    changed=[]
    for a,b in zip(before,after,strict=True):
        require(not a['enabled'] and b['enabled'] and a['mark']==b['mark'],'order setup')
        if a['trace']!=b['trace']:
            require(b['team']=='amber' and b['seat']==1,'unexpected seat')
            changed.append(dict(mode=b['mode'],hz=b['hz'],ticks=[a['ticks'],b['ticks']],
                contacts=[a['wallContactSequence'],b['wallContactSequence']],corrections=b['corrections'],
                extraSweeps=b['sweeps']))
    require(len(changed)==10,'unexpected number of interventions')
    avoided=[x for x in rows if x['mode'].lower().endswith('avoid')]
    busy=[x for x in rows if x['mode'].lower().endswith('busy')]
    require(len(avoided)==len(busy)==128 and not any(x['kept'] for x in avoided),'avoidance test')
    turns=[]
    for hz,tick in ((20,28),(60,93)):
        a,b=[x for x in rows if x['frames'] and x['hz']==hz]
        first=next(f for f in b['frames'] if f['wallContactSequence'])
        require(first['tick']==tick and first['x']==21.175 and first['z']<4.8,'corner contact')
        require(a['orders']==[0,hz*2//5,hz*4//5] and b['orders']==a['orders']+[hz*14//5],
                'replacement order')
        turns.append(dict(hz=hz,contact=first,shortMm=round((4.8-first['z'])*1000,6),
            difference=b['ticks']-a['ticks'],nudges=[v['tick'] for v in b['frames'] if v['adjusted']]))
    room=[]
    measures=[]
    for hz in (20,60):
        for pings in (False,True):
            def samples(records):
                return [x for x in records if x['hz']==hz and x['pings']==pings]
            a,b=samples(p['rooms'])
            require(not a['enabled'] and b['enabled'] and len(a['result']['players'])==
                len(b['result']['players'])==16,'full room')
            require((a['result']==b['result'])!=pings,'score control')
            for x in (a,b):
                y=x['result']
                room.append({k:x[k]for k in ('hz','pings','enabled','corrections','sweeps')}|
                    {k:y[k]for k in ('frames','updates','cyanScore','amberScore')})
            repeats=samples(salt['bench']['rooms'])
            require([x['enabled']for x in repeats]==[False,True,True,False]*6 and
                    all(x['result']['frames']==hz*5 for x in repeats),'benchmark clock')
            for enabled in (False,True):
                rows=[q for q in repeats if q['enabled']==enabled]
                require(len({digest(compact(r['result']))for r in rows})==1,'timing workload drift')
                measures.append(dict(hz=hz,pings=pings,enabled=enabled,
                    medianMs=round(median(r['ms']for r in rows),4),cpuMsTotal=sum(r['cpuMs']for r in rows),
                    medianBytes=median(r['bytes']for r in rows),sweeps=rows[0]['sweeps'],corrections=rows[0]['corrections']))
    controls=salt['counter']['paths']
    require(len(controls)==16 and salt['counter']['mapRevision']==p['mapRevision'],'heading set')
    for hz in (20,60):
        for enabled in (False,True):
            main=next(x for x in p['paths']if x['frames'] and x['hz']==hz and x['enabled']==enabled)
            tests=[x for x in controls if x['hz']==hz and x['enabled']==enabled]
            require({x['mode']for x in tests}=={'switchBack','freeYaw','west','diagonal'},'heading coverage')
            for x in tests:
                require(x['arrived'] and x['orders']==main['orders'] and x['ticks']==main['ticks']
                    and [f['wallContactSequence']for f in x['frames']]==[f['wallContactSequence']for f in main['frames']],
                    'heading sensitivity')
                if x['mode']=='switchBack':
                    require(main==x,'original heading changed')
    return dict(cases=288,headingTrials=16,changed=changed,turns=turns,rooms=room,perf=measures,
                busyRetainedAtStart=sum(x['kept']for x in busy),avoidedRetainedAtStart=0,
                modes=dict(collections.Counter(x['mode']for x in before)))

def salt_archive(dest):
    prior=ROOT/'game/verification/arda-worlds/threadwell/routes'
    tw.verify(prior)
    tw.tangent_check(prior)
    # Threadwell hashed its source as read on the original Windows machine.
    # The only non-ASCII text is the plus/minus symbol in a comment.
    route=(SERVER/'BotRoute.cs').read_bytes().replace(b'\r\n',b'\n')
    data=dict(pilot=read(WORK/'pilot.json'),bench=read(WORK/'bench.json'),counter=read(WORK/'counter.json'),
        reference=read(prior/'controls.json'),source=digest(route.decode('cp1252').encode()),
        fileSha=digest(route),trialSha=digest((EXPERIMENT/'src/BotRoute.cs').read_bytes()))
    require(data['pilot']['mapRevision']==read(prior/'comparison.json')['publications'][1]['mapRevision'],'pilot baseline')
    dest.mkdir(parents=True,exist_ok=True)
    packed(dest/'pilot.json.gz',data)
    save(dest/'retarget.json',pilot_report(data))

def seal(dest):
    editions=[extract(WORK/k) for k in ('before','after')]
    publications,docs=zip(*editions)
    require(docs[0]==docs[1],'published routes or impacts changed')
    require(publications[0]['mapRevision']!=publications[1]['mapRevision'],'missing new Rosevault edition')
    hashes={name:[tw.digest(WORK/phase/(name+'.json'))for phase in ('before','after')]
            for name in ('station','camera','room','loop','rays')}
    require(hashes['rays'][0]==hashes['rays'][1] and hashes['camera'][0]==hashes['camera'][1],'trace drift')
    dest.mkdir(parents=True,exist_ok=True)
    packed(dest/'rose.json.gz',docs[1])
    report=dict(publications=publications,sourceSha=hashes,summary=inspect(docs[1]),
        evidence={k:tw.digest(dest/k) for k in ('rose.json.gz','pilot.json.gz','retarget.json')})
    save(dest/'comparison.json',report)
    verify(dest)

def verify(dest):
    report=read(dest/'comparison.json')
    doc=unpack(dest/'rose.json.gz')
    require(inspect(doc)==report['summary'],'station check')
    for name,target in report['evidence'].items():
        require(tw.digest(dest/name)==target,'archive digest '+name)
    # A rebuild can change the DLL stamp. Pin the original sample data independently.
    require(len(report['publications'])==2 and digest(compact(doc['room']['rows']))==
            '23dedfaf85e9ddbf629c422fada6336c2a185e734e588af4ff310fe10c2ba3d2','prior room ledger')
    require(report['sourceSha']['camera'][0]==report['sourceSha']['camera'][1] and
            report['sourceSha']['rays'][0]==report['sourceSha']['rays'][1],'camera or shot change')
    pilot=unpack(dest/'pilot.json.gz')
    require(pilot_report(pilot)==read(dest/'retarget.json'),'pilot outcomes')
    print('PASS 120 aim samples, reciprocal controls, both walks, 1,088 bot legs.')
    print('Verified 288 paired Salt orders and 96 timing observations. Pilot unsuitable for release.')

def counter(pub):
    # Keep the exact order schedule and vary only the independent facing.
    # Copy the source into the private build, never patch the player server.
    source=(QA/'larkstamp_routes.cs').read_text(encoding='utf8')
    start=source.index('foreach(string mode')
    end=source.index('    BotRoute.Enabled=enabled;',start)
    source=source[:start]+'''foreach(string mode in new[]{"switchBack","freeYaw","west","diagonal"})
foreach(string team in new[]{"amber"})
for(int seat=0;seat<1;seat++)
{
'''+source[end:]
    source=source.replace('mode=="switchBack"?2:0','2').replace(
        'mode=="switchBack"?Math.PI/2:null','mode switch{"switchBack"=>Math.PI/2,"west"=>-Math.PI/2,"diagonal"=>Math.PI*.25,_=>(double?)null}')
    source=source.replace('if(team=="amber"&&seat==0&&mode=="switchBack")','if(team=="amber"&&seat==0)')
    source=source[:source.index('foreach(int hz',source.index('paths.Add('))]+source[source.index('var options='):]
    target=EXPERIMENT/'src/Program.cs'
    target.write_text(source,encoding='utf8')
    try:
        run('dotnet','build',EXPERIMENT/'src/PrismYard.Server.csproj','--no-restore','-c','Release',
            '--artifacts-path',EXPERIMENT/'obj','-o',EXPERIMENT/'alternate',
            '-p:CheckoutPricingFile='+str(ROOT/'finance/shop-usd-v1.json'),'-v:q')
        run('dotnet',EXPERIMENT/'alternate/PrismYard.Server.dll',pub,WORK,'counter')
    finally:
        shutil.copyfile(QA/'larkstamp_routes.cs',target)

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op=='pilot':
        compile_salt()
        salt(arg,'pilot')
    elif op=='bench':
        salt(arg,'bench')
    elif op=='salt':
        salt_archive(arg)
    elif op=='counter':
        counter(arg)
    elif op=='seal':
        seal(arg)
    elif op=='verify':
        verify(arg)
    elif op in ('before','after'):
        capture(arg,op,Path(sys.argv[3]) if len(sys.argv)>3 else None)
    else:
        raise ValueError(op)
