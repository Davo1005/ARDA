"""Fanlight · native deck returns, lamp contact, and private Coil Market controls."""
import sys, json, gzip, math, subprocess
from pathlib import Path
from CeruleanArrivals import wickglass as w
from CeruleanArrivals.wickglass import read, check, run, file_hash, receipt
QA=Path(__file__).resolve().parent
WORK=QA.parents[1]/'.local-check/fanlight-nav'
SEALED=WORK/'sealed'
ARCH=QA.parent/'verification/arda-worlds'
WICK=ARCH/'wickglass/native'
TAGS={'before':'Quillfire','after':'Fanlight'}

def capture(pub, phase, guide_only=False):
    if not guide_only:
        run(sys.executable,'-B',w.HERE/'run.py',phase,pub,WORK,TAGS[phase])
    run('node',w.HERE/'guide.mjs',pub/'wwwroot',WORK/'story.json')
    guide=WORK/('guide-'+phase)
    run('dotnet','build',w.HERE/'Cerulean.csproj','-c','Release','--artifacts-path',WORK/('obj-'+phase),
        '-o',guide,f'-p:GameDir={pub}','-p:WickglassWalk=true','-v:q')
    stem=phase+'-cerulean-'
    run('dotnet',guide/'BotNavigationChecks.dll',pub,WORK/'story.json',SEALED/(stem+'story.json'),
        SEALED/(stem+'openings.json'),WORK/(phase+'-torso.json'))
    raw=read(SEALED/(phase+'-cerulean.json'))
    check(file_hash(pub/'PrismYard.Server.dll')==raw['serverSha256'],'application package')
    guide=w.guide_checks(WORK,phase,raw['serverSha256'],raw['mapRevision'])
    check(guide==read(WICK/'wickglass-navigation.json')['builds'][1]['guide'],'same tour')
    print(TAGS[phase],guide['steps'],'verified stops')

def lines(pub,phase):
    script=(w.HERE/'lantern.mjs').read_text(encoding='utf8')
    script=script[:script.index('console.log(JSON.stringify({background')]
    for tag in ('m.id','v.mesh'):
        key=tag+'!=="wickglass-marker"'
        check(script.count(key)==1,'expected geometry marker')
        script=script.replace(key,key+'&&'+tag+'!=="fanlight-frame"')
    script=script.replace('"wickglass-marker"];','"wickglass-marker","fanlight-frame"];')
    runner=WORK/'fanlight.mjs'
    runner.write_text(script+'\n'+(QA/'fanlight_routes.mjs').read_text(encoding='utf8'),encoding='utf8')
    data=subprocess.check_output(['node',runner,pub,WORK,phase])
    target=WORK/(phase+('-pilot' if pub.name=='PrismYard.Server' else '')+'-lines.json')
    target.write_bytes(data)
    q=json.loads(data)
    print(target.name,q.get('frame'),q['complete'],'remaining',q['remaining'],'old',q['total']['lampMesh'])
    print(q['byHeight'])
    check(not q['violations'] and not q['total']['clearHits'],'new clear line blocked')
    check(q['parkedChecks']==122 and q['total']['clear']==94668,'focus/clear counts')
    check(q['total']['lanternCrossings']==2376 and q['total']['combined']==577,'baseline archived contacts')
    if phase=='after':check(q.get('frame') is not None,'frame missing')

def parcel(pub,phase):
    d=WORK/('parcel-'+phase)
    d.mkdir(exist_ok=True)
    src=(QA/'sunplume_routes.csproj').read_text().replace('sunplume_routes.cs','fanlight_routes.cs')
    project=d/'parcel.csproj'
    project.write_text(src.replace('<Compile Include="','<Compile Include="'+QA.as_posix()+'/'))
    run('dotnet','build',project,'-c','Release','--artifacts-path',d/'obj','-o',d/'bin',f'-p:GameDir={pub}','-v:q')
    run('dotnet',d/'bin/BotNavigationChecks.dll',pub,WORK/(phase+'-lines.json'),WORK/(phase+'-parcel.json'))

