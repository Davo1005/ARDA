"""Compare native routes and directed room traces against the two published lamp models."""
import json, math, subprocess, sys
from pathlib import Path
import fanlight_routes as f
from fanlight_routes import ARCH, WICK, QA, check, run, read, receipt, gz, pack, save, file_hash
WORK=QA.parents[1]/'.local-check/bluewire-nav'
SEALED=WORK/'sealed'
TAGS={'before':'Gillmark','after':'Bluewire'}
f.WORK,f.SEALED,f.TAGS=WORK,SEALED,TAGS

def capture(pub,phase):
    f.capture(pub,phase)
    f.lines(pub,phase)
    f.parcel(pub,phase)
    inspect(pub,phase)
    direct(pub,phase)

def inspect(pub,phase):
    script=(WORK/'fanlight.mjs').read_text(encoding='utf8')
    script=script[:script.index('console.log(JSON.stringify(result));')]
    runner=WORK/'bluewire.mjs'
    runner.write_text(script+'\n'+(QA/'bluewire_routes.mjs').read_text(encoding='utf8'),encoding='utf8')
    target=WORK/(phase+'-inspect.json')
    data=subprocess.check_output(['node',runner,pub,WORK,phase])
    target.write_bytes(data)
    print(phase,'reverse pass',json.loads(data)['bothWays'])

def clip(a,b,bounds):
    lo,hi=0.,1.
    for x,y,(start,end) in zip(a,b,bounds,strict=True):
        d=y-x
        if not d:
            if not start<=x<=end:return
            continue
        t,u=sorted(((start-x)/d,(end-x)/d))
        lo,hi=max(lo,t),min(hi,u)
        if lo>hi:return
    return [[x+(y-x)*v for x,y in zip(a,b)]for v in (lo,hi)]

def candidates(lines):
    # Narrow level straps share the existing upright depth. These are isolated
    # slab calculations on archived contacts, not additional game geometry.
    out={}
    for name,axis,sign in (('south',2,-1),('north',2,1),('east',0,1),('west',0,-1)):
        pin=[6.55,1.21,-20.1]
        pin[axis]+=.21*sign
        width=[.408,.004,.408]
        width[axis]=.006
        box=[[round(x-w/2,6),round(x+w/2,6)]for x,w in zip(pin,width)]
        hits=[]
        possible=[]
        for label,tick,a,b,shaft,frame in lines['contacts78']:
            if shaft or frame:continue
            p=clip(a,b,box)
            if p:hits.append([label,tick,p])
        for pair,target,t,span,*_ in lines['probes']:
            if span and clip(*span,box):possible.append([pair,target,t])
        out[name]=dict(box=box,count=len(hits),span=hits,probes=possible)
    return out

def directed_segments(contact):
    # Finite aim to first selected cylinder. The final slope is the selected body's.
    for trial in contact['assignments']:
        for sample in trial['samples']:
            for shooter,target,direction in [('cyan','amber','cyanToAmber'),('amber','cyan','amberToCyan')]:
                who=sample[shooter]
                yaw=sample[direction]['aimYaw']
                dx,dz=math.sin(yaw),math.cos(yaw)
                start=[who['x'],who['torsoY'],who['z']]
                for room in [sample['duel'],sample['occupied'],*sample['omittedSeats'].values()]:
                    seat=room[shooter+'Recipient']
                    if not seat:continue
                    to=sample[target]if seat==sample[target]['id'] else room['otherRecipientPoses'][seat]
                    along=(to['x']-start[0])*dx+(to['z']-start[2])*dz
                    entry=next(r['entryM']for r in sample[shooter+'AimBodies'] if r['body']==seat)
                    yield start,[start[0]+entry*dx,start[1]+(to['torsoY']-start[1])*entry/along,start[2]+entry*dz]

def frames(rows):
    grouped={}
    for pair,t,*extra in rows:
        runs=grouped.setdefault(pair,[])
        if runs and runs[-1][1]==t-1:runs[-1][1]=t
        else:runs.append([t,t])
    return grouped

