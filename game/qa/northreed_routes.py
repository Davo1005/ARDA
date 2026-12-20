"""Paired native, mesh and reciprocal-room checks for the north lamp tie."""
import math, struct, subprocess, sys
from pathlib import Path
import bluewire_routes as b
from bluewire_routes import ARCH, QA, WICK, check, read, run, save, gz, pack, file_hash, receipt, f

WORK=QA.parents[1]/'.local-check/northreed-routes'
SEALED=WORK/'sealed'
TAGS={'before':'Bluewire','after':'Northreed'}
b.WORK=f.WORK=WORK
b.SEALED=f.SEALED=SEALED
b.TAGS=f.TAGS=TAGS
PREVIOUS=ARCH/'bluewire/routes'

def native(pub,phase):
    f.capture(pub,phase)
    f.lines(pub,phase)
    f.parcel(pub,phase)
    b.direct(pub,phase)

def inspect(pub,phase):
    focus=read(SEALED/(phase+'-cerulean-contact.json'))
    save(WORK/(phase+'-aim.json'),list(b.directed_segments(focus)))
    script=(WORK/'fanlight.mjs').read_text(encoding='utf8')
    runner=WORK/'northreed.mjs'
    runner.write_text(script[:script.index('console.log(JSON.stringify(result));')]+
                      (QA/'northreed_routes.mjs').read_text(encoding='utf8'),encoding='utf8')
    data=subprocess.check_output(['node',runner,pub,WORK,phase])
    dest=WORK/(phase+'-inspect.json')
    dest.write_bytes(data)
    print(phase,read(dest)['counts'])

def next_cluster(lines):
    # Sweep the four spans independently at 1 mm height increments.
    # A line covering several levels contributes once to each feasible level.
    windows={}
    for side,axis,sign in [('north',2,1),('south',2,-1),('east',0,1),('west',0,-1)]:
        slab=[[6.346,6.754],[0.,3.96],[-20.304,-19.896]]
        centre=[6.55,0,-20.1][axis]+.21*sign
        slab[axis]=[round(centre-.003,6),round(centre+.003,6)]
        crossings=[]
        counts=[0]*2300
        for label,t,a,zpost,shaft,bar in lines['contacts78']:
            if shaft or bar:continue
            q=b.clip(a,zpost,slab)
            if not q:continue
            lo,hi=sorted(x[1]*1000 for x in q)
            crossings.append((label,t,lo,hi))
            for y in range(math.ceil(lo-2),math.floor(hi+2)+1):
                counts[y]+=1
        occupied=[(1790,1810),(2010,2040)]
        if side=='north':occupied.append((1206,1214))
        if side=='south':occupied.append((1973,1985))
        free=[i for i in range(1200,2051)if all(not low<=i<=high for low,high in occupied)]
        # Prefer the standard torso level for equal coverage.
        best=max(free,key=lambda i:(counts[i],-abs(i-1210)))
        cases=[(k,t)for k,t,y0,y1 in crossings if y0<=best+2 and y1>=best-2]
        slab[1]=[(best-2)/1000,(best+2)/1000]
        windows[side]=dict(centreMm=best,box=slab,covered=len(cases),ticks=b.frames(cases),
            equalBest=[i for i in free if counts[i]==len(cases)])
    return windows

