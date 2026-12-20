"""Bluewake south lamp checks, run against separate published servers and meshes."""
import subprocess, sys, struct
from pathlib import Path
import northreed_routes as n
from northreed_routes import b, f, ARCH, QA, WICK, check, read, save, pack, file_hash, gz, receipt

WORK=QA.parents[1]/'.local-check/bluewake-routes'
SEALED=WORK/'sealed'
TAGS={'before':'Keelturn','after':'Bluewake'}
for runner in (f,b,n):
    runner.WORK,runner.SEALED,runner.TAGS=WORK,SEALED,TAGS
PREV=ARCH/'northreed/routes'
GAUGES=(5,6,8,10,12,14)

def native(pub,phase):
    n.native(pub,phase)
    n.survey(pub)
    (WORK/'supplement.json').replace(WORK/(phase+'-supplement.json'))

def inspect(pub,phase):
    focus=read(SEALED/(phase+'-cerulean-contact.json'))
    save(WORK/(phase+'-aim.json'),list(b.directed_segments(focus)))
    script=(WORK/'fanlight.mjs').read_text(encoding='utf8')
    runner=WORK/'bluewake.mjs'
    # Reuse the Northreed mesh checker with all three bands. The earlier
    # geometry fingerprint now includes the complete north band.
    tool=(QA/'northreed_routes.mjs').read_text(encoding='utf8')
    for old,new in [
        ('slice(0,286)','slice(0,292)'),
        ("'after'?292:286","'after'?298:292"),
        ('mesh.faces[286].indices[0]][1]-1.21','mesh.faces[292].indices[0]][1]-1.212'),
        ('gauge===4||gauge===8',str(list(GAUGES))+'.includes(gauge)'),
        ('[1.21-gauge/2000,1.21+gauge/2000],[-19.893,-19.887]]]',
         "[1.206,1.214],[-19.893,-19.887]]],\n    ['lower',292,[[6.346,6.754],[1.212-gauge/2000,1.212+gauge/2000],[-20.313,-20.307]]]")
    ]:
        check(tool.count(old)==1,'unexpected precision script')
        tool=tool.replace(old,new)
    runner.write_text(script[:script.index('console.log(JSON.stringify(result));')]+tool,encoding='utf8')
    dest=WORK/(phase+'-inspect.json')
    dest.write_bytes(subprocess.check_output(['node',runner,pub,WORK,phase]))
    print(phase,read(dest)['counts'])

def segments(data,records):
    paths={p['name']:p['samples'] for p in records['cerulean-tracks.json.gz']['paths']}
    for label,tick,_,_,shaft,frame in data['contacts78']:
        pair,marks=label.split()
        ends=[]
        for seat,mark in zip(pair.lower().split('/'),marks,strict=True):
            track=paths[seat+'-'+mark]
            _,x,y,z=track[min(tick,len(track)-1)][:4]
            ends.append([x,y+1.21,z])
        yield (label,tick),ends,not(shaft or frame)

def packed(box):
    return [[struct.unpack('<f',struct.pack('<f',p))[0] for p in axis]for axis in box]

def coverage(box,raw,shots,extra):
    # Finite, full-precision torso paths. Preserve the actual recipient when
    # measuring a successful pulse that finished short of the aimed actor.
    check(all(inside[0]>bounds[0] and inside[1]<bounds[1] for inside,bounds in
              zip(box,((6.33,6.77),(0,3.96),(-20.32,-19.88)),strict=True)),'outside #78')
    check(not any(b.clip(p,q,box) for p,q in shots),'clear shot blocked')
    totals=n.extra_pulses(extra,[box])
    retained=len(shots)+totals['intended']+totals['intercepted']
    check(retained==3616,'successful control count')
    added=[]
    hit=[]
    gaps=[[],[]]
    for key,(p,q),blank in raw:
        points=b.clip(p,q,box)
        if not points: continue
        hit.append(key)
        if not blank:continue
        added.append(key)
        for side,point in enumerate(points):
            margin=sorted(min(x-a,d-x) for x,(a,d) in zip(point,box,strict=True))[1]
            gaps[side].append((1000*margin,*key))
    return dict(box=box,added=len(added),repeat=len(hit)-len(added),successful=retained,
                windows=b.frames(added),minEdgeMm=[list(min(g))for g in gaps]),hit,added