def trial(lines,records):
    groups=candidates(lines)
    choice=groups['north']
    axes=choice['box']
    pulses=list(directed_segments(records['cerulean-contact.json']))
    check(len(pulses)==3456,'direct replay')
    heights={}
    for h in (1,2,4,6,8,10,12,16,25):
        box=[axes[0],[1.21-h/2000,1.21+h/2000],axes[2]]
        blocked=[]
        prior=0
        for label,t,a,b,shaft,frame in lines['contacts78']:
            span=clip(a,b,box)
            if not span:continue
            if shaft or frame:prior+=1
            else:blocked.append([label,t,span])
        directed=sum(bool(clip(a,b,box))for a,b in pulses)
        check(not directed,'future tie touches a successful pulse')
        if h<=16:check(blocked==choice['span'],'tie thickness')
        heights[str(h)]=dict(added=len(blocked),prior=prior,obstructed=directed)
    check(not choice['probes'] and choice['count']==82,'north reference')
    check(all(p[1]==1.21 for label,t,span in choice['span']for p in span),'level torso')
    plan=frames(choice['span'])
    for mark in ('AB','BA'):
        check(plan['C6/A6 '+mark]==[[407,427]] and
              plan['C6/A8 '+mark]==[[398,398],[403,403],[405,415],[425,430],[433,433]],'next trial cases')
    return dict(production=False,dimensions=axes,assigned=plan,
        levelSides={k:g['count'] for k,g in groups.items()},
        gaugesMm=heights,distinctLines=82,pulses=len(pulses),open=lines['total']['clear'],
        samples=choice['span'])

def check_frame(old,new,checks):
    empty=gz(ARCH/'fanlight/routes/before-lines.json.gz')
    baseline=gz(ARCH/'fanlight/routes/after-lines.json.gz')
    check(old==baseline,'Fanlight replay differs')
    prior,priorFocus=f.validate_lines(empty,old)
    now,focus=f.validate_lines(empty,new)
    check(new['frame']==dict(old['frame'],faces=286,triangles=556),'twelve more triangles')
    check(checks['before']['prior']==checks['after']['prior'],'original frame')
    check(old['directed']==new['directed'],'native receiver change')
    check(old['story']==new['story'] and old['total']==new['total'],'original lamp, tours')
    check(prior['missed']==1338 and now['missed']==1330 and now['marked']==1046,'coverage')
    predicted=gz(ARCH/'gillmark/lamp/crossings.json.gz')['trial']['south']
    expected=set()
    for (label,t,added,xyz),a,b in zip(predicted,checks['before']['samples'],checks['after']['samples'],strict=True):
        check((label,t)==(a['label'],a['t'])==(b['label'],b['t']),'crossing identity')
        check(a['shaft']==b['shaft'] and added==(not(a['shaft'] or a['frame'])),'old occupancy')
        check(b['frame'] and not(a['forward'] or a['reverse']),'old tie')
        enter,leave=b['forward'],b['reverse']
        check(math.dist(enter['at'],xyz[0])<1e-8,'slab depth')
        check(enter['t']+leave['t']<1 and enter['face']>=280 and leave['face']>=280,'directed faces')
        if added:expected.add((label,t))
    changes=[]
    for a,b in zip(old['contacts78'],new['contacts78'],strict=True):
        check(a[:5]==b[:5],'native contact and shaft')
        if a[5]!=b[5]:
            check(b[5] and b[5][0]>=280,'face replaced')
        if not (a[4] or a[5]) and b[5]:
            changes.append((a[0],a[1]))
    check(set(changes)==expected=={('C7/A8 '+m,124)for m in ('AB','BA')}|
          {('C8/A6 '+m,t)for m in ('AB','BA')for t in (30,31,33)},'eight exact new stops')
    check(len(changes)==8 and len(predicted)==20,'selected sample count')
    for mark in ('A','B'):
        key='c8-a6/'+mark+'/moving'
        check(priorFocus[key]['gap']==[30,31,33] and focus[key]['gap']==[],'C8 stop')
        check(focus['c8-a3/'+mark+'/moving']['gap']==[29] and
              focus['c8-a6/'+mark+'/parked']['gap']==[34],'known direct tail')
    return dict(before=prior,after=now,newStops=frames(changes),beforeFocus=priorFocus,afterFocus=focus)