def level_probe(lines,tracks,records):
    # Full precision positions from both assigned paths. The four-side search
    # uses saved rounded contacts. Re-test the shortlisted spans independently.
    paths={r['name']:r['samples'] for r in tracks['paths']}
    def tips(label,t):
        ids,marks=label.lower().split()
        out=[]
        for name,mark in zip(ids.split('/'),marks):
            samples=paths[name+'-'+mark.upper()]
            _,x,y,z=samples[min(t,len(samples)-1)][:4]
            out.append([x,y+1.21,z])
        return out
    segments=[(k,t,*tips(k,t))for k,t,_,_,shaft,frame in lines['contacts78']if not shaft and not frame]
    shots=list(b.directed_segments(records['cerulean-contact.json']))
    choices=next_cluster(lines)
    levels=[]
    for mid,h in ((1210,4),(1211,4),(1212,4),(1211.9,4),(1212,5),(1212,6)):
        box=[[6.346,6.754],[(mid-h/2)/1000,(mid+h/2)/1000],[-20.313,-20.307]]
        # The nominal 4 mm lower face at y=1.210 can round above the torso.
        packed=[[struct.unpack('<f',struct.pack('<f',x))[0] for x in v]for v in box]
        touches=[]
        packedHits=[]
        edge=[]
        y=[]
        for k,t,p,q in segments:
            span=b.clip(p,q,box)
            if span:
                touches.append([k,t])
                for point in span:y.append(point[1])
            fp=b.clip(p,q,packed)
            if fp:
                packedHits.append([k,t])
                for hit in fp:
                    # Discard the entry plane itself, leaving distance to the nearest edge.
                    gaps=sorted(min(x-a,d-x)for x,(a,d) in zip(hit,packed,strict=True))
                    edge.append(1000*gaps[1])
        check(not any(b.clip(p,q,box)for p,q in shots),'candidate crosses a clear pulse')
        check(not any(b.clip(p,q,packed)for p,q in shots),'packed candidate on open pulse')
        if mid==1212 and h==4:check(len(packedHits)==8,'lower face sensitivity')
        else:check(touches==packedHits,'unplanned packing difference')
        margin=round(1000*min(min(y)-box[1][0],box[1][1]-max(y)),7)
        levels.append(dict(centreMm=mid,heightMm=h,covered=len(touches),minYGapMm=margin,
                           rangeY=[min(y),max(y)],windows=b.frames(touches),
                           packed=dict(box=packed,count=len(packedHits),minEdgeMm=min(edge),windows=b.frames(packedHits))))
    return dict(production=False,oneMillimetreSurvey=choices,south=levels,
                contacts=touches,acceptedShotsChecked=len(shots))

def margins(rows,name,added=None):
    result={}
    selected=[r for r in rows if r['name']==name and
              (added is None or (r['label'],r['t']) in added)]
    for kind in ('source','packed'):
        axes=[]
        for i in range(2):
            hits=[(r[kind][i]['spareMm'],r['label'],r['t'],r[kind][i]) for r in selected]
            gap,label,t,hit=min(hits,key=lambda a:a[:3])
            axes.append(dict(n=len(hits),label=label,t=t,mm=gap,face=hit['face'],world=hit['at']))
        result[kind]=axes
    return result

def survey(pub):
    # Retain exactly the same movement, target and damage methods as Bluewire.
    # Only the assigned seats and time ranges change for the separate study.
    out=WORK/'extra'
    out.mkdir(exist_ok=True)
    project=(WORK/'direct-before/direct.csproj').read_text(encoding='utf8')
    stub=QA.as_posix()+'/bluewire_routes.cs'
    check(project.count(stub)==1,'expected original room suite')
    (out/'extra.csproj').write_text(project.replace(stub,'Probe.cs').replace(
        '<Compile Include="Probe.cs"/>',''),encoding='utf8')
    (out/'DeckWalks.cs').write_bytes((WORK/'direct-before/DeckWalks.cs').read_bytes())
    script=(QA/'bluewire_routes.cs').read_text(encoding='utf8')
    old='(7,8,117,127),(8,6,26,40),(6,6,396,435),(6,8,396,435)'
    check(script.count(old)==1,'input ranges changed')
    script=script.replace(old,'(6,1,433,438),(6,3,398,435),(6,6,393,435),(6,8,394,437)')
    (out/'Probe.cs').write_text(script,encoding='utf8')
    run('dotnet','build',out/'extra.csproj','-c','Release','--artifacts-path',out/'obj','-o',out/'bin',f'-p:GameDir={pub}','-v:q')
    run('dotnet',out/'bin/BotNavigationChecks.dll',pub,WORK/'supplement.json')

