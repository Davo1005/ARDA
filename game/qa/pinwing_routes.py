"""Pinwing. Coil Market walking and isolated depth tests built from the room checks."""
import sys, json, hashlib, gzip, math
from pathlib import Path
import inkflight_routes as old
from inkflight_routes import gf, market, QA, PHASES, ARCHIVE, read, require, save, run, tw
WORK=old.WORK=gf.WORK=market.WORK=market.old.WORK=old.ROOT/'.local-check/pinwing-nav'
INK=ARCHIVE/'inkflight/routes'

def production(pub,phase):
    old.native(phase,pub)
    raw=(WORK/phase/'studio.json').read_bytes()
    meta=read(WORK/phase/'production.json')
    ref=gzip.decompress((INK/'studio.json.gz').read_bytes())
    require(market.restored(ref,meta)==raw,'workshop changed')
    print(old.studio_summary(json.loads(raw)))
    meta['studioSha256']=hashlib.sha256(raw).hexdigest()
    save(WORK/phase/'production.json',meta)

def depth(pub,phase):
    """Execute occupied navigation and server shots in a separate process using in-memory worlds."""
    td=WORK/('depth-'+phase)
    td.mkdir(exist_ok=True,parents=True)
    def source(name):
        return (QA/(name+'_routes.cs')).read_text(encoding='utf8')
    ink,access=source('inkflight').split('// END LAYOUTS')
    head=ink.split('var fit=')[0]+source('pinwing')+'\n'
    code=gf.splice(source('nutfall'),'foreach(var variant in new[]','        var room=new GameRoom',head)
    code=code.replace('test.Name','name').replace('test.Value.TryGetProperty','recorded&&data.TryGetProperty')
    code=code.replace('        var centre=','        if(!recorded)yaw=Heading(p1,p2,8);\n        var centre=')
    code=code.replace('var angular=', 'var aimMasks=new Dictionary<string,string>();\n        var angular=')
    code=code.replace('int hits=0;', 'int hits=0;\n            var selection=new char[offsets.Length];')
    code=code.replace('if(probe.FireAt(a,aim,s[0]==\'C\')==pair[1])hits++;', """bool hit=probe.FireAt(a,aim,s[0]=='C')==pair[1];
                if(hit)hits++;
                selection[i]=hit?'*':'.';""")
    code=code.replace('angular[model+','aimMasks[model+"/"+s]=new string(selection);\n            angular[model+')
    code=code.replace('int clear=0,selectable=0;', 'int clear=0,selectable=0;\n            var yaws=new List<double>();')
    code=code.replace('                selectable++;','                selectable++;yaws.Add(a);')
    code=code.replace('chosen,\n                damaged','chosen,yaws,sourceContacts=s1.WallContactSequence,\n                damaged')
    code=code.replace('insertedRespawn,angular,sweep','insertedRespawn,angular,aimMasks,sweep')
    paths=source('gatefoil').replace('grid.AddRange(','''foreach(var id in route.Cells)masks[id]=[Links(startMesh)[id],Slim(startMesh)[id]];
                grid.AddRange(''')
    code=gf.splice(code,'async Task<object> Tracks','[UnsafeAccessor(UnsafeAccessorKind.Field,Name="clock")]',paths+'\n'+access+'\n')
    code=code.replace('new{add,rows,paths}','new{add,rows,paths,topology=Topology(await BotNavigationMesh.Load(w))}')
    code=code.replace('original.MapRevision,variants','original.MapRevision,variants,masks')
    code=code.replace('Console.WriteLine($"{variant} {name} {angular.Values.Sum()}");','')
    code=code.replace('    var paths=await Tracks(w);','    Console.WriteLine(variant);\n    var paths=await Tracks(w);')
    file=td/'Run.cs'
    file.write_text(code,encoding='utf8')
    exe=tw.build(td,pub,[file,QA/'BotNavigationChecks/RoomDamageReplay.cs'])
    (td/'original.json').write_bytes(old.archived('rooms'))
    run('dotnet',exe,pub,td/'original.json',td/'depth.json')