def direct(pub,phase):
    d=WORK/('direct-'+phase)
    d.mkdir(parents=True,exist_ok=True)
    src=(QA/'ArrivalReplay/DeckWalks.cs').read_text(encoding='utf8')
    call='await OpeningRaces.RecordArrivals(Path.GetFullPath(args[0]), Path.GetFullPath(args[1]), args[2]);'
    check(src.count(call)==1,'room driver')
    (d/'DeckWalks.cs').write_text(src.replace(call,'await OpeningRaces.TieSamples(args[0],args[1]);'),encoding='utf8')
    proj=(QA/'CeruleanArrivals/Cerulean.csproj').read_text()
    extra=['CeruleanArrivals/Study.cs','ArrivalReplay/RoomShots.cs','ArrivalReplay/FocusedOpenings.cs','bluewire_routes.cs']
    proj=proj.replace('../ArrivalReplay/*.cs','../'+extra[0])
    proj=proj.replace('<Compile Remove="Guide.cs"/>',''.join(f'<Compile Include="../{name}"/>' for name in extra[1:]))
    (d/'direct.csproj').write_text(proj.replace('Include="../','Include="'+QA.as_posix()+'/'))
    run('dotnet','build',d/'direct.csproj','-c','Release','--artifacts-path',d/'obj','-o',d/'bin',f'-p:GameDir={pub}','-v:q')
    run('dotnet',d/'bin/BotNavigationChecks.dll',pub,WORK/(phase+'-direct.json'))

def aimed(rows,lines,probe,records):
    # Full native walks to the two edits and to the separate northern study.
    hits={(r['label'],r['tick']):r for r in rows}
    check(len(hits)==len(rows)==212,'extra signed frames')
    tracks={r['name']:r['samples']for r in records['cerulean-tracks.json.gz']['paths']}
    added={(k,t)for k,spans in lines['newStops'].items()for a,b in spans for t in range(a,b+1)}
    future={(k,t)for k,t,_ in probe['samples']}
    north=[]
    successful={}
    for (pair,t),r in hits.items():
        ids,mark=pair.split()
        for p,name,dest in zip(ids.lower().split('/'),('cyan','amber'),mark):
            tick=tracks[p+'-'+dest][t]
            check([t,*[r[name][v]for v in ('x','y','z')],r[name]['yaw']]==tick[:4]+[tick[19]],'native replay')
        for room in ('occupied','duel'):
            check(r[room]['acceptedShots']==2,'rejected sample')
        if (pair,t) in added|future:
            for direction in ('cyanToAmber','amberToCyan'):
                sight=r[direction]
                check(not sight['pulseReaches'] and not sight['torsoSight'] and
                      all(any(x['index']==78 for x in sight[contact]['faces'])
                          for contact in ('pulseHit','centreHit')),'first contact')
            check(all(r[k][team+'Recipient']is None for k in ('duel','occupied')
                      for team in ('cyan','amber')),'unintended damage')
        start,end=([r[q]['x'],r[q]['torsoY'],r[q]['z']]for q in ('cyan','amber'))
        if clip(start,end,probe['dimensions']):
            check(not r['cyanToAmber']['pulseReaches'] and not r['amberToCyan']['pulseReaches'],'north on open pulse')
            if (pair,t) in future:north.append((pair,t))
        if r['occupied']['cyanRecipient']:
            successful.setdefault(pair,[]).append([t,r['occupied']['cyanRecipient'],r['occupied']['amberRecipient']])
    check(len(added)==8 and added<=hits.keys() and set(north)==future,'unrounded north approach')
    for mark in ('AB','BA'):
        for t in range(117,128):
            state=hits['C7/A8 '+mark,t]
            for roster in ('duel','occupied'):
                check((state[roster]['cyanRecipient'],state[roster]['amberRecipient'])==
                      ((None,None)if 118<=t<=124 else ('a8','c7')),'C7 reciprocal opening')
        check(successful['C7/A8 '+mark]==[[t,'a8','c7']for t in (117,125,126,127)],'t124 reopens at 125')
        check(successful['C8/A6 '+mark]==[[t,'a3' if t<39 else 'a6','c8'] for t in (28,36,37,38,39,40)],'A3 priority')
        check(successful['C6/A6 '+mark]==[[435,'a6','c6']] and 'C6/A8 '+mark not in successful,'north controls')
    return dict(states=len(hits),attempts=4*len(rows),occupiedHits=successful)

