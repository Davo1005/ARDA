"""Wickflash published room checks and an isolated Salt steering experiment."""
from pathlib import Path
import shutil,sys
import threadwell_routes as tw
import larkstamp_routes as lk
from goldspoke_nav import QA,run,read,save,require
from drawell_rooms import read as unpack

ROOT=QA.parents[1]
WORK=ROOT/'.local-check/wickflash-nav'
ARCHIVE=ROOT/'game/verification/arda-worlds'
REF=ARCHIVE/'threadwell/routes'
LAST=ARCHIVE/'larkstamp/routes'
SERVER=tw.SERVER
tw.WORK=lk.WORK=WORK
lk.EXPERIMENT=WORK/'lab'
digest=lk.digest
compact=lk.compact

# The snapshot also carries recent history. Count only new entries in this
# particular room and check them against actual hit point and armour losses.
TAP="""
        JsonElement? entry=null;
        int historyCount=0;
        while(shooter.Outbox.TryRead(out var buffer)){
            using var payload=JsonDocument.Parse(buffer);
            if(!payload.RootElement.TryGetProperty("deviceImpacts",out var log))continue;
            foreach(var record in log.EnumerateArray()){
                long seq=record.GetProperty("sequence").GetInt64();
                if(seq<=last){historyCount++;continue;}
                if(entry.HasValue || seq!=last+1)throw new InvalidDataException("Impact sequence");
                entry=record.Clone();
            }
        }
"""
CHECK="""
        if(entry is {} h){
            last++;
            if(victim==null || h.GetProperty("sourceId").GetString()!=shooter.Id ||
               h.GetProperty("targetId").GetString()!=seats[victim].Id ||
               h.GetProperty("sourceSpawnSequence").GetInt32()!=shooter.SpawnSequence ||
               h.GetProperty("targetSpawnSequence").GetInt32()!=seats[victim].SpawnSequence ||
               h.GetProperty("slot").GetInt32()!=19 || h.GetProperty("outcome").GetString()!="hit" ||
               h.GetProperty("pulseSequence").GetInt32()!=sequence+1 ||
               h.GetProperty("armorLost").GetInt32()+h.GetProperty("hpLost").GetInt32()!=lost)
                throw new InvalidDataException("Incorrect sampled damage confirmation");
        }else if(victim!=null)throw new InvalidDataException("Hit missing from state");
        Marks.Add(new{shooter=Label(shooter),sequence=sequence+1,victim,lost,historyCount,
            newSequence=entry==null?(long?)null:last});
"""

def shoot(phase,pub):
    tmp=WORK/phase
    tmp.mkdir(exist_ok=True,parents=True)
    source=unpack(REF/'poses.json.gz')
    require(source['serverSha256']==read(REF/'comparison.json')['publications'][1]['serverSha256'],'source ledger')
    save(tmp/'reference-poses.json',source)
    # Input is a signed tape from a prior build. The room under test checks
    # every actor and heading after applying the original commands itself.
    s=(QA/'threadwell_routes.cs').read_text()
    s=s.replace('header.GetProperty("serverSha256").GetString()!=serverSha256',
                'header.GetProperty("serverSha256").GetString()!="'+source['serverSha256']+'"')
    r=(QA/'gatefoil_edges.cs').read_text().replace('var rows =','var evidence = new Dictionary<string,object>();\nvar rows =')
    pos=r.index('\n}\nFile.WriteAllText')
    r=r[:pos]+'\n'+lk.WITNESS+r[pos:]
    r=r.replace('void Place(','''File.WriteAllText(args[2],JsonSerializer.Serialize(evidence,new JsonSerializerOptions(JsonSerializerDefaults.Web)));
void Place(''')
    (tmp/'salt.cs').write_text(s)
    (tmp/'rose.cs').write_text(r)
    support=(QA/'BotNavigationChecks/RoomDamageReplay.cs').read_text()
    support=support.replace('private int samples;', '''private int samples;
    private long last;
    internal static List<object> Marks=[];''')
    support=support.replace('string? victim = null;',TAP+'\n        int lost=0;string? victim = null;')
    support=support.replace('victim = Label(p);','lost=Loadout.FullHealth-p.Loadout.Hp+Loadout.FullArmor-p.Loadout.Armor;victim = Label(p);')
    support=support.replace('        return victim;',CHECK+'\n        return victim;')
    (tmp/'room.cs').write_text(support)
    # Use a separate executable for each original top-level runner.
    for key in ('rose','salt'):
        dest=tmp/(key+'.cs')
        text=dest.read_text()
        marker='var result=new' if key=='salt' else 'File.WriteAllText(args[1]'
        dest.write_text(text.replace(marker,
            'File.WriteAllText(Path.Combine(' + ('dir' if key=='salt' else 'Path.GetDirectoryName(args[1])!') +
            ',"'+key+'-events.json"),JsonSerializer.Serialize(StationaryDamageRoom.Marks));\n'+marker))
        exe=tw.build(tmp/(key+'-build'),pub,[tmp/'room.cs',dest])
        run('dotnet',exe,pub,*([tmp/'room.json',tmp/'rays.json'] if key=='rose' else [tmp,'reference']))
    print(summary(tmp))

