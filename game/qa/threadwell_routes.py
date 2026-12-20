"""Threadwell. Face controls and a steering trial in an isolated QA assembly."""
from pathlib import Path
import gzip,hashlib,json,shutil,sys,re
import springseal_routes as old
from goldspoke_nav import QA,run,require,read,save

ROOT=QA.parents[1]
WORK=old.WORK=ROOT/'.local-check/threadwell-nav'
LEDGER=old.LEDGER=WORK/'sealed'
SERVER=ROOT/'game/work/full-game/PrismYard.Server'
PHASES=('before','after')
digest=old.drawell.digest

def build(tmp,pub,files):
    tmp.mkdir(parents=True,exist_ok=True)
    spec=(QA/'goldfold_checks.csproj').read_text()
    spec=spec[:spec.index('    <Compile')]+''.join('    <Compile Include="'+p.as_posix()+'" />\n' for p in files)+spec[spec.index('    <Reference'):]
    project=tmp/'trial.csproj'
    project.write_text(spec)
    run('dotnet','build',project,'-c','Release','--artifacts-path',tmp/'obj','-o',tmp/'bin','-p:Publication='+str(pub),'-v:q')
    return tmp/'bin/BotNavigationChecks.dll'

def impact(phase,pub):
    exe=build(WORK/f'impact-{phase}',pub,[QA/'threadwell_routes.cs',QA/'BotNavigationChecks/RoomDamageReplay.cs'])
    run('dotnet',exe,pub,LEDGER,phase)

def capture(phase,pub,prior=None):
    LEDGER.mkdir(exist_ok=True,parents=True)
    old.boundaries(pub)
    if prior:
        require(phase=='before','can reuse only Springseal')
        for f in (prior/'sealed').glob('after-*.json*'):
            shutil.copyfile(f,LEDGER/f.name.replace('after-','before-'))
        require(read(LEDGER/'before-salt.json')['serverSha256']==digest(pub/'PrismYard.Server.dll'),'baseline binary')
    else:
        run(sys.executable,'-B',QA/'ParallaxArrivals/run.py',phase,pub,WORK,'Springseal' if phase=='before' else 'Threadwell','--world','salt')
        old.driver('wellmark_arrivals',phase,pub)
        old.driver('drawell_rooms',phase,pub)
    impact(phase,pub)
    if not prior:
        for name in ('early','approach','single','shelf'):
            old.driver(name,phase,pub)

# Never copy or overwrite a production DLL. Compile a second type in the
# test assembly and switch only the QA harness constructors to that type.
PILOT="""
        if (Cursor > 0 && entryCorner == null && turnTarget == null && firstRun == 0)
        {
            var horizontal = Math.Abs(Cells[Cursor]-Cells[Cursor-1]) == 1;
            var slip = horizontal ? waypoint.Z-position.Z : waypoint.X-position.X;
            if (Math.Abs(slip) > 1e-7 && Math.Abs(slip) < ArrivalRadius &&
                !mesh.CanWalk(position,waypoint))
            {
                var margin = Math.CopySign(ArrivalRadius/2,slip);
                var next = horizontal
                    ? new BotPoint(position.X+Math.CopySign(.4,waypoint.X-position.X),waypoint.Z+margin)
                    : new BotPoint(waypoint.X+margin,position.Z+Math.CopySign(.4,waypoint.Z-position.Z));
                if (position.Distance(waypoint) > .5 && mesh.CanWalk(position,next) && mesh.CanWalk(next,waypoint))
                    waypoint = next;
            }
        }
"""