def compare(dest,editions):
    records=f.baseline()
    primary=read(WICK/'wickglass-navigation.json')
    ref=ARCH/'fanlight/routes'
    old=gz(ref/'after-lines.json.gz')
    new=gz(dest/'lines.json.gz')
    parcel=gz(ref/'after-parcel.json.gz')['visits']
    rows=gz(dest/'direct.json.gz')
    checks=read(dest/'tie.json')
    check(editions['before']['mapRevision']!=editions['after']['mapRevision'],'publication change')
    for phase,tag in TAGS.items():
        stamp=editions[phase]
        check(stamp['release']==tag and stamp['torso']==primary['builds'][1]['torsoSha256'],'package trace')
        common=dict(server=stamp['serverSha256'],mapRevision=stamp['mapRevision'])
        hashes={k:receipt(f.stamped(v,k,stamp))for k,v in records.items()}
        hashes.update(parcel=receipt(dict(**common,visits=parcel)),direct=receipt(dict(**common,attacks=rows)),
                      inspect=receipt(checks[phase]),lines=receipt(old if phase=='before'else new))
        check(hashes==stamp['hashes'],'retained ledgers and package digests '+tag)
    outcome=check_frame(old,new,checks)
    data=records['cerulean.json']
    rooms=data['exposure']['roomShots']
    pulses=new['directed']
    check(not pulses['blockedByMesh'] and pulses['attempts']==7808,'accepted shots')
    for name,field in [('attempts','accepted'),('intended','intendedHit'),('bystander','interception'),('miss','miss')]:
        check(pulses[name]==sum(v.get(field,0)for v in rooms.values()),'confirmed recipients')
    check({tuple(r[:5])for r in pulses['occupiedIntercepts']}==
          {(m,t,'c8','a6','a3')for m in ('A','B')for t in (28,36,37,38)},'occupied switch')
    intercepts=f.w.intercepts(WICK)
    check(intercepts==primary['intercepts'],'intercept ordering')
    trips=records['cerulean-returns.json']['trips']
    routes={k:sum(len(r[k])for r in trips)for k in ('routes','rooms','sight','crossings','visits')}
    guide=records['cerulean-story.json']['trips']
    check(len(guide)==32 and all(len(t['steps'])==11 for t in guide),'tour length')
    probe=trial(new,records)
    directed=aimed(rows,outcome,probe,records)
    return dict(editions=editions,routes=routes,patrols=data['patrolLegs'],guideSteps=352,delivery=f.routes(dict(visits=parcel)),
                arrivals=data['arrivalFirsts'],positions=data['samples'],roomShots=rooms,pulses=pulses,
                intercepts=intercepts,frame=outcome,extra=directed),probe

def seal(dest):
    dest.mkdir(exist_ok=True,parents=True)
    editions={}
    checks={}
    for p in TAGS:
        rows=read(SEALED/(p+'-cerulean.json'))
        stamp={k:rows[k] for k in ('release','mapRevision','serverSha256')}
        hashes={}
        for name in f.baseline():
            data=(gz if name.endswith('.gz')else read)(SEALED/(p+'-'+name))
            hashes[name]=receipt(data)
        for key in ('lines','parcel','direct','inspect'):
            data=read(WORK/(p+'-'+key+'.json'))
            hashes[key]=receipt(data)
            if key=='inspect':checks[p]=data
            if p=='after' and key=='lines':pack(dest/'lines.json.gz',data)
            if p=='after' and key=='direct':pack(dest/'direct.json.gz',data['attacks'])
        editions[p]=dict(stamp,hashes=hashes,torso=file_hash(WORK/(p+'-torso.json')))
    save(dest/'tie.json',checks)
    report,probe=compare(dest,editions)
    save(dest/'comparison.json',report)
    save(dest/'isolated-north.json',probe)
    verify(dest)

def verify(dest):
    report=read(dest/'comparison.json')
    expected=compare(dest,report['editions'])
    check(expected==(report,read(dest/'isolated-north.json')),'record drift')
    print('Verified',report['frame']['after'],report['routes'],report['extra']['attempts'],'additional pulses')

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op in TAGS:capture(arg,op)
    elif op=='inspect':inspect(arg,sys.argv[3])
    elif op=='direct':direct(arg,sys.argv[3])
    elif op=='seal':seal(arg)
    elif op=='verify':verify(arg)
    else:raise ValueError(op)