def summary(tmp):
    salt=read(tmp/'reference-impact.json')
    rose=read(tmp/'room.json')
    original=unpack(LAST/'rose.json.gz')
    require(salt['rows']==unpack(REF/'impact.json.gz')['rows'],'Salt hit changes')
    require(rose['server']==salt['serverSha256'] and rose['rows']==original['room']['rows'] and
        read(tmp/'rays.json')==original['rays'],'Rosevault hit changes')
    return dict(server=rose['server'],rose=rose['mapRevision'],salt=salt['mapRevision'],
        outcomes={k:event_counts(read(tmp/(k+'-events.json')),n) for k,n in [('rose',720),('salt',1680)]})

def event_counts(rows,n):
    require(len(rows)==n and all(bool(x['lost'])==bool(x['newSequence'])==bool(x['victim']) for x in rows),'feedback count')
    return dict(shots=n,hits=sum(bool(x['lost']) for x in rows),missWithHistory=sum(x['historyCount']>0 and not x['lost'] for x in rows))

# Only the steering test assemblies contain these hooks. The pulse checks
# above link directly to the two original publications.
FIELDS="""
    internal static bool Enabled;
    internal static int Sweeps, Corrections;
    private bool active;
    private BotPoint priorFeet;
    private long priorContact;
    private int tracked=-1;
    private bool bumped,attempted;
    private int nudges;
    private static bool Sweep(BotNavigationMesh m,BotPoint a,BotPoint b){
        Sweeps++;
        return m.CanWalk(a,b);
    }
"""
ADVANCE="""
        if(Enabled && active && destination.HasValue && Cursor>0 && entryCorner==null &&
           turnTarget==null && firstRun==0)
        {
            var alongX=Math.Abs(Cells[Cursor]-Cells[Cursor-1])==1;
            var current=alongX?position.X:position.Z;
            var old=alongX?priorFeet.X:priorFeet.Z;
            var slip=alongX?waypoint.Z-position.Z:waypoint.X-position.X;
            if(tracked!=Cursor){
                bumped=false; attempted=false; nudges=0;
            }else if(bot.WallContactSequence>priorContact) bumped=true;
            // Require a genuine collision and a subsequent update with
            // zero progress on this same run. Ignore drift on open paths.
            if(bumped && !attempted && current==old){
                attempted=true;
                if(Math.Abs(slip)>1e-8 && Math.Abs(slip)<ArrivalRadius &&
                    position.Distance(waypoint)>.5 && !Sweep(mesh,position,waypoint)){
                    var line=alongX?position with {Z=waypoint.Z}:position with {X=waypoint.X};
                    var offset=Math.CopySign(.0001,-slip);
                    BotPoint Edge(BotPoint p)=>alongX?p with {Z=p.Z+offset}:p with {X=p.X+offset};
                    if(Sweep(mesh,line,waypoint) && !Sweep(mesh,Edge(line),Edge(waypoint)))nudges=6;
                }
            }
            if(nudges>0){
                var margin=Math.CopySign(ArrivalRadius/2,slip);
                var side=alongX?position with {Z=waypoint.Z+margin}:position with {X=waypoint.X+margin};
                if(!Sweep(mesh,position,waypoint) && Sweep(mesh,position,side) && Sweep(mesh,side,waypoint)){
                    waypoint=side;
                    nudges--;
                    Corrections++;
                }else nudges=0;
            }
            priorFeet=position; priorContact=bot.WallContactSequence; tracked=Cursor;
        }
"""