def trial(pub,patched=True,patrol=False,narrow=False,boundary=False):
    name='settled' if boundary=='Settled' else 'boundary' if boundary else 'narrow' if narrow else 'trial' if patched else 'control'
    tmp=WORK/(name+('-patrol' if patrol else '-turn'))
    tmp.mkdir(exist_ok=True,parents=True)
    source=(SERVER/'BotRoute.cs').read_text().replace('sealed class BotRoute','sealed class TrialRoute')
    marker='        var movementYaw = Math.Atan2(waypoint.X - bot.X, waypoint.Z - bot.Z);'
    require(source.count(marker)==1,'pilot insertion')
    route=tmp/'TrialRoute.cs'
    source,code=variant(source,narrow)
    if boundary:
        code=code.replace('if (position.Distance(waypoint) > .5',BOUNDARY+'                if (tangent && position.Distance(waypoint) > .5')
    if boundary=='Settled':
        source=source.replace('private int watched=', 'private bool redirect;\n    private int watched=')
        source=source.replace('watched=-1; Cells = mesh.Plan','redirect=destination is { } old && old!=goal; watched=-1; Cells = mesh.Plan')
        code=code.replace('if (Cursor > 0', 'if (!redirect && Cursor > 0')
    route.write_text(source.replace(marker,code+marker) if patched else source)
    if patrol:
        folder=QA/'ParallaxArrivals'
        links=re.findall(r'<Compile Include="([^"]+)"',(folder/'Parallax.csproj').read_text())
        files=[route]
        for i,s in enumerate(list(folder.glob('*.cs'))+[folder/f for f in links]):
            dest=tmp/(str(i)+'-'+s.name)
            dest.write_text(re.sub(r'\bBotRoute\b','TrialRoute',s.read_text(encoding='utf-8')))
            files.append(dest)
        exe=build(tmp,pub,files)
        run('dotnet',exe,pub,tmp/'before','Springseal','salt')
        return
    shelf=(QA/'springseal_routes.cs').read_text().replace('new BotRoute()','new TrialRoute()')
    shelf=shelf.replace('var redirects=new List<object>();','var redirects=new List<object>();var frames=new List<object>();')
    condition='if(p.WallContactSequence!=before){'
    shelf=shelf.replace(condition,"""if(seat==0&&team=="amber"&&legs.Count==0&&t<160)
                frames.Add(new{tick=t+1,p.X,p.Z,p.Yaw,route.Cursor,p.WallContactSequence});
            """+condition).replace('spawn,legs,redirects,trace=Hash(ms)','spawn,legs,redirects,frames,trace=Hash(ms)')
    shelf=shelf.replace('people,bots,rays};','people,bots,rays,TrialRoute.Sweeps,TrialRoute.Corrections};')
    runner=tmp/'shelf.cs'
    runner.write_text(shelf)
    exe=build(tmp,pub,[route,runner,QA/'BotNavigationChecks/RoomDamageReplay.cs'])
    run('dotnet',exe,pub,WORK,name)
    records=read(WORK/(name+'-shelf.json'))['bots']
    original=read(LEDGER/'before-shelf.json')['bots']
    print(name,[(q['team'],q['seat']) for q,r in zip(records,original) if q['trace']!=r['trace']])
    a=records[8]
    print(a['legs'][0],a['redirects'],a['frames'][46])

# In the bounded experiment, look only after a sign change across
# a combined cardinal run. Continue while on the wrong side, up to 6 updates.
COUNTERS="""
    internal static int Sweeps=0, Corrections=0;
    private int watched=-1, budget;
    private double previousSlip;
    private static bool Sweep(BotNavigationMesh mesh,BotPoint a,BotPoint b)
    {
        Sweeps++;
        return mesh.CanWalk(a,b);
    }
"""
LIMIT="""
            if (watched != Cursor) { watched = Cursor; budget = 0; }
            else if (previousSlip*slip < 0) budget = 6;
            previousSlip=slip;
"""
def variant(source,narrow):
    code=PILOT.replace('mesh.CanWalk(','Sweep(mesh,').replace('waypoint = next;', '{ Corrections++; waypoint = next; }')
    state=COUNTERS
    if narrow:
        code=code.replace('if (Math.Abs(slip) >',LIMIT+'            if (budget > 0 && --budget >= 0 && Math.Abs(slip) >')
        source=source.replace('Cells = mesh.Plan(position, goal, busy, avoid);','watched=-1; Cells = mesh.Plan(position, goal, busy, avoid);')
    else:
        state=state.replace('private int watched=-1, budget;','').replace('private double previousSlip;','')
    return source.replace('internal const double ArrivalRadius',state+'    internal const double ArrivalRadius'),code

def sha(blob):
    return hashlib.sha256(blob).hexdigest()

def uncompressed(path):
    data=path.read_bytes()
    return gzip.decompress(data) if path.suffix=='.gz' else data

