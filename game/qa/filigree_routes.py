"""Filigree. Replay the Cerulean Lift south upright and the three earlier ties."""
import math
import subprocess
import sys
from pathlib import Path

import bluewake_routes as w
from bluewake_routes import n, b, f, ARCH, QA, WICK, check, read, save, pack, file_hash, gz, receipt

WORK = QA.parents[1]/'.local-check/filigree-routes'
SEALED = WORK/'sealed'
TAGS = {'before':'Spoke', 'after':'Filigree'}
for runner in (w,n,b,f):
    runner.WORK,runner.SEALED,runner.TAGS = WORK,SEALED,TAGS
PREV = ARCH/'bluewake/routes'
GAUGES = range(6,21,2)
WIDTH = 14
RANGES = [(5,6,186,235),(5,7,232,242),(5,8,188,237),(7,1,119,128),
          (7,2,123,132),(7,5,120,129),(8,7,34,43)]


def study(pub,phase):
    # Rebuild the native duel and occupied room probe with only the
    # seat and clock ranges changed. Include two samples at both ends.
    out = WORK/('post-'+phase)
    out.mkdir(exist_ok=True)
    src = WORK/('direct-'+phase)
    project = (src/'direct.csproj').read_text(encoding='utf8')
    stub = QA.as_posix()+'/bluewire_routes.cs'
    check(project.count(stub)==1, 'unexpected room project')
    (out/'post.csproj').write_text(project.replace('<Compile Include="'+stub+'"/>',''),encoding='utf8')
    (out/'DeckWalks.cs').write_bytes((src/'DeckWalks.cs').read_bytes())
    script = (QA/'bluewire_routes.cs').read_text(encoding='utf8')
    old = '(7,8,117,127),(8,6,26,40),(6,6,396,435),(6,8,396,435)'
    check(script.count(old)==1,'room ranges')
    (out/'Probe.cs').write_text(script.replace(old,','.join(map(str,RANGES))),encoding='utf8')
    f.run('dotnet','build',out/'post.csproj','-c','Release','--artifacts-path',out/'obj',
          '-o',out/'bin',f'-p:GameDir={pub}','-v:q')
    f.run('dotnet',out/'bin/BotNavigationChecks.dll',pub,WORK/(phase+'-post.json'))


def native(pub,phase):
    w.native(pub,phase)
    study(pub,phase)


def hits(extra):
    """Trace finite shots to the recipient's near edge along the original heading."""
    for row in extra:
        for roster in ('duel','occupied'):
            room = row[roster]
            check(room['acceptedShots']==2, 'room rejected a shot')
            for side,other in [('cyan','amber'),('amber','cyan')]:
                who = room[side+'Recipient']
                if not who:
                    continue
                shooter,mark = row[side],row[other]
                actor = mark if who==mark['id'] else room['otherRecipientPoses'][who]
                yaw = row[side+'To'+other.title()]['aimYaw']
                dx,dz = math.sin(yaw),math.cos(yaw)
                ax,az = actor['x']-shooter['x'],actor['z']-shooter['z']
                along = ax*dx+az*dz
                near = along-math.sqrt(.45**2-(dz*ax-dx*az)**2)
                check(0<near<along, 'recipient outside the shot')
                x,y,z = shooter['x'],shooter['torsoY'],shooter['z']
                yield [x,y,z],[x+dx*near,y+(actor['torsoY']-y)*near/along,z+dz*near]


def success(focus,extra):
    shots = [*b.directed_segments(focus), *hits(extra)]
    check(len(shots)==3768, 'successful attempts')
    return shots