def extra_pulses(rows,boxes):
    # Use the original yaw towards the aimed actor, but intersect the actual
    # recipient cylinder (not necessarily the person behind the crosshair).
    totals=dict(attempts=0,intended=0,intercepted=0,missed=0)
    for row in rows:
        for roster in ('duel','occupied'):
            frame=row[roster]
            for side,other in [('cyan','amber'),('amber','cyan')]:
                totals['attempts']+=1
                who=frame[side+'Recipient']
                if who is None:
                    totals['missed']+=1
                    continue
                shot=row[side]
                mark=row[other]
                hit=mark if who==mark['id'] else frame['otherRecipientPoses'][who]
                yaw=row[side+'To'+other.title()]['aimYaw']
                dx,dz=math.sin(yaw),math.cos(yaw)
                ax,az=hit['x']-shot['x'],hit['z']-shot['z']
                along=ax*dx+az*dz
                entry=along-math.sqrt(.45**2-(dz*ax-dx*az)**2)
                check(entry>0,'invalid cylinder')
                source=[shot['x'],shot['torsoY'],shot['z']]
                end=[source[0]+dx*entry,source[1]+(hit['torsoY']-source[1])*entry/along,source[2]+dz*entry]
                for box in boxes:check(b.clip(source,end,box)is None,'extra hit touches a tie')
                totals['intended' if who==mark['id'] else 'intercepted']+=1
    return totals

def supplement(proposal,records,extra,boxes):
    wanted={(pair,t)for pair,t in proposal['contacts']}
    check(len(wanted)==44 and len(extra)==262,'additional samples')
    cases={(r['label'],r['tick']):r for r in extra}
    tracks={t['name']:t['samples']for t in records['cerulean-tracks.json.gz']['paths']}
    check(len(cases)==len(extra)and wanted<=cases.keys(),'unvisited crossing')
    for (name,t),row in cases.items():
        pair,marks=name.split()
        for key,mark,team in zip(pair.lower().split('/'),marks,('cyan','amber'),strict=True):
            path=tracks[key+'-'+mark][t]
            check([row[team][k] for k in ('x','y','z','yaw')]==path[1:4]+[path[19]],'extra pose')
        if (name,t)not in wanted:continue
        for side in ('cyanToAmber','amberToCyan'):
            ray=row[side]
            check(not ray['pulseReaches'] and not ray['torsoSight'] and
                  all(any(v['index']==78 for v in ray[k]['faces'])for k in ('centreHit','pulseHit')),
                  'another wall before lamp')
        for roster in ('duel','occupied'):
            check(row[roster]['cyanRecipient']is None and row[roster]['amberRecipient']is None,'already open')
    for amber,t in [(1,438),(3,434),(6,435),(8,436)]:
        for marks in ('AB','BA'):
            row=cases[f'C6/A{amber} '+marks,t]['occupied']
            check(row['cyanRecipient']==f'a{amber}' and row['amberRecipient']=='c6','reciprocal reopening')
    return dict(extra_pulses(extra,boxes),confirmed=len(wanted),states=len(cases))

def pair(before,after,tests):
    fan=gz(ARCH/'fanlight/routes/before-lines.json.gz')
    old,oldFocus=f.validate_lines(fan,before)
    new,focus=f.validate_lines(fan,after)
    check(before['frame']==dict(after['frame'],triangles=556,faces=286) and
          after['frame']['triangles']==568 and after['frame']['faces']==292,'tie triangles')
    check(oldFocus==focus and before['focusHits']==after['focusHits'] and
          before['story']==after['story'],'focus or tour changed')
    check(before['directed']==after['directed'] and not after['directed']['blockedByMesh'],'recipient geometry')
    check(tests['before']['priorHash']==tests['after']['priorHash'],'original upright movement')
    south=tests['before']['rows']
    north=[r for r in tests['after']['rows']if r['name']=='north']
    check(len(south)==20 and south==[r for r in tests['after']['rows']if r['name']=='south'],'changed south')
    check(len(north)==166 and all(r['name']=='south' for r in south),'tie reach')
    north_keys={(r['label'],r['t'])for r in north}
    south_keys={(v,t)for v,t,added,_ in gz(ARCH/'gillmark/lamp/crossings.json.gz')['trial']['south'] if added}
    check(len(south_keys)==8 and south_keys<={(r['label'],r['t'])for r in south},'prior eight')
    added=set()
    for a,z in zip(before['contacts78'],after['contacts78'],strict=True):
        check(a[:5]==z[:5],'changed shaft or collision')
        if a[5]!=z[5]:
            check(z[5] and 286<=z[5][0]<292 and tuple(a[:2]) in north_keys,'tie attribution')
        if not (a[4]or a[5])and z[5]:added.add(tuple(z[:2]))
    estimate=read(PREVIOUS/'isolated-north.json')
    check(added=={(label,t)for label,t,_ in estimate['samples']} and len(added)==82,'exact predicted stops')
    check(old['marked']==1046 and new['marked']==1128 and new['missed']==1248,'contact counts')
    for phase,text in zip(TAGS,(before,after)):
        check(tests[phase]['counts']==dict(segments=118043,clear=94668,reverseLamp=577,
              reverseFrame=text['complete']['any'],clearHits=0,box=2376,packedPulseTests=3456),'reverse totals')
    return dict(before=old,after=new,newlyMarked=b.frames(sorted(added)),coveredAgain=len(north)-len(added),
                southernEight=margins(south,'south',south_keys),allNorth=margins(north,'north'),
                newNorth=margins(north,'north',added),focus=focus)