def seal(dest):
    old.seal(dest)
    original=read(LEDGER/'before-shelf.json')
    cases={}
    for name in ('control','trial','narrow'):
        r=read(WORK/(name+'-shelf.json'))
        require(r['people']==original['people'] and r['rays']==original['rays'],'walk or shelf changed')
        require(r['serverSha256']==original['serverSha256'] and r['mapRevision']==original['mapRevision'],'pilot build')
        cases[name]=dict(sweeps=r['sweeps'],corrections=r['corrections'],bots=r['bots'])
    trial=dest/'steering.json.gz'
    trial.write_bytes(gzip.compress(json.dumps(cases,separators=(',',':')).encode(),mtime=0))
    impact=dest/'impact.json.gz'
    impact.write_bytes(gzip.compress((LEDGER/'after-impact.json').read_bytes(),mtime=0))
    ledgers={}
    for key in ('contact','parked','tracks','openings','returns'):
        name=f'before-salt-{key}.json'+('.gz' if key=='tracks' else '')
        ledgers[key]=[sha(uncompressed(directory/name)) for directory in (LEDGER,WORK/'narrow-patrol')]
    save(dest/'controls.json',dict(inputs=[digest(LEDGER/f'{phase}-impact.json') for phase in PHASES],
        turnSource=sha((SERVER/'BotRoute.cs').read_text().encode()),
        hashes={p.name:digest(p) for p in (trial,impact)},springsealVsPilot=ledgers,summary=inspect(dest)))
    verify(dest)

def inspect(dest):
    impact=old.drawell.read(dest/'impact.json.gz')
    require(impact['stanceOrder']==['a2','c2','c5'],'stance order')
    seen=set()
    for row in impact['rows']:
        t,a,b=row['tick'],row['origin'],row['aim']
        require(10<=t<=16 and row['model'] in ('wayfinder','signal','fitter') and
                len(row['stance'])==3 and set(row['stance'])<=set('SC') and
                (a,b) in (('a2','c5'),('c5','a2'),('a2','c2'),('c2','a2')),'fixture')
        seen.add((row['model'],t,row['stance'],a,b))
        aimed='c2' not in (a,b)
        expected=b if t>=12 and aimed else None
        intercept=a=='a2' and b=='c5' and 12<=t<=14
        require(row['recipient']==('c2' if intercept else expected) and row['duel']==row['withoutC2']==expected
                and row['repeat']==aimed,'recipient mismatch')
        block=None if expected else 19 if a=='a2' and t<=13 else 20
        require(row['candidates'][b]['solid']==block,'cover mismatch')
        if intercept:
            near,far=[row['candidates'][seat] for seat in ('c2','c5')]
            require(near['solid'] is None and near['along']<far['along'] and abs(near['side'])<.45,'C2 handoff')
    require(len(seen)==len(impact['rows'])==672,'missing impact rows')
    stored=read(dest/'shelf.json')['bots']
    cases=old.drawell.read(dest/'steering.json.gz')
    results={}
    for name,entry in cases.items():
        bots=entry['bots']
        require(len(bots)==16 and all(len(p['legs'])==16 for p in bots),'orders')
        for i,p in enumerate(bots):
            if i!=8 or name=='control':
                require({k:v for k,v in p.items() if k!='frames'}==stored[i],'unrelated trace changed')
        a=bots[8]
        changed=[(i+1,j+1) for i,p in enumerate(bots) for j,m in enumerate(p['legs'])
                 if m['ticks']!=stored[i]['legs'][j]['ticks']]
        legs=[v for p in bots for v in p['legs']]
        require(all(v['target']==stored[i]['legs'][j]['target'] and
                    sum((f-g)**2 for f,g in zip(v['target'].values(),v['feet'].values()))<.25
                    for i,p in enumerate(bots) for j,v in enumerate(p['legs'])),'wrong destination')
        contacts=sum(v['contacts'] for v in legs)
        plans=sum(v['plans'] for v in legs)
        base=name=='control'
        require(changed==([] if base else [(9,1)]) and contacts==int(base) and plans==256+int(base)
                and a['legs'][0]['ticks']==(606 if base else 510),'unexpected steering')
        first=next((q['tick'] for q,r in zip(a['frames'],cases['control']['bots'][8]['frames']) if q!=r),None)
        require(first==(None if base else 17),'unexpected first correction')
        clearances=[(f['z']-4.8)*1000 for f in a['frames'] if 21.175<=f['x']<=22.825]
        require(min(clearances)<-12.19 if base else min(clearances)>5,'west corner')
        results[name]=dict(firstChange=first,tick47=a['frames'][46],firstLeg=a['legs'][0],
            minimumSampledZOffsetMm=min(clearances),finalFeet=a['legs'][-1]['feet'],
            sweeps=entry['sweeps'],corrections=entry['corrections'],ticks=sum(v['ticks'] for v in legs),
            contacts=contacts,plans=plans)
    require(0<results['narrow']['sweeps']<results['trial']['sweeps'],'pilot work')
    broad,narrow=[cases[k]['bots'][8] for k in ('trial','narrow')]
    require(narrow['frames']==broad['frames'] and broad['legs'][:-1]==narrow['legs'][:-1] and
            narrow['legs'][-1]==stored[8]['legs'][-1] and narrow['legs'][-1]!=broad['legs'][-1],
            'A1 return effect changed')
    return dict(room=672,duel=672,omission=336,redirectedToC2=72,turn=results)