def steering():
    source=(SERVER/'BotRoute.cs').read_text(encoding='utf8')
    source=source.replace('    internal const double ArrivalRadius',FIELDS+'    internal const double ArrivalRadius')
    source=source.replace('goal) =>\n        now >= retryAfter','goal) { if(destination != goal)active=false;\n        return now >= retryAfter')
    source=source.replace('destination.Value.Distance(goal) > 1);','destination.Value.Distance(goal) > 1); }')
    source=source.replace('Cells = mesh.Plan(position, goal, busy, avoid);',
                        'tracked=-1; active=true; nudges=0; Cells = mesh.Plan(position, goal, busy, avoid);')
    source=source.replace('private int avoid =','internal int avoid =')
    marker='        var movementYaw = Math.Atan2(waypoint.X - bot.X, waypoint.Z - bot.Z);'
    require(source.count(marker)==1 and 'active=false' in source,'source anchors')
    check=ADVANCE
    if WORK.name in ('delayed','held'):
        if WORK.name=='held':
            source=source.replace('tracked=-1; active=true;','tracked=-1; active=destination==null || destination==goal;')
        source=source.replace('private int nudges;','private int nudges;\n    private TimeSpan? stalled;')
        check=check.replace('bumped=false; attempted=false;', 'stalled=null; bumped=false; attempted=false;')
        check=check.replace('if(bumped && !attempted && current==old){','''if(bumped && current==old) stalled??=now;
            else stalled=null;
            if(!attempted && stalled is { } stop && now-stop>=TimeSpan.FromMilliseconds(400)){''')
    source=source.replace(marker,check+marker)
    return source

def pilot(pub,extended=False):
    tmp=lk.EXPERIMENT/'src'
    tmp.mkdir(exist_ok=True,parents=True)
    for p in SERVER.rglob('*.cs'):
        rel=p.relative_to(SERVER)
        if rel.parts[0] in ('obj','bin','wwwroot') or p.name in ('BotRoute.cs','Program.cs'):continue
        dst=tmp/rel
        dst.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(p,dst)
    (tmp/'BotRoute.cs').write_text(steering(),encoding='utf8')
    task=(QA/'larkstamp_routes.cs').read_text()
    marker='var options=new JsonSerializerOptions(JsonSerializerDefaults.Web);'
    probe=(QA/'wickflash_routes.cs').read_text()
    if extended:
        probe=probe.replace('200,350,400,450,600,750,800,850,1000,1200','1250,1300,1350,1400,1450,1500,1600,1700,1900,2200')
    (tmp/'Program.cs').write_text(task.replace(marker,probe+'\n'+marker).replace(
        'world.MapRevision,paths,rooms','world.MapRevision,paths,rooms,ordersTest'),encoding='utf8')
    project=tmp/'PrismYard.Server.csproj'
    shutil.copyfile(SERVER/project.name,project)
    run('dotnet','build',project,'-c','Release','--artifacts-path',lk.EXPERIMENT/'obj','-o',lk.EXPERIMENT/'bin',
        '-p:CheckoutPricingFile='+str(ROOT/'finance/shop-usd-v1.json'),'-v:q')
    lk.salt(pub,'pilot')

def global_run(pub):
    delayed=WORK.name in ('delayed','held')
    folder=WORK/('boundary-turn' if delayed else 'narrow-patrol')
    folder.mkdir(parents=True,exist_ok=True)
    text=steering().replace('class BotRoute','class TrialRoute').replace('bool Enabled;','bool Enabled=true;')
    (folder/'TrialRoute.cs').write_text(text,encoding='utf8')
    tw.global_run(pub,'Narrow' if delayed else False)

VARIANTS=('immediate','delayed','held')

def tally(data):
    old=unpack(LAST/'pilot.json.gz')['pilot']
    paths=data['paths']
    rooms=data['rooms']
    schedules=data['ordersTest']
    require(len(paths)==576 and all(x['arrived'] for x in paths) and paths[:288]==old['paths'][:288],'legacy cases')
    require(len(rooms)==8 and [r['result'] for r in rooms[::2]]==[r['result'] for r in old['rooms'][::2]],'room cases')
    require(len(schedules)==1360 and all(x['arrived'] for x in schedules),'orders')
    controls=[]
    for a,b in zip(paths[:288],paths[288:]):
        if a['trace']!=b['trace']:
            controls.append(dict(mode=a['mode'],team=a['team'],seat=a['seat'],hz=a['hz'],
                ticks=[a['ticks'],b['ticks']],contacts=[a['wallContactSequence'],b['wallContactSequence']]))
    changed=[dict(hz=a['hz'],pings=a['pings']) for a,b in zip(rooms[::2],rooms[1::2]) if a['result']!=b['result']]
    pairs=list(zip(schedules[:680],schedules[680:]))
    for a,b in pairs:
        require(all(a[k]==b[k] for k in ('gaze','hz','lifetime','gap','name','requested','target')),'scenario pairing')
        require(not a['enabled'] and b['enabled'] and all(b['hits'] and t>b['hits'][0] for t in b['adjusted']),'order correction')
    return dict(legacyChanged=controls,roomChanges=changed,
        equal=sum(a['ticks']==b['ticks'] for a,b in pairs),
        faster=sum(a['ticks']>b['ticks'] for a,b in pairs),
        slower=sum(a['ticks']<b['ticks'] for a,b in pairs),
        extraContact=sum(len(b['hits'])>len(a['hits']) for a,b in pairs),
        highlights=[dict(name=a['name'],hz=a['hz'],lifetime=a['lifetime'],ticks=[a['ticks'],b['ticks']],
                         plans=b['plans'],contact=b['hits'],adjust=b['adjusted'])
                    for a,b in pairs if a['gaze']=='east' and (a['name']!='both' or a['lifetime']==a['gap']==400)])