def trial(box,raw,shots,extra):
    a,hit,added=coverage(box,raw,shots,extra)
    p,hit32,added32=coverage(packed(box),raw,shots,extra)
    check(added==added32 and hit==hit32,'packing changes set')
    return dict(source=a,packed=p,keys=receipt(hit)),hit,added

def gauges(lines,records,extra):
    expected=read(PREV/'isolated-south.json')['contacts']
    raw=list(segments(lines,records))
    shots=list(b.directed_segments(records['cerulean-contact.json']))
    out={}
    for size in GAUGES:
        box=[[6.346,6.754],[1.212-size/2000,1.212+size/2000],[-20.313,-20.307]]
        result,hit,added=trial(box,raw,shots,extra)
        new={(f'C6/A8 {mark}',395)for mark in ('AB','BA')if size>=10}
        check(set(map(tuple,expected))|new==set(added) and len(added)==44+len(new),'newly indicated')
        out[str(size)]=result
    return out

def pair(before,after,precision,measure):
    fan=gz(ARCH/'fanlight/routes/before-lines.json.gz')
    old,old_focus=f.validate_lines(fan,before)
    now,new_focus=f.validate_lines(fan,after)
    check(before['frame']['faces']==292 and before['frame']['triangles']==568 and
          after['frame']==dict(before['frame'],faces=298,triangles=580),'one new tie')
    first,second=precision['before'],precision['after']
    check(first['priorHash']==second['priorHash'],'previous 292 faces moved')
    check(first['rows']==[r for r in second['rows'] if r['name']!='lower'],'previous crossings')
    previous=gz(PREV/'precision.json.gz')['after']
    check(first==dict(previous,priorHash=first['priorHash']),'previous tie measurements')
    for phase,source in [('before',before),('after',after)]:
        check(precision[phase]['counts']==dict(segments=118043,clear=94668,reverseLamp=577,
            reverseFrame=source['complete']['any'],clearHits=0,box=2376,packedPulseTests=3456),'reciprocal lines')
    check(before['story']==after['story'] and old_focus==new_focus and
          before['focusHits']==after['focusHits'],'tour or A3 shots changed')
    lower=[r for r in second['rows']if r['name']=='lower']
    hit=[(r['label'],r['t'])for r in lower]
    check(len(hit)==134 and receipt(hit)==measure['keys'],'all predicted contacts')
    check(second['bands']['lower'][1]==measure['packed']['box'],'packed shape')
    added=set()
    for a,z in zip(before['contacts78'],after['contacts78'],strict=True):
        check(a[:5]==z[:5],'native ray or shaft changed')
        if a[5]!=z[5]:
            check(z[5] and 292<=z[5][0]<298 and tuple(z[:2])in hit,'unexpected face')
        if not(a[4] or a[5]) and z[5]:added.add(tuple(z[:2]))
    check(len(added)==46 and b.frames(sorted(added))==measure['packed']['windows'],'new stops')
    check(old['marked']==1128 and now['marked']==1174 and now['missed']==1202,'coverage')
    gaps=n.margins(lower,'lower',added)
    for mode in ('source','packed'):
        for expected,row in zip(measure[mode]['minEdgeMm'],gaps[mode],strict=True):
            check(abs(expected[0]-row['mm'])<1e-8 and row['mm']>1,'entry margin')
    return dict(before=old,after=now,heightMm=12,newlyMarked=b.frames(sorted(added)),
                newSouth=gaps,repeat=len(hit)-len(added),legacyTies=len(first['rows']))