def inspect(pub,phase):
    focus = read(SEALED/(phase+'-cerulean-contact.json'))
    rows = [r for k in ('direct','supplement','post')
            for r in read(WORK/f'{phase}-{k}.json')['attacks']]
    save(WORK/(phase+'-aim.json'),success(focus,rows))
    script = (WORK/'fanlight.mjs').read_text(encoding='utf8')
    runner = WORK/'filigree.mjs'
    # Keep the independent triangle/segment checker used for the earlier ties.
    # The first 298 faces include all three. The new gauge varies on X.
    tool = (QA/'northreed_routes.mjs').read_text(encoding='utf8')
    for old,new in [
        ('slice(0,286)','slice(0,298)'),
        ("'after'?292:286","'after'?304:298"),
        ('mesh.faces[286].indices[0]][1]-1.21','mesh.faces[298].indices[0]][0]-6.387'),
        ('gauge===4||gauge===8',f'gauge==={WIDTH}'),
        ('[1.21-gauge/2000,1.21+gauge/2000],[-19.893,-19.887]]]',
         """[1.206,1.214],[-19.893,-19.887]]],
    ['lower',292,[[6.346,6.754],[1.206,1.218],[-20.313,-20.307]]],
    ['post',298,[[6.387-gauge/2000,6.387+gauge/2000],[1.807,1.975],[-20.313,-20.307]]]"""),
        ('for(const [,packed] of Object.values(tests)){',
         'for(const pair of Object.values(tests)) for(const packed of pair){')
    ]:
        check(tool.count(old)==1, 'unexpected precision script')
        tool = tool.replace(old,new)
    runner.write_text(script[:script.index('console.log(JSON.stringify(result));')]+tool,encoding='utf8')
    dest = WORK/(phase+'-inspect.json')
    dest.write_bytes(subprocess.check_output(['node',runner,pub,WORK,phase]))
    print(phase,read(dest)['counts'])


def rooms(rows,records,wanted,boxes):
    pairs = {(r['label'],r['tick']):r for r in rows}
    grid = {(f'C{c}/A{a} '+m,t) for c,a,i,j in RANGES
            for t in range(i,j+1) for m in ('AB','BA')}
    check(pairs.keys()==grid and len(rows)==302 and wanted<=grid, 'upright sample coverage')
    paths = {t['name']:t['samples'] for t in records['cerulean-tracks.json.gz']['paths']}
    stops,opens = [],[]
    for (label,t),r in pairs.items():
        pair,marks = label.split()
        for seat,m,team in zip(pair.lower().split('/'),marks,('cyan','amber'),strict=True):
            path = paths[seat+'-'+m][t]
            check([r[team][k] for k in ('x','y','z','yaw')]==path[1:4]+[path[19]], 'pose drift')
        opened = bool(r['occupied']['cyanRecipient'])
        if opened:
            opens.append((label,t))
        for room in (r['duel'],r['occupied']):
            check(room['acceptedShots']==2, 'rejected room shot')
            for side,other in (('cyan','amber'),('amber','cyan')):
                check(room[side+'Recipient']==(r[other]['id'] if opened else None), 'asymmetric shot')
        if (label,t) not in wanted:
            continue
        check(not opened, 'new contact on a successful shot')
        for direction,index in (('cyanToAmber',78),('amberToCyan',91 if pair in ('C7/A2','C8/A7') else 78)):
            ray = r[direction]
            check(not ray['pulseReaches'] and not ray['torsoSight'], 'server clear')
            for cast in ('centreHit','pulseHit'):
                check(ray[cast]['faces'][0]['index']==index, 'unexpected first blocker')
            if index!=78:
                stops.append((label,t))
    totals = n.extra_pulses(rows,boxes)
    check(len(stops)==4 and len(opens)==38 and totals['intended']==152, 'room controls')
    return dict(**totals,states=len(rows),newlyMarked=len(wanted),matchedLampBoth=len(wanted)-len(stops),
                firstAmber91=b.frames(stops),successful=b.frames(opens))


def crossings(raw,shots,box):
    contacts = []
    gaps = [[],[]]
    for key,(p,q),blank in raw:
        forward,reverse = b.clip(p,q,box),b.clip(q,p,box)
        check(bool(forward)==bool(reverse), 'one-way intersection')
        if not forward:
            continue
        check(blank and math.dist(forward[1],reverse[0])<1e-10 and
              math.dist(reverse[1],forward[0])<1e-10, 'earlier tie or different entry')
        contacts.append(key)
        for side,point in enumerate((forward[0],reverse[0])):
            margin = sorted(min(x-a,d-x)for x,(a,d)in zip(point,box,strict=True))[1]
            gaps[side].append((1000*margin,*key))
    check(not any(b.clip(p,q,box) or b.clip(q,p,box) for p,q in shots), 'obstructed hit')
    return contacts,dict(box=box,added=len(contacts),repeat=0,successful=len(shots),
                         windows=b.frames(contacts),minEdgeMm=[list(min(g))for g in gaps])