def verify(dest):
    old.verify(dest)
    controls=read(dest/'controls.json')
    for name,expected in controls['hashes'].items():
        require(digest(dest/name)==expected,'control hash')
    pubs=read(dest/'comparison.json')['publications']
    for pub,expected in zip(pubs,controls['inputs'],strict=True):
        raw=uncompressed(dest/'impact.json.gz')
        for field in ('mapRevision','serverSha256'):
            raw=raw.replace(pubs[1][field].encode(),pub[field].encode(),1)
        require(sha(raw)==expected,'impact source')
    evidence=controls['springsealVsPilot']
    require(set(evidence)=={'contact','parked','tracks','openings','returns'} and
            all(a==b for a,b in evidence.values()),'other Salt routes changed')
    require(inspect(dest)==controls['summary'],'control summary')
    print('PASS 1,680 first-recipient shots and independent A1 turn trial.')

def global_run(pub,boundary=False):
    # Both variants run in one assembly. Keep the original DLL identity
    # guards bound to the publication containing the real movement rules.
    tmp=WORK/'global'
    tmp.mkdir(parents=True,exist_ok=True)
    files=[WORK/('settled-turn' if boundary=='Settled' else 'boundary-turn' if boundary else 'narrow-patrol')/'TrialRoute.cs']
    entry=['using System.Text.Json;', 'using PrismYard.Server;',
           'var worlds=new WorldCatalog(Path.Combine(args[0],"wwwroot")).Worlds;']
    for mode in ((boundary,) if boundary else ('Base','Narrow')):
        def route(text):
            if mode!='Base':
                text=re.sub(r'\bBotRoute\b','TrialRoute',text).replace('typeof(TrialRoute)','typeof(BotRoute)')
            return text
        for src,out in [('wheeltrack_checks.cs','Visits'),('rimshift_checks.cs','Pursuits')]:
            name=mode+out
            body=route((QA/src).read_text())
            body=body.replace('if (args is not','if(args is not')
            i=body.index('if(args is not')
            f=tmp/(name+'.cs')
            f.write_text(body[:i]+f'static class {name}{{public static async Task Run(string[] args){{\n'+body[i:]+'\n}}\n')
            files.append(f)
            entry.append(f'await {name}.Run([args[0],Path.Combine(args[1],"{name}.json")]);')
        race=route((QA/'BotNavigationChecks/OpeningRaces.cs').read_text())
        name=mode+'Races'
        race=race.replace('class OpeningRaces','class '+name).replace('private static object MeasureSector',
          'public static List<object> Results=[];\n    public static object MeasureSector')
        race=race.replace('contacts[c][a] = contact;',"""contacts[c][a] = contact;
                    Results.Add(new { world=name, c=c+1,a=a+1,cyanIsA,contact,cyanTick,amberTick,
                        cyanWall=cyan.Body.WallContactSequence,amberWall=amber.Body.WallContactSequence });""")
        f=tmp/(name+'.cs')
        f.write_text(race)
        files.append(f)
        entry.extend([f'foreach (var w in worlds) {name}.MeasureSector(w,w.Key);',
            f'File.WriteAllText(Path.Combine(args[1],"{name}.json"),JsonSerializer.Serialize({name}.Results));',
            f'Console.WriteLine("Completed {name}.");'])
    runner=tmp/'Main.cs'
    runner.write_text('\n'.join(entry)+'\n')
    exe=build(tmp,pub,[*files,runner])
    run('dotnet',exe,pub,tmp)