def doors(pub,phase):
    d=WORK/phase
    archive=ARCHIVE/'nutfall/checks/coil.json.gz'
    poses=json.loads(gzip.decompress(archive.read_bytes()))['traces']
    signed={k:r['native'] for k,r in poses.items() if r['group']=='doorOffset'}
    require(len(signed)==38,'original doors')
    for key,r in signed.items():
        lane=key.startswith('lane/0/')
        require(lane or key.startswith('return/0/'),'fixture')
        require(r['source'][::2]==[48.75,-5.05 if lane else -11.36] and
                r['goal'][::2]==([53.075,-5.05] if lane else [44.71,-12.98]),'coordinates')
    path=[[48.75,-5.05],[48.75,-3.66],[53.075,-3.66],[53.075,-5.05],[53.075,-11.36],
          [48.75,-11.36],[44.71,-11.36],[44.71,-12.98]]
    save(d/'lane.json',dict(path=path))
    save(d/'ends.json',dict(kitchen=[*path[0],1.5707963267948966],lane=[*path[3],-1.5707963267948966],
                            court=[*path[5],-1.952155946021021],gate=[*path[-1],1.189436707568772]))
    run('dotnet',d/'bin/BotNavigationChecks.dll',pub,d/'doors.json',d/'lane.json',d/'ends.json')

def clearance(data):
    people=data['human']
    walkers=[l for p in people for l in p['legs']]
    bots=[l for b in data['bots'] for l in b['legs']]
    require(len(people)==4 and {(p['team'],p['crouch']) for p in people}==
            {(t,c)for t in ['cyan','amber']for c in (False,True)},'walkers')
    require(len(bots)==256 and all(l['plans']==1 and not l['contacts'] and
            math.hypot(*(l['goal'][a]-l['feet'][a] for a in 'xz'))<.5 for l in bots),'bot reach')
    keys=['kitchen','lane','court','gate']
    controls={}
    for p in people:
        require(not p['replans'] and p['error']<.002 and [s['name'] for s in p['stops']]==keys,'approach')
        require([l['reverse']for l in p['legs']]==[False,True],'direction')
        for s in p['stops']:
            require(s['gap']>.198 and s['hitDistance'] is not None,'legal and centre blocked')
            controls[s['name']]=dict(target=s['target'],gapMm=round(s['exact']*1000,4),nearest=s['source'])
    require(sum(l['t']for l in walkers)==7268 and all(len(l['frames'])==l['t'] and l['min']>.198 for l in walkers),'frames')
    return dict(controls=controls,botLegs=len(bots),botTicks=sum(l['ticks']for l in bots),
                steps=sum(l['t']for l in walkers),gapMm=round(1000*min(l['min'] for l in walkers),4),
                centerBlocked=sum(len(p['stops']) for p in people))

def envelope(rows):
    """Distance past the fixed x extent at the first z edge, before target entry."""
    out={}
    for pair in ('a1/c8','a8/c8','c7/a2'):
        s=rows[pair]['sweep'][8]
        x,_,z=s['source']
        tx,_,tz=s['target']
        east=pair=='c7/a2'
        zm,xm,sign=(12.125,-3.251,1) if east else (-21.175,-.350,-1)
        margins=[]
        for yaw in s['yaws']:
            dx,dz=math.sin(yaw),math.cos(yaw)
            side=(tx-x)*dz-(tz-z)*dx
            along=(tx-x)*dx+(tz-z)*dz
            entry=along-math.sqrt(max(0,.45**2-side**2))
            t=(zm-z)/dz
            miss=sign*(x+t*dx-xm)
            require(abs(side)<=.45+1e-9 and 0<t<entry and miss>0 and sign*dx>0,'valid segment')
            margins.append(dict(yaw=yaw,gapMm=round(1000*miss,5),entry=entry))
        out[pair]=dict(x=xm,z=zm,source=s['source'],target=s['target'],rays=margins,
                       minimumMm=min(m['gapMm'] for m in margins),maximumMm=max(m['gapMm'] for m in margins))
    return out