def gauges(lines,records,extras,post):
    # The source paths retain all native digits. Only mesh coordinates
    # are rounded for the independent Float32 calculation.
    raw = list(w.segments(lines,records))
    shots = success(records['cerulean-contact.json'],extras+post)
    block = [[6.33,6.77],[0.,3.96],[-20.32,-19.88]]
    check(not any(b.clip(p,q,block) or b.clip(q,p,block)for p,q in shots), 'pulse through glass')
    trials = {}
    for width in GAUGES:
        box = [[(6387-width/2)/1000,(6387+width/2)/1000],[1.807,1.975],[-20.313,-20.307]]
        key,source = crossings(raw,shots,box)
        packed_key,packed = crossings(raw,shots,w.packed(box))
        check(key==packed_key, 'packed frame changes contacts')
        start = 212 if width==6 else 211 if width<=16 else 210
        c5 = [(5,8,199),*((5,8,t) for t in range(start,227))]
        other = [(5,6,194),(5,7,236),(7,2,126),(7,5,123),(8,7,37)]
        if width>=16:
            other.append((7,1,122))
        expected = {(f'C{c}/A{a} '+m,t) for c,a,t in c5+other for m in ('AB','BA')}
        check(len(key)==len(expected) and set(key)==expected, 'new upright contacts')
        attacks = rooms(post,records,expected,[box,w.packed(box)])
        trials[str(width)] = dict(source=source,packed=packed,keys=receipt(key),
                                  bothFirst78=attacks['matchedLampBoth'],firstAmber91=attacks['firstAmber91'])
    return trials


def pair(before,after,precision,measure,records):
    reference = gz(ARCH/'fanlight/routes/before-lines.json.gz')
    old,old_focus = f.validate_lines(reference,before)
    now,new_focus = f.validate_lines(reference,after)
    check(before['frame']['faces']==298 and before['frame']['triangles']==580 and
          after['frame']==dict(before['frame'],faces=304,triangles=592), 'one new post')
    left,right = precision['before'],precision['after']
    check(left['priorHash']==right['priorHash'], 'original 298 faces moved')
    check(left['rows']==[r for r in right['rows'] if r['name']!='post'], 'earlier crossings')
    previous = gz(PREV/'precision.json.gz')['after']
    check(len(left['rows'])==320 and left['rows']==previous['rows'] and
          left['bands']==previous['bands'] and
          all(v==right['bands'][k] for k,v in left['bands'].items()), 'earlier tie measurements')
    for phase,source in [('before',before),('after',after)]:
        check(precision[phase]['counts']==dict(segments=118043,clear=94668,reverseLamp=577,
            reverseFrame=source['complete']['any'],clearHits=0,box=2376,packedPulseTests=3768),
            'reciprocal lines')
    check(before['story']==after['story'] and old_focus==new_focus and
          before['focusHits']==after['focusHits'], 'tour or A3 shots changed')
    post = [r for r in right['rows'] if r['name']=='post']
    contact = [(r['label'],r['t']) for r in post]
    check(len(contact)==44 and receipt(contact)==measure['keys'], 'predicted intersections')
    check(right['bands']['post'][1]==measure['packed']['box'], 'packed shape')
    segments = {key:ends for key,ends,blank in w.segments(before,records) if blank}
    for row in post:
        p,q = segments[row['label'],row['t']]
        for mode,box in zip(('source','packed'),right['bands']['post'],strict=True):
            for entry,point in zip(row[mode],b.clip(p,q,box),strict=True):
                margins = [1000*min(x-a,d-x) for x,(a,d) in zip(point,box,strict=True)]
                check(298<=entry['face']<304 and math.dist(entry['at'],point)<1e-10 and
                      entry['axis']==margins.index(min(margins)) and
                      abs(entry['spareMm']-sorted(margins)[1])<1e-8, 'entry face or position')
    added = set()
    for a,z in zip(before['contacts78'],after['contacts78'],strict=True):
        check(a[:5]==z[:5], 'native ray or shaft changed')
        if a[5]!=z[5]:
            check(not a[4] and not a[5] and z[5] and 298<=z[5][0]<304, 'changed existing cover')
            added.add(tuple(z[:2]))
    check(added==set(contact) and b.frames(sorted(added))==measure['packed']['windows'], 'new stops')
    check(old['marked']==1174 and now['marked']==1218 and now['missed']==1158, 'coverage')
    gaps = n.margins(post,'post')
    for mode in ('source','packed'):
        for expected,row in zip(measure[mode]['minEdgeMm'],gaps[mode],strict=True):
            check(abs(expected[0]-row['mm'])<1e-8 and row['mm']>1, 'entry margin')
    return dict(before=old,after=now,widthMm=WIDTH,newlyMarked=b.frames(sorted(added)),
                newSouth=gaps,repeat=0,legacyTies=len(left['rows'])),added