def decoded(base,diff):
    return [diff.get(str(i),r) for i,r in enumerate(base)]

def globals_report(blob):
    summary={}
    for group,key,size in (('Visits','ticks',2368),('Pursuits','tick',384),('Races',None,3072)):
        raw=blob['groups'][group]
        a,b=raw['base'],decoded(raw['base'],raw['changes'])
        require(len(a)==len(b)==size and len({v['world']for v in a})==24,'global set')
        require(raw['hash']==[sha(json.dumps(v,separators=(',',':')).encode()) for v in (a,b)],'global signature')
        changed=[(p,q) for p,q in zip(a,b) if p!=q]
        fields='world team slot target' if key else 'world c a cyanIsA'
        require(all(all(x.get(k)==y.get(k) for k in fields.split()) for x,y in changed),'global pair')
        values=dict(count=size,changed=len(changed),worlds=sorted({p['world']for p,q in changed}))
        if key:
            values.update(faster=sum(p[key]>q[key] for p,q in changed),
                slower=sum(p[key]<q[key] for p,q in changed),
                minDelta=min((q[key]-p[key] for p,q in changed),default=0),
                maxDelta=max((q[key]-p[key] for p,q in changed),default=0),
                moreContacts=sum(q['contacts']>p['contacts'] for p,q in changed),
                fewerContacts=sum(q['contacts']<p['contacts'] for p,q in changed),
                totalContacts=[sum(r['contacts'] for r in v) for v in (a,b)],
                newFailures=sum(p.get('arrived',True) and not q.get('arrived',True) for p,q in changed),
                recovered=sum(q.get('arrived',True) and not p.get('arrived',True) for p,q in changed),
                alteredAcquisition=sum(q.get('acquired')!=p.get('acquired')for p,q in changed))
        else:
            def win(r):return (r['cyanTick']>r['amberTick'])-(r['cyanTick']<r['amberTick'])
            values.update(contactChanges=sum(p['contact']!=q['contact']for p,q in changed),
                changedArrivals=sum(any(p[k]!=q[k] for k in ('cyanTick','amberTick'))for p,q in changed),
                winnerChanges=sum(win(p)!=win(q)for p,q in changed),
                changedWalls=sum(any(p[k]!=q[k] for k in ('cyanWall','amberWall'))for p,q in changed))
        summary[group]=values
    return dict(serverSha256=blob['serverSha256'],results=summary)

def global_seal(dest):
    data=dict(serverSha256=read(dest/'comparison.json')['publications'][0]['serverSha256'],groups={})
    for group,key in [('Visits','visits'),('Pursuits','runs'),('Races',None)]:
        packets=[read(WORK/'global'/(mode+group+'.json')) for mode in ('Base','Narrow')]
        if key:
            require(all(p['assembly']==data['serverSha256'] for p in packets),'wrong controller binding')
            packets=[p[key] for p in packets]
        a,b=packets
        data['groups'][group]=dict(base=a,changes={str(i):y for i,(x,y) in enumerate(zip(a,b,strict=True)) if x!=y},
            hash=[sha(json.dumps(v,separators=(',',':')).encode()) for v in packets])
    summary=globals_report(data)
    (dest/'global.json.gz').write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
    save(dest/'global.json',summary)
    print(json.dumps(summary,indent=2))

# Boundary diagnostic. Reject a correction unless the exact centreline
# clears and a 0.1 mm parallel translation towards the slipping side fails.
BOUNDARY="""
                var line = horizontal ? position with {Z=waypoint.Z} : position with {X=waypoint.X};
                var delta=Math.CopySign(.0001,-slip);
                BotPoint Edge(BotPoint p)=>horizontal ? p with {Z=p.Z+delta} : p with {X=p.X+delta};
                var tangent=Sweep(mesh,line,waypoint) && !Sweep(mesh,Edge(line),Edge(waypoint));
"""