def audit_depth(data):
    layouts=data['variants']
    require(len(layouts)==35,'layout count')
    controls=json.loads(gzip.decompress((INK/'trial.json.gz').read_bytes()))['variants']
    paths=controls['base']['paths']
    require(len(paths)==48 and all(r['plans']==1 and r['arrived'] and r['error']<.5 and
            r['wallContactSequence']==0 for r in paths.values()),'accepted routes')
    for key in ['base','pair25','six25']:
        for name,row in controls[key]['rows'].items():
            got=layouts[key]['rows'][name]
            require(all(got[f]==v for f,v in row.items() if f!='sweep') and
                    all(all(h[f]==v for f,v in s.items()) for s,h in zip(row['sweep'],got['sweep'],strict=True)),
                    'historical result '+key+' '+name)
    results={}
    for key,layout in layouts.items():
        require(layout['paths']==paths and not layout['topology']['edits'],'route or topology '+key)
        plates={str(round(b['w']*1000)):b for b in layout['add']}
        extents={}
        if key!='base':
            for width,x,z,d in [(349,-3.4255,12.5,.75),(25,-.3375,-21.5,.65)]:
                b=plates[str(width)]
                require(abs(b['x']-x)<1e-9 and abs(b['z']-z)+b['d']/2<=d/2+1e-9 and
                        abs(1000*b['w']-width)<1e-9,'plate bounds')
                extents[str(width)]=[round(b['z']*1000,4),round(b['d']*1000)]
        rows=layout['rows']
        require(rows.keys()==controls['base']['rows'].keys()|{'c8/a1','c8/a8'},'all twelve directions')
        lower=layouts['fullSix' if key in ('six25','fullSix') else 'full']['rows']
        counts=dict(stationary=0,recorded=0,reaimed=0,advancing=0,selectable=0,returned=0,forced=0)
        for name,row in rows.items():
            target=name.split('/')[1]
            reverse=name.startswith('c8/')
            sequence=row['sequence']
            require([p['ms'] for p in sequence[:5] if p['accepted']]==[0,300,600] and
                    row['edge']['clear']==(sequence[0]['armor']==0),'cadence')
            if len(sequence)==6:
                last=sequence[-1]
                require(last['accepted'] and last['spawn']==row['initial']+1 and last['ms']==600 and
                        last['shooter']!=sequence[0]['shooter'],'return')
                counts['forced']+=int(row['insertedRespawn'])
                counts['returned']+=int(last['armor']==0)
            require(len(row['aimMasks'])==12,'models and stances')
            for stance,mask in row['aimMasks'].items():
                require(mask.count('*')==row['angular'][stance] and len(mask)==109 and
                        all(l=='.' or h=='*' for l,h in zip(lower[name]['aimMasks'][stance],mask)),'heading inclusion')
            stationary=sum(row['angular'].values())
            for i,s in enumerate(row['sweep']):
                require(s['ms']==50*i and s['selectable']==len(set(s['yaws'])) and
                        s['damaged']==(target if s['selectable'] else None),'actual recipient')
                require(set(lower[name]['sweep'][i]['yaws'])<=set(s['yaws']),'moving aim inclusion')
                ref=layouts['base']['rows'][name]['sweep'][i]
                require(all(s[j]==ref[j] for j in ['source','target','contacts','sourceContacts']),'movement')
                if 'c8' in name:
                    where,contacts=('source','sourceContacts') if reverse else ('target','contacts')
                    require(s[contacts]==(0 if i<8 else 1) and (i<8 or abs(s[where][2]+22.275)<1e-8),'C8 wall')
            if reverse:
                require(not stationary and not any(s['damaged'] for s in row['sweep']),'reverse')
            else:
                counts['stationary']+=stationary
                counts['recorded']+=int(sequence[0]['armor']==0)
                counts['reaimed']+=int(row['sweep'][0]['damaged'] is not None)
                counts['advancing']+=sum(s['damaged'] is not None for s in row['sweep'][1:])
                counts['selectable']+=sum(s['selectable'] for s in row['sweep'])
        require(sum(len(r['sequence'])==6 for r in rows.values())==4,'return controls')
        results[key]=dict(platesZandDepthMm=extents,**counts,
                          aims400={p:rows[p]['sweep'][8]['selectable'] for p in ['a1/c8','a8/c8','c8/a1','c8/a8','c7/a2']})
    for thin,thick in [('pair25','full'),('six25','fullSix')]:
        for p,r in layouts[thin]['rows'].items():
            other=layouts[thick]['rows'][p]
            require(all(r[f]==other[f] for f in ['aimMasks','sequence','sweep']),'full-depth comparison')
    return dict(ordersPerLayout=48,layouts=results,rays400=envelope(layouts['full']['rows']))

def sprint(pub,phase):
    depot=WORK/phase
    work=depot/'run'
    work.mkdir(exist_ok=True)
    spec=(depot/'market.csproj').read_text()
    file=work/'Sprint.cs'
    project=work/'Sprint.csproj'
    project.write_text(spec.replace((QA/'goldfold_routes.cs').as_posix(),file.as_posix()))
    code=(QA/'goldfold_routes.cs').read_text()
    code=gf.splice(code,'    foreach(bool crouch in','}\nvar info=','    Walk(team,false);\n')
    code=gf.splice(code,'    var stops=', 'void Travel(','''    human.Add(new {team,crouch,spawn,legs});
}
''')
    code=code[:code.index('void Travel(')]
    code=code.replace('path,human,bots,checks','path,human,blocks=world.Blocks')
    code=code.replace('p.Z),crouch,false);','p.Z),false,true);').replace('p.Crouching==crouch','p.Sprinting && !p.Crouching')
    require('false,true);' in code and 'p.Sprinting' in code,'sprint hooks')
    file.write_text(code)
    run('dotnet','build',project,'-c','Release','--artifacts-path',work/'obj',
        '-o',work/'bin','-p:GameDir='+str(pub),'-v:q')
    run('dotnet',work/'bin/BotNavigationChecks.dll',pub,depot/'sprint.json',depot/'lane.json',depot/'ends.json')