def compare(dest,editions):
    records = f.baseline()
    previous = read(PREV/'comparison.json')
    before = gz(PREV/'lines.json.gz')
    after = gz(dest/'lines.json.gz')
    tests = gz(dest/'precision.json.gz')
    direct = gz(ARCH/'bluewire/routes/direct.json.gz')
    extra = gz(ARCH/'northreed/routes/supplement.json.gz')
    post = gz(dest/'post.json.gz')
    parcel = gz(ARCH/'fanlight/routes/after-parcel.json.gz')['visits']
    check(editions['before']['mapRevision']!=editions['after']['mapRevision'], 'edition identity')
    for phase,tag in TAGS.items():
        e = editions[phase]
        check(e['release']==tag and e['torso']==previous['editions']['after']['torso'], 'full trajectories')
        hashes = {k:receipt(f.stamped(v,k,e)) for k,v in records.items()}
        stamp = dict(server=e['serverSha256'],mapRevision=e['mapRevision'])
        hashes.update(parcel=receipt(dict(stamp,visits=parcel)),direct=receipt(dict(stamp,attacks=direct)),
                      supplement=receipt(dict(stamp,attacks=extra)),post=receipt(dict(stamp,attacks=post)),
                      lines=receipt(before if phase=='before' else after),inspect=receipt(tests[phase]))
        for key,value in hashes.items():
            check(e['hashes'][key]==value, tag+' replay '+key)
        check(hashes==e['hashes'], 'publication hashes')
    trials = gauges(before,records,direct+extra,post)
    frame,added = pair(before,after,tests,trials[str(WIDTH)],records)
    check(f.routes(dict(visits=parcel))==previous['delivery'], 'delivery')
    check(before['directed']==after['directed']==previous['pulses'] and
          not after['directed']['blockedByMesh'] and f.w.intercepts(WICK)==previous['intercepts'], 'A3 controls')
    boxes = [v for group in tests['after']['bands'].values() for v in group]
    check(n.extra_pulses(direct,boxes)==previous['extraShots'], 'direct rooms')
    base = read(ARCH/'northreed/routes/isolated-south.json')
    controls = n.supplement(base,records,extra,boxes)
    check(controls==base['validation'] and controls['intended']==72, 'supplemental shots')
    successful = [(s['label'],s['tick']) for s in extra if s['occupied']['cyanRecipient']]
    check(b.frames(successful)==previous['supplement']['successful'], 'changed supplement hits')
    current = rooms(post,records,added,boxes)
    retained = {k:previous[k] for k in ('routes','patrols','guideSteps','delivery','arrivals','positions',
                                       'roomShots','pulses','intercepts','extraShots','supplement')}
    return dict(editions=editions,frame=frame,post=current,**retained),trials


def seal(dest):
    dest.mkdir(exist_ok=True,parents=True)
    editions,tests = {},{}
    for phase in TAGS:
        raw = read(SEALED/(phase+'-cerulean.json'))
        stamp = {k:raw[k] for k in ('release','mapRevision','serverSha256')}
        hashes = {}
        for k in f.baseline():
            get = gz if k.endswith('.gz') else read
            hashes[k] = receipt(get(SEALED/(phase+'-'+k)))
        for k in ('lines','parcel','direct','inspect','supplement','post'):
            data = read(WORK/f'{phase}-{k}.json')
            hashes[k] = receipt(data)
            if k=='inspect':
                tests[phase] = data
            if phase=='after' and k in ('lines','post'):
                pack(dest/f'{k}.json.gz',data if k=='lines' else data['attacks'])
        editions[phase] = dict(stamp,hashes=hashes,torso=file_hash(WORK/(phase+'-torso.json')))
    pack(dest/'precision.json.gz',tests)
    summary,trials = compare(dest,editions)
    save(dest/'comparison.json',summary)
    save(dest/'gauges.json',trials)
    verify(dest)


def verify(dest):
    recorded = read(dest/'comparison.json')
    check(compare(dest,recorded['editions'])==(recorded,read(dest/'gauges.json')), 'report drift')
    print('Verified',recorded['frame']['after'],recorded['post'])


if __name__=='__main__':
    op = sys.argv[1]
    arg = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ARCH/'filigree/routes'
    if op in TAGS:
        native(arg,op)
        inspect(arg,op)
    elif op=='inspect':
        inspect(arg,sys.argv[3])
    elif op=='verify':
        verify(arg)
    elif op=='seal':
        seal(arg)
    else:
        raise ValueError(op)