def compare(dest,editions):
    records=f.baseline()
    previous=read(PREV/'comparison.json')
    before=gz(PREV/'lines.json.gz')
    after=gz(dest/'lines.json.gz')
    tests=gz(dest/'precision.json.gz')
    direct=gz(ARCH/'bluewire/routes/direct.json.gz')
    extra=gz(PREV/'supplement.json.gz')
    parcel=gz(ARCH/'fanlight/routes/after-parcel.json.gz')['visits']
    check(editions['before']['mapRevision']!=editions['after']['mapRevision'],'edition identity')
    for phase,tag in TAGS.items():
        e=editions[phase]
        check(e['release']==tag and e['torso']==previous['editions']['after']['torso'],'full trajectories')
        hashes={k:receipt(f.stamped(v,k,e))for k,v in records.items()}
        stamp=dict(server=e['serverSha256'],mapRevision=e['mapRevision'])
        hashes.update(parcel=receipt(dict(stamp,visits=parcel)),direct=receipt(dict(stamp,attacks=direct)),
                      supplement=receipt(dict(stamp,attacks=extra)),lines=receipt(before if phase=='before'else after),
                      inspect=receipt(tests[phase]))
        for key,value in hashes.items():
            check(e['hashes'][key]==value,tag+' replay '+key)
        check(hashes==e['hashes'],'publication hashes')
    trials=gauges(before,records,extra+direct)
    frame=pair(before,after,tests,trials['12'])
    check(f.routes(dict(visits=parcel))==previous['delivery'],'delivery')
    check(before['directed']==after['directed']==previous['pulses'] and
          not after['directed']['blockedByMesh'] and f.w.intercepts(WICK)==previous['intercepts'],'A3 controls')
    boxes=[v for pair_ in tests['after']['bands'].values() for v in pair_]
    check(n.extra_pulses(direct,boxes)==previous['extraShots'],'direct rooms')
    base=read(PREV/'isolated-south.json')
    supplement=n.supplement(base,records,extra,boxes)
    check(supplement==base['validation'],'native supplemental shots')
    extra_rows=[s for s in extra if s['label'].startswith('C6/A8 ')and s['tick']==395]
    check(len(extra_rows)==2,'additional stops')
    for row in extra_rows:
        for side in ('cyanToAmber','amberToCyan'):
            a=row[side]
            check(not a['pulseReaches'] and not a['torsoSight'] and all(
                a[hit]['faces'][0]['index']==78 for hit in ('centreHit','pulseHit')),'other blocker')
        for roster in ('duel','occupied'):
            check(all(row[roster][k+'Recipient']is None for k in ('cyan','amber')),'t395 damage')
    successful=[(s['label'],s['tick']) for s in extra if s['occupied']['cyanRecipient']]
    check(len(successful)==18 and supplement['intended']==72,'reopening controls')
    supplement.update(additional=len(extra_rows),successful=b.frames(successful))
    retained={k:previous[k]for k in ('routes','patrols','guideSteps','delivery','arrivals','positions',
                                    'roomShots','pulses','intercepts','extraShots')}
    return dict(editions=editions,frame=frame,supplement=supplement,**retained),trials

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
        for k in ('lines','parcel','direct','inspect','supplement'):
            data=read(WORK/f'{phase}-{k}.json')
            hashes[k]=receipt(data)
            if k=='inspect':tests[phase]=data
            if phase=='after' and k=='lines':pack(dest/'lines.json.gz',data)
        editions[phase]=dict(stamp,hashes=hashes,torso=file_hash(WORK/(phase+'-torso.json')))
    pack(dest/'precision.json.gz',tests)
    summary,trials=compare(dest,editions)
    save(dest/'comparison.json',summary)
    save(dest/'gauges.json',trials)
    verify(dest)

def verify(dest):
    recorded=read(dest/'comparison.json')
    check(compare(dest,recorded['editions'])==(recorded,read(dest/'gauges.json')),'report drift')
    print('Verified',recorded['frame']['after'],recorded['supplement'])

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op in TAGS:
        native(arg,op)
        inspect(arg,op)
    elif op=='native':native(arg,sys.argv[3])
    elif op=='inspect':inspect(arg,sys.argv[3])
    elif op=='verify':verify(arg)
    elif op=='seal':seal(arg)
    else:raise ValueError(op)