def sha(raw):return hashlib.sha256(raw).hexdigest()

def audit(dest,packages):
    assets={k:old.archived(k) for k in ('camera','market','rooms','booth')}
    assets['studio']=gzip.decompress((INK/'studio.json.gz').read_bytes())
    for k in ('doors','sprint','depth'):
        assets[k]=gzip.decompress((dest/(k+'.json.gz')).read_bytes())
    for key,raw in assets.items():
        for phase in PHASES:
            meta=packages[phase]
            stamped=raw if key=='camera' else market.restored(raw,meta)
            require(sha(stamped)==meta[key+'Sha256'],'receipt '+phase+' '+key)
    prior=read(INK/'comparison.json')
    for key in ('market','booth','camera','rooms','studio'):
        require(prior['packages']['after'][key+'Sha256']==packages['before'][key+'Sha256'],'Inkflight '+key)
    sprint=json.loads(assets['sprint'])
    legs=[l for p in sprint['human'] for l in p['legs']]
    require(len(legs)==4 and all(l['min']>.037 and l['t']==(468 if l['reverse'] else 427) for l in legs),'sprint')
    shoulder=read(dest/'shoulder.json')
    require(all(shoulder[k]==packages['after'][k] for k in ('server','mapRevision')),'shoulder publication')
    modes={}
    for mode in ('ordinary','peakHit','stressOnly'):
        group=[c for k,c in shoulder['cases'].items() if k.endswith('/'+mode)]
        poses=sum(c['poses'] for c in group)
        require(len(group)==6 and poses==54348 and all(c['vertices']==c['poses']*100 for c in group),'vertices')
        overlaps=sum(len(c['intersections']) for c in group)
        require(overlaps==(18 if mode=='stressOnly' else 0),'mantle collision')
        modes[mode]=dict(poses=poses,maxRadiusMm=round(max(c['maxR'] for c in group)*1000,5),
                         minBoxGapMm=round(min(c['wallBoxMinimum'] for c in group)*1000,5),
                         wallIntersections=overlaps)
    return dict(packages=packages,market=prior['market'],booth=prior['booth'],printWorkshop=prior['printWorkshop'],
                openings=prior['openings'],doors=clearance(json.loads(assets['doors'])),
                sprint=dict(steps=sum(l['t'] for l in legs),minGapMm=1000*min(l['min'] for l in legs)),
                shoulderSha256=sha((dest/'shoulder.json').read_bytes()),mantle=modes),audit_depth(json.loads(assets['depth']))

def seal(dest):
    dest.mkdir(exist_ok=True,parents=True)
    packages={}
    for phase in PHASES:
        d=WORK/phase
        meta=packages[phase]=read(d/'production.json')
        for key,path in [('doors',d),('sprint',d),('depth',WORK/('depth-'+phase))]:
            raw=(path/(key+'.json')).read_bytes()
            meta[key+'Sha256']=sha(raw)
            if phase=='after':
                (dest/(key+'.json.gz')).write_bytes(gzip.compress(raw,compresslevel=6,mtime=0))
    (dest/'shoulder.json').write_bytes((WORK/'shoulder.json').read_bytes())
    summary,depths=audit(dest,packages)
    save(dest/'comparison.json',summary)
    save(dest/'layouts.json',depths)
    print('PASS 35 paired layouts, 1,680 planner orders and 1,312 live route legs per publication')

def verify(dest):
    expected=read(dest/'comparison.json')
    proof,layouts=audit(dest,expected['packages'])
    require(proof==expected and layouts==read(dest/'layouts.json'),'archive')
    print('PASS archived Pinwing controls')

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op in PHASES:
        production(arg,op)
        doors(arg,op)
    elif op=='doors':doors(arg,sys.argv[3])
    elif op=='sprint':sprint(arg,sys.argv[3])
    elif op=='depth':depth(arg,sys.argv[3])
    elif op=='seal':seal(arg)
    elif op=='verify':verify(arg)
    else:raise ValueError(op)