def compare(dest,editions):
    records=f.baseline()
    base=read(PREVIOUS/'comparison.json')
    before=gz(PREVIOUS/'lines.json.gz')
    after=gz(dest/'lines.json.gz')
    tests=gz(dest/'precision.json.gz')
    rows=gz(PREVIOUS/'direct.json.gz')
    extra=gz(dest/'supplement.json.gz')
    parcel=gz(ARCH/'fanlight/routes/after-parcel.json.gz')['visits']
    check(editions['before']['mapRevision']!=editions['after']['mapRevision'],'same edition')
    for phase,tag in TAGS.items():
        e=editions[phase]
        check(e['release']==tag and e['torso']==base['editions']['after']['torso'],'torso trajectory')
        hashes={k:receipt(f.stamped(v,k,e))for k,v in records.items()}
        common=dict(server=e['serverSha256'],mapRevision=e['mapRevision'])
        hashes.update(direct=receipt(dict(common,attacks=rows)),parcel=receipt(dict(common,visits=parcel)),
                      lines=receipt(before if phase=='before'else after),inspect=receipt(tests[phase]))
        if phase=='after':hashes['supplement']=receipt(dict(common,attacks=extra))
        check(hashes==e['hashes'],'publication replay '+tag)
    frame=pair(before,after,tests)
    frame['gaugeMm']=north_mm(tests['after'])
    if frame['gaugeMm']==8:
        frame['gaugeTrial']=gauges(dest,before,after,tests,editions['after'],records,parcel,rows,extra)
    check(base['extra']==b.aimed(rows,base['frame'],read(PREVIOUS/'isolated-north.json'),records),'reciprocal shots')
    check(after['directed']==base['pulses'] and f.w.intercepts(WICK)==base['intercepts'],'A3 order')
    check(f.routes(dict(visits=parcel))==base['delivery'],'stair visits')
    boxes=[box for pair_ in tests['after']['bands'].values() for box in pair_]
    more=extra_pulses(rows,boxes)
    study=level_probe(after,records['cerulean-tracks.json.gz'],records)
    follow=study['south'][-1]
    check(follow['covered']==44 and follow['minYGapMm']>=.9999,'south supplement')
    centred=[[6.346,6.754],[1.209,1.215],[-20.313,-20.307]]
    study['validation']=supplement(study,records,extra,boxes+[centred])
    extra_pulses(rows,[centred])
    retained={k:base[k]for k in ('routes','patrols','guideSteps','delivery','arrivals','positions',
                                  'roomShots','pulses','intercepts','extra')}
    return dict(editions=editions,frame=frame,extraShots=more,**retained),study