def verify(dest):
    report=read(dest/'comparison.json')
    for name,sha in report['evidence'].items():
        require(digest((dest/name).read_bytes())==sha,'evidence '+name)
    samples=unpack(dest/'shots.json.gz')
    require(aisle_results(unpack(dest/'aisle.json.gz'))==report['aisle'],'aisle check')
    totals={key:event_counts(samples[key],count) for key,count in [('rose',720),('salt',1680)]}
    require(len(report['publications'])==2 and all(x['outcomes']==totals for x in report['publications']),'shot totals')
    trials=unpack(dest/'trials.json.gz')
    require(late_result(unpack(dest/'late.json.gz'))==report['late'],'post-adjustment tests')
    for name in VARIANTS:
        require(tally(trials[name])==report['counts'][name],'replay '+name)
        require(trials[name]['ordersTest'][:680]==trials['immediate']['ordersTest'][:680],'baseline drift')
    held=report['counts']['held']
    require(held['slower']==held['extraContact']==0 and len(held['legacyChanged'])==2 and not held['roomChanges'],'stable order checks')
    prior=unpack(REF/'global.json.gz')['groups']
    for group,n in [('Visits',2368),('Pursuits',384),('Races',3072)]:
        rows=prior[group]['base']
        require(len(rows)==n and report['globalChecks'][group]==dict(count=n,sha256=[digest(compact(rows))]*4),'global '+group)
    print('PASS',totals,[(k,v['equal'],v['faster'],v['slower'],v['extraContact']) for k,v in report['counts'].items()])

def seal(dest):
    dest.mkdir(parents=True,exist_ok=True)
    pubs=[summary(WORK/stage) for stage in ('before','after')]
    shots={}
    for key in ('rose','salt'):
        a,b=[read(WORK/p/(key+'-events.json')) for p in ('before','after')]
        require(a==b,'events '+key)
        shots[key]=a
    trials={}
    dirs=[WORK,WORK/'delayed',WORK/'held']
    for name,d in zip(VARIANTS,dirs):
        trial=read(d/'pilot.json')
        for r in trial['rooms']:
            for k in ('ms','cpuMs','bytes'):r.pop(k)
        trials[name]=trial
    groups={}
    for group,body in [('Visits','visits'),('Pursuits','runs'),('Races',None)]:
        checks=[]
        for d,tag in [(WORK,'Base')]+[(d,'Narrow') for d in dirs]:
            rows=read(d/'global'/(tag+group+'.json'))
            if body:
                require(rows['assembly']==pubs[0]['server'],'publication binding')
                rows=rows[body]
            checks.append(digest(compact(rows)))
        groups[group]=dict(count=len(rows),sha256=checks)
    lk.packed(dest/'trials.json.gz',trials)
    lk.packed(dest/'shots.json.gz',shots)
    aisle=dict(shelf=read(WORK/'aisle/held-shelf.json'),returns=read(WORK/'aisle/check-salt-returns.json'))
    require(aisle['shelf']['serverSha256']==aisle['returns']['serverSha256']==pubs[0]['server'],'aisle build')
    lk.packed(dest/'aisle.json.gz',aisle)
    late=read(WORK/'late/held/pilot.json')
    require(late['paths']==trials['held']['paths'],'held trial reproduction')
    late=[x for x in late['ordersTest'] if x['name']=='both']
    lk.packed(dest/'late.json.gz',late)
    save(dest/'comparison.json',dict(publications=pubs,globalChecks=groups,
        late=late_result(late),
        aisle=aisle_results(aisle),
        counts={name:tally(data) for name,data in trials.items()},
        evidence={f:digest((dest/f).read_bytes()) for f in ('shots.json.gz','trials.json.gz','aisle.json.gz','late.json.gz')}))
    verify(dest)