def side(pub,phase):
    # Use the original room driver prefix and raw angle references, and the
    # published room's own movement, target selection and damage rules.
    import quillfire_routes as prev
    folder=WORK/('sides-'+phase)
    folder.mkdir(parents=True,exist_ok=True)
    src=(QA/'nutfall_routes.cs').read_text(encoding='utf8')
    prefix=src[:src.index('object Ray(')]
    prefix=prefix.replace('bool raises','bool swap').replace('Team("cyan"),Team("amber")',
        'Team(swap?"amber":"cyan"),Team(swap?"cyan":"amber")')
    prefix=prev.gf.splice(prefix,'..front.Cover.Select',',..plates]','..front.Cover')
    hooks=src[src.index('[UnsafeAccessor(UnsafeAccessorKind.Field,Name="clock")]'):]
    code=folder/'Side.cs'
    code.write_text(prefix+(QA/'fanlight_routes.csx').read_text(encoding='utf8')+hooks)
    runner=prev.tw.build(folder,pub,[code,QA/'BotNavigationChecks/RoomDamageReplay.cs'])
    (folder/'room.json').write_bytes(prev.archived('rooms'))
    run('dotnet',runner,pub,folder/'room.json',WORK/(phase+'-sides.json'))

def sidesteps(data):
    prior=json.loads(gzip.decompress((ARCH/'quillfire/routes/sides.json.gz').read_bytes()))
    check(data['mapRevision']==prior['mapRevision'],'Coil edition')
    home=data['variants']['home']
    other=data['variants']['exchange']
    check(len(home)==len(other)==128,'side set')
    def swap(name):
        return None if name is None else ('c' if name[0]=='a' else 'a')+name[1:]
    output=[]
    for row,rev in zip(home,other,strict=True):
        converted={k:swap(rev[k]) for k in ('shooter','intended','third','recipient')}
        check(row==dict(rev,**converted),'reversed bank replay')
        check(row['intended']=='a8' and row['shooter']=='c8' and row['third']=='a1','lineup')
        stance='advance' if row['advance'] else 'release'
        side='left' if row['side']==-1 else 'right'
        sample=prior['variants']['home']['series'][f'c8/a8/{stance}/{side}'][(row['instant']-400)//50]
        check(row['from']==sample['atNear'] and row['to']==sample['atFar'] and row['centre']==sample['centre'],
              'same two players')
        check(row['reachable']==sample['reachable']==row['diverted']+len(row['found']),'same geometry')
        if row['policy']=='standing':
            check(sample['found']==row['found'] and row['interposer']==[0,1.21,19],'same standing actor')
            if not row['aimCentre']:check(sample['recipient']==row['recipient'],'prior strike')
        if row['policy']=='absent':
            check(row['interposer'] is None and row['diverted']==0,'omission')
        check(not row['wallContactSequence'],'third player contact')
        if not row['aimCentre'] and row['found']:
            check(row['recipient']=='a8' and row['aimed']==row['found'][0],'reachable recipient')
        if row['aimCentre']:
            check(row['aimed']==row['centre'],'centre')
            if side=='left' and not row['advance']:
                output.append([row['instant'],row['policy'],row['reachable'],len(row['found']),row['recipient']])
    return {'accepted':len(home)+len(other),'reference':receipt(prior['variants']['home']['series']),
        'fields':['ms','interposer','clear','selectableA8','centreRecipient'],'leftOnRelease':output}

def routes(data):
    rows=data['visits']
    check(len(rows)==len({(a['team'],a['crouch'],a['detour']) for a in rows})==8,'parcel visits')
    for a in rows:
        check(not a['wallContactSequence'] and not a['replans'] and a['home']<=.002,'delivery return')
        expected=['Aid chest']+(['Lift brake','Brake drum'] if a['detour'] else [])+[
            'Lift steps','Gold steps','Upper square','Gold steps','Clinic pulleys','Market corner']
        if a['detour']:expected+=['Lockout']
        expected+=['Porters’ mark','Night line']
        stops=a['stops']
        check([t['name'] for t in stops]==expected and all(t['error']<=.002 and not t['bumps'] for t in stops),'parcel stops')
        check([t['y'] for t in stops if t['direct']]==[3.6,0],'stair loop')
    return dict(circuits=len(rows),stops=sum(len(a['stops']) for a in rows),
                stairRuns=sum(t['direct'] for a in rows for t in a['stops']),
                ticks=[a['ticks'] for a in rows],maxReturnError=max(a['home'] for a in rows))

def gz(path):
    return json.loads(gzip.decompress(path.read_bytes()))

def baseline():
    records={}
    for f in WICK.glob('after-cerulean*'):
        key=f.name[6:]
        records[key]=gz(f) if f.suffix=='.gz' else read(f)
    check(len(records)==7,'equivalent baseline set')
    return records

def stamped(data,name,edition):
    out=data.copy()
    for key in ('mapRevision','serverSha256','release','revision'):
        if key in out:out[key]=edition['mapRevision' if key=='revision' else key]
    if 'race' in out:out['race']=dict(out['race'],mapRevision=edition['mapRevision'])
    return out

def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')

def pack(path,data):
    path.write_bytes(gzip.compress(json.dumps(data,separators=(',',':'),ensure_ascii=False).encode(),mtime=0))

def seal(dest):
    dest.mkdir(exist_ok=True,parents=True)
    records=baseline()
    editions={}
    for phase,tag in TAGS.items():
        rows=read(SEALED/f'{phase}-cerulean.json')
        stamp={k:rows[k] for k in ('mapRevision','release','serverSha256')}
        check(stamp['release']==tag,'name')
        checks={}
        for key,prior in records.items():
            path=SEALED/(phase+'-'+key)
            current=gz(path) if key.endswith('.gz') else read(path)
            check(current==stamped(prior,key,stamp),phase+' '+key)
            checks[key]=receipt(current)
        for name in ('lines','parcel','sides'):
            data=read(WORK/f'{phase}-{name}.json')
            checks[name]=receipt(data)
            pack(dest/f'{phase}-{name}.json.gz',data)
        editions[phase]=dict(stamp,hashes=checks,torso=file_hash(WORK/f'{phase}-torso.json'))
    result=analyse(dest,editions)
    save(dest/'comparison.json',dict(editions=editions,**result))
    print('Passed',result['lines'],result['delivery'])

def verify(dest):
    payload=read(dest/'comparison.json')
    editions=payload.pop('editions')
    result=analyse(dest,editions)
    check(payload==result,'changed comparison')
    print('Verified',result['lines'],result['market']['accepted'],'lateral controls')

def validate_lines(old,now):
    source=read(WICK/'wickglass-navigation.json')['builds'][1]
    historic=source['lamp']
    for data in (old,now):
        for key in ('lamp','marker','probes','height','retainedGeometry'):
            check(data[key]==historic[key],key+' changed')
        check(data['total']=={k:v for k,v in historic['total'].items() if k!='outerContacts'},'Wickglass controls')
        check(not data['violations'] and data['parkedChecks']==122,'focus sight')
        check(data['story']==old['story'],'tour inputs')
        background=data['background']
        check(background['raw']==background['failed']==background['decoded'],'missing scene models')
        check(data['total']['clear']==94668 and data['total']['clearHits']==0 and
              data['complete']['clearHits']==0 and data['complete']['outside']==0,'new obstruction')
        check(len(data['contacts78'])==data['total']['lanternCrossings']==2376,'native contact sample')
    frame=now['frame']
    check(old['frame'] is None and frame['name']=='fanlight-frame' and frame['decoration'],'isolated addition')
    x,y,z=frame['box']
    check(6.33<=x[0]<x[1]<=6.77 and -20.32<=z[0]<z[1]<=-19.88,'footprint')
    # Check each hit against the archived entry/exit span independently.
    counts=dict(original=0,onlyFrame=0,overlap=0,missed=0)
    for a,b in zip(old['contacts78'],now['contacts78'],strict=True):
        label,tick,entry,exit,shaft,added=b
        check(a[:5]==b[:5] and a[5] is None,'box or shaft moved')
        for hit in (shaft,added):
            if hit:
                p=hit[1:]
                check(abs(math.dist(entry,p)+math.dist(p,exit)-math.dist(entry,exit))<1e-6,'segment')
        if shaft:counts['original']+=1
        if added:
            check(0<=added[0]<frame['faces'],'face out of range')
            counts['overlap' if shaft else 'onlyFrame']+=1
        elif not shaft:counts['missed']+=1
    check(counts['original']==577 and counts['missed']==now['remaining'] and
          counts['onlyFrame']==now['complete']['added']>0 and counts['overlap']==now['complete']['repeat'],
          'coverage')
    check(counts['onlyFrame']+counts['overlap']==now['complete']['any'],'brace hits')
    check(len(now['focusHits'])==366 and now['complete']['moving']==244 and now['complete']['parked']==122,'key poses')
    focus={}
    for a,b in zip(old['focusHits'],now['focusHits'],strict=True):
        pair,mark,mode,t,box,shaft,bar,clear=b
        check(a[:6]==b[:6] and a[-1]==clear and a[6] is None,'prior controls')
        key=pair+'/'+mark+'/'+mode
        row=focus.setdefault(key,{'box':[],'shaft':[],'frame':[],'gap':[]})
        if box:row['box'].append(t)
        if shaft is not None:row['shaft'].append(t)
        if bar is not None:
            check(box and not clear,'blocked moving opening')
            row['frame'].append(t)
        if box and bar is None and shaft is None:row['gap'].append(t)
    for key,row in focus.items():
        if '/A/' in key:check(row==focus[key.replace('/A/','/B/')],'assignment symmetry')
    return dict(segments=now['total']['segments'],serverClear=now['total']['clear'],newBlocks=0,
        crossings=len(now['contacts78']),marked=counts['original']+counts['onlyFrame'],**counts),focus

def analyse(dest,editions):
    records=baseline()
    data={}
    historic=read(WICK/'wickglass-navigation.json')
    for phase,edition in editions.items():
        check(edition['release']==TAGS[phase],'release')
        check(edition['torso']==historic['builds'][1]['torsoSha256'],'full trajectory identity')
        for name,body in records.items():
            restored=stamped(body,name,edition)
            check(receipt(restored)==edition['hashes'][name],'reference '+name)
        for name in ('sides','parcel','lines'):
            body=gz(dest/f'{phase}-{name}.json.gz')
            check(receipt(body)==edition['hashes'][name],name+' checksum')
            if name!='lines':
                check(body['server']==edition['serverSha256'],'wrong room DLL')
                if name=='parcel':check(edition['mapRevision']==body['mapRevision'],'parcel revision')
            data[phase,name]=body
    check(editions['before']['mapRevision']!=editions['after']['mapRevision'],'unchanged release')
    for key,kind in (('sides','variants'),('parcel','visits')):
        check(data['before',key][kind]==data['after',key][kind],key+' movement')
    lines_,focus=validate_lines(data['before','lines'],data['after','lines'])
    opening=records['cerulean.json']
    visits=records['cerulean-returns.json']['trips']
    room=opening['exposure']['roomShots']
    check(sum(kind['accepted'] for kind in room.values())==7808 and room['occupied']['interception']==8,'shots')
    pulses=data['after','lines']['directed']
    check(data['before','lines']['directed']==pulses and not pulses['blockedByMesh'],'new pulse obstruction')
    for label,field in [('attempts','accepted'),('intended','intendedHit'),('bystander','interception'),('miss','miss')]:
        check(pulses[label]==sum(kind.get(field,0) for kind in room.values()),'room recipient tally')
    expected={(m,t,'c8','a6','a3') for m in ('A','B') for t in (28,36,37,38)}
    check({tuple(r[:5]) for r in pulses['occupiedIntercepts']}==expected,'A3 first')
    check(w.intercepts(WICK)==historic['intercepts'],'recipients')
    guide=records['cerulean-story.json']['trips']
    check(sum(len(t['steps']) for t in guide)==352 and len(guide)==32,'walk lengths')
    movement={k:sum(len(t[k]) for t in visits) for k in ('routes','rooms','crossings','sight','visits')}
    return dict(routes=movement,patrols=opening['patrolLegs'],arrivals=opening['arrivalFirsts'],
        positions=opening['samples'],guideSteps=352,roomShots=room,interception=historic['intercepts'],
        lines=lines_,focus=focus,pulses=pulses,market=sidesteps(data['after','sides']),delivery=routes(data['after','parcel']))

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op in TAGS:
        capture(arg,op)
        lines(arg,op)
        parcel(arg,op)
        side(arg,op)
    elif op=='guide':capture(arg,sys.argv[3],True)
    elif op=='lines':lines(arg,sys.argv[3])
    elif op=='parcel':parcel(arg,sys.argv[3])
    elif op=='side':side(arg,sys.argv[3])
    elif op=='seal':seal(arg)
    elif op=='verify':verify(arg)
    else:raise ValueError(op)