def seal(dest):
    dest.mkdir(exist_ok=True,parents=True)
    editions={}
    tests={}
    for phase in TAGS:
        raw=read(SEALED/(phase+'-cerulean.json'))
        stamp={k:raw[k]for k in ('release','mapRevision','serverSha256')}
        hashes={}
        for k in f.baseline():
            get=gz if k.endswith('.gz')else read
            hashes[k]=receipt(get(SEALED/(phase+'-'+k)))
        for k in ('lines','parcel','direct','inspect'):
            data=read(WORK/f'{phase}-{k}.json')
            hashes[k]=receipt(data)
            if k=='inspect':tests[phase]=data
            if phase=='after' and k=='lines':pack(dest/'lines.json.gz',data)
        if phase=='after':
            extra=read(WORK/'supplement.json')
            hashes['supplement']=receipt(extra)
            pack(dest/'supplement.json.gz',extra['attacks'])
        editions[phase]=dict(stamp,hashes=hashes,torso=file_hash(WORK/(phase+'-torso.json')))
    pack(dest/'precision.json.gz',tests)
    if north_mm(tests['after'])==8:
        d=WORK/'four'
        pack(dest/'trial-four.json.gz',dict(publication=read(d/'comparison.json')['editions']['after'],
            lines=gz(d/'lines.json.gz'),precision=gz(d/'precision.json.gz')['after']))
    summary,study=compare(dest,editions)
    save(dest/'comparison.json',summary)
    save(dest/'isolated-south.json',study)
    verify(dest)

def verify(dest):
    recorded=read(dest/'comparison.json')
    check(compare(dest,recorded['editions'])==(recorded,read(dest/'isolated-south.json')),'report drift')
    print('Verified',recorded['frame']['after'],recorded['extraShots'])

def keep():
    # Preserve the four-millimetre results before running the second candidate.
    dest=WORK/'four'
    seal(dest)
    check(abs(gz(dest/'precision.json.gz')['after']['bands']['north'][0][1][0]-1.208)<1e-8,'wrong initial gauge')

def north_mm(precision):
    lo,hi=precision['bands']['north'][0][1]
    check(abs((lo+hi)/2-1.21)<1e-8,'north centre')
    mm=round((hi-lo)*1000)
    check(mm in (4,8) and abs(hi-lo-mm/1000)<1e-8,'unsupported gauge')
    return mm

def gauges(dest,old,current,precision,stamp,records,parcel,rows,extra):
    evidence=gz(dest/'trial-four.json.gz')
    e=evidence['publication']
    first=evidence['precision']
    lines=evidence['lines']
    check(e['mapRevision']!=stamp['mapRevision'] and e['torso']==stamp['torso'],'gauge trial')
    check(north_mm(first)==4 and north_mm(precision['after'])==8,'gauge trial setup')
    shared=dict(server=e['serverSha256'],mapRevision=e['mapRevision'])
    hashes={k:receipt(f.stamped(v,k,e))for k,v in records.items()}
    hashes.update(parcel=receipt(dict(shared,visits=parcel)),direct=receipt(dict(shared,attacks=rows)),
                  lines=receipt(lines),inspect=receipt(first),supplement=receipt(dict(shared,attacks=extra)))
    check(hashes==e['hashes'],'4 mm trial')
    detail=pair(old,lines,dict(before=precision['before'],after=first))
    check(lines['total']==current['total'] and lines['complete']==current['complete'] and
          lines['directed']==current['directed'] and lines['focusHits']==current['focusHits'],'contact set')
    for a,c in zip(lines['contacts78'],current['contacts78'],strict=True):
        check(a[:5]==c[:5] and bool(a[5])==bool(c[5]),'gauge changes a contact')
    for a,c in zip(first['rows'],precision['after']['rows'],strict=True):
        check((a['name'],a['label'],a['t'])==(c['name'],c['label'],c['t']),'tie order')
    return dict(initial=e['mapRevision'],final=stamp['mapRevision'],initialMm=4,finalMm=8,
                initialNew=detail['newNorth'],initialNorth=detail['allNorth'],outcomeChanged=0)

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op in TAGS:
        native(arg,op)
        inspect(arg,op)
    elif op=='native':native(arg,sys.argv[3])
    elif op=='inspect':inspect(arg,sys.argv[3])
    elif op=='survey':survey(arg)
    elif op=='keep':
        check(arg==WORK,'use the original scratch folder')
        keep()
    elif op=='verify':verify(arg)
    elif op=='seal':seal(arg)
    else:raise ValueError(op)