def tangent_seal(dest):
    original=old.drawell.read(dest/'global.json.gz')
    record={}
    for name in ('Boundary','Settled'):
        tag=name.lower()
        variant=read(WORK/f'{tag}-shelf.json')
        require(variant['bots']==read(WORK/'narrow-shelf.json')['bots'],'shelf trial differs')
        pilot=WORK/(tag+'-patrol')
        hashes={}
        for key in ('contact','parked','tracks','openings','returns'):
            f=f'before-salt-{key}.json'+('.gz' if key=='tracks' else '')
            hashes[key]=sha(uncompressed(pilot/f))
        changes={}
        for group,key in [('Visits','visits'),('Pursuits','runs'),('Races',None)]:
            b=read(WORK/'global'/(name+group+'.json'))
            if key:
                require(b['assembly']==original['serverSha256'],'wrong bound assembly')
                b=b[key]
            a=original['groups'][group]['base']
            changes[group]=dict(hash=[original['groups'][group]['hash'][0],sha(json.dumps(b,separators=(',',':')).encode())],
                changes={str(i):q for i,(p,q) in enumerate(zip(a,b,strict=True)) if p!=q})
        record[tag]=dict(sweeps=variant['sweeps'],corrections=variant['corrections'],
            botDigest=sha(json.dumps(variant['bots'],separators=(',',':')).encode()),salt=hashes,groups=changes)
        for group,row in changes.items():
            row['base']=original['groups'][group]['base']
        record[tag]['summary']=globals_report(dict(serverSha256=original['serverSha256'],groups=changes))['results']
        for row in changes.values():
            del row['base']
    save(dest/'tangent.json',record)

def tangent_check(dest):
    original=old.drawell.read(dest/'global.json.gz')
    require(original['serverSha256']==read(dest/'comparison.json')['publications'][0]['serverSha256'],
            'global trials must use the baseline')
    narrow=old.drawell.read(dest/'steering.json.gz')['narrow']['bots']
    salt=read(dest/'controls.json')['springsealVsPilot']
    extra=read(dest/'tangent.json')
    require(set(extra)=={'boundary','settled'},'both extra controllers')
    for name,r in extra.items():
        require(r['botDigest']==sha(json.dumps(narrow,separators=(',',':')).encode()) and
                r['salt']=={k:v[0] for k,v in salt.items()},'pilot Salt paths')
        for group,d in r['groups'].items():
            d['base']=original['groups'][group]['base']
        result=globals_report(dict(serverSha256=original['serverSha256'],groups=r['groups']))['results']
        require(r['summary']==result,'controller summary')
        require((r['sweeps'],r['corrections'])==(1400,4),'steering cost changed')
        require([result[g]['changed'] for g in ('Visits','Pursuits','Races')]==
                [0,3 if name=='boundary' else 0,0],'tangent replay changed')
        print(name, {k:row['changed'] for k,row in result.items()})

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op=='pilot':
        trial(arg,False)
        trial(arg)
        trial(arg,narrow=True)
        trial(arg,True,True,narrow=True)
    elif op in PHASES:
        capture(op,arg,Path(sys.argv[3]).resolve() if len(sys.argv)>3 else None)
    elif op=='seal':
        seal(arg)
    elif op=='verify':
        verify(arg)
        require(globals_report(old.drawell.read(arg/'global.json.gz'))==read(arg/'global.json'),'global summary')
        print('Verified comparison on 2,368 visits, 384 pursuits and 3,072 opening races.')
        tangent_check(arg)
    elif op=='tangent-seal':
        tangent_seal(arg)
        tangent_check(arg)
    elif op=='global-seal':
        global_seal(arg)
    elif op=='global':
        global_run(arg)
    elif op in ('boundary','settled'):
        trial(arg,narrow=True,boundary=op.title())
        global_run(arg,op.title())
        trial(arg,narrow=True,boundary=op.title(),patrol=True)
    else:
        raise ValueError(op)