def shelf_trial(pub):
    import re
    folder=QA/'ParallaxArrivals'
    route=WORK/'held/boundary-turn/TrialRoute.cs'
    require(route.read_text(encoding='utf8').startswith('namespace') and 'destination==null || destination==goal;' in route.read_text(),'run held-global first')
    tmp=WORK/'aisle'
    tmp.mkdir(exist_ok=True)
    sheet=tmp/'shelf.cs'
    sheet.write_text((QA/'springseal_routes.cs').read_text().replace('new BotRoute()','new TrialRoute()'))
    exe=tw.build(tmp/'shelf',pub,[sheet,route,QA/'BotNavigationChecks/RoomDamageReplay.cs'])
    run('dotnet',exe,pub,tmp,'held')
    links=re.findall(r'<Compile Include="([^"]+)"',(folder/'Parallax.csproj').read_text())
    files=[route]
    for i,s in enumerate(list(folder.glob('*.cs'))+[folder/f for f in links]):
        dest=tmp/(str(i)+'-'+s.name)
        dest.write_text(re.sub(r'\bBotRoute\b','TrialRoute',s.read_text(encoding='utf-8')),encoding='utf8')
        files.append(dest)
    exe=tw.build(tmp/'patrol',pub,files)
    run('dotnet',exe,pub,tmp/'check','Larkstamp','salt')

def aisle_results(data):
    old=read(REF/'shelf.json')
    shelf=data['shelf']
    require(all(old[k]==shelf[k] for k in old if k not in ('bots','serverSha256')),'shelf walks and sight')
    require(len(shelf['bots'])==len(old['bots'])==16,'all seats')
    changed=[]
    timings=[]
    endpoints=[]
    for a,b in zip(old['bots'],shelf['bots']):
        if a!=b:changed.append((a['team'],a['seat']))
        require(len(a['legs'])==len(b['legs'])==16,'all shelf legs')
        for i,(x,y) in enumerate(zip(a['legs'],b['legs'])):
            require(x['target']==y['target'] and x['contacts']==y['contacts'],'goal or contact change')
            if x['feet']!=y['feet']:endpoints.append(i+1)
            if x['ticks']!=y['ticks']:timings.append([i+1,x['ticks'],y['ticks']])
    require(changed==[('amber',1)] and timings==[[1,606,540]],'held shelf route')
    p=unpack(REF/'salt-returns.json.gz')
    require(p.keys()==data['returns'].keys() and all(p[k]==data['returns'][k] for k in p if k!='serverSha256'),'patrol or return change')
    return dict(legs=256,amberOneChangedFeet=endpoints,amberOneChangedTicks=timings,patrols=len(p['bots']))

def late_result(rows):
    pairs=list(zip(rows[:640],rows[640:]))
    require(len(rows)==1280 and all(r['arrived'] for r in rows),'late arrivals')
    for a,b in pairs:
        require(not a['enabled'] and b['enabled'] and all(a[k]==b[k] for k in
            ('hz','gaze','lifetime','gap','requested','target')),'late order control')
    def paired(a,b):
        return dict(hz=a['hz'],gaze=a['gaze'],lifetime=a['lifetime'],gap=a['gap'],
                    ticks=[a['ticks'],b['ticks']],hits=[a['hits'],b['hits']],adjusted=b['adjusted'],
                    requested=a['requested'],plans=[a['plans'],b['plans']])
    illustrated=[]
    for hz in (20,60):
        subset=[(a,b) for a,b in pairs if a['hz']==hz and a['gaze']=='east']
        illustrated.append(paired(*next((a,b) for a,b in subset if a['lifetime']==1300 and a['gap']==50)))
        illustrated.append(paired(*max(subset,key=lambda p:p[1]['ticks']-p[0]['ticks'])))
    return dict(scenarios=len(pairs),changedCourse=sum(bool(b['adjusted']) for a,b in pairs),
                slower=sum(b['ticks']>a['ticks'] for a,b in pairs),
                faster=sum(b['ticks']<a['ticks'] for a,b in pairs),
                extraContacts=sum(len(b['hits'])>len(a['hits']) for a,b in pairs),
                illustrations=illustrated)

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op.startswith(('delayed-','held-')):
        directory,op=op.split('-',1)
        WORK=tw.WORK=lk.WORK=WORK/directory
        lk.EXPERIMENT=WORK/'lab'
    if op in ('before','after'):
        shoot(op,arg)
    elif op=='pilot':
        pilot(arg)
    elif op=='extended':
        WORK=tw.WORK=lk.WORK=WORK/'late'/'held'
        lk.EXPERIMENT=WORK/'lab'
        pilot(arg,True)
    elif op=='global':
        global_run(arg)
    elif op=='seal':
        seal(arg)
    elif op=='verify':
        verify(arg)
    elif op=='shelf':
        shelf_trial(arg)
    else:
        raise ValueError(op)
