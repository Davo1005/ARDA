"""Paired native sail loft traversal, surface, cover and mesh checks."""
from pathlib import Path
import json,sys,gzip,subprocess
from fanlight_routes import QA,ARCH,run,read,save,file_hash,receipt,check,pack,gz
WORK=QA.parents[1]/'.local-check/sailcloth-routes'

def native(pub,phase):
    work=WORK/phase
    work.mkdir(exist_ok=True,parents=True)
    project=(QA/'sunplume_routes.csproj').read_text().replace('sunplume_routes.cs','sailcloth_routes.cs')
    project=project.replace('<Compile Include="sailcloth_routes.cs"/>',
        '<Compile Include="sailcloth_routes.cs"/><Compile Include="BotNavigationChecks/SpindleReturn.cs"/>')
    (work/'Nav.csproj').write_text(project.replace('<Compile Include="','<Compile Include="'+QA.as_posix()+'/'))
    run('dotnet','build',work/'Nav.csproj','-c','Release','--artifacts-path',work/'obj','-o',work/'bin',f'-p:GameDir={pub}','-v:q')
    run('dotnet',work/'bin/BotNavigationChecks.dll',pub,WORK/(phase+'-local.json'),WORK/(phase+'-return.json'))

def props(pub,phase):
    lib=(QA/'CeruleanArrivals/lantern.mjs').read_text(encoding='utf8')
    src=lib[:lib.index('const folder=')].replace('lisbon','cape-town')
    script=WORK/'loft.mjs'
    script.write_text(src+(QA/'sailcloth_routes.mjs').read_text(encoding='utf8'),encoding='utf8')
    blob=subprocess.check_output(['node',script,pub,WORK/(phase+'-local.json'),WORK/(phase+'-rays.json')])
    (WORK/(phase+'-props.json')).write_bytes(blob)
    print(json.loads(blob)['meshes'])

def east(pub,phase):
    # Keep the original per-tick planner, visitor loadouts and digests.
    project=WORK/'east'
    project.mkdir(parents=True,exist_ok=True)
    (project/'Nav.csproj').write_text((QA/'wheeltrack_checks.csproj').read_text())
    text=(QA/'wheeltrack_checks.cs').read_text()
    code="""var bump = actor.WallContactSequence;
                var from = BotPoint.At(actor);
                actor.Move(1d/60,world);
                if(actor.WallContactSequence!=bump){
                    var nearest=world.Blocks.Select((b,i)=>new{
                        id=i,b.X,b.Z,b.W,b.D,
                        gap=double.Hypot(Math.Max(0,Math.Abs(actor.X-b.X)-b.W/2),Math.Max(0,Math.Abs(actor.Z-b.Z)-b.D/2))-Arena.PlayerRadius
                    }).OrderBy(b=>b.gap).First();
                    touches.Add(new{tick=ticks,from,at=BotPoint.At(actor),route.Cursor,nearest});
                }"""
    text=text.replace('catalog.Worlds)','catalog.Worlds.Where(w=>w.Key=="cape-town"))')
    text=text.replace('var route = new BotRoute();','if(name!="sailmakers-loft" && name!="harbour-sail-repair-loft")continue; var touches=new List<object>(); var route=new BotRoute();')
    text=text.replace('actor.Move(1d/60,world);',code).replace('seen,back,sha256','seen,back,sha256,touches').replace('!=2368','!=32')
    text=text.replace('new {assembly,visits,times}','new {assembly,visits}')
    (project/'wheeltrack_checks.cs').write_text(text)
    run('dotnet','build',project/'Nav.csproj','-c','Release','--artifacts-path',project/'obj','-o',project/'bin',f'-p:GameDir={pub}','-v:q')
    run('dotnet',project/'bin/BotNavigationChecks.dll',pub,WORK/(phase+'-east.json'))

FILES=['local','rays','return','east','before-props','after-props']

def summary(data):
    local,rays,travel,visit,old,new=(data[k] for k in FILES)
    walks=local['walk']
    check(len(walks)==8 and len(travel['doorReturns'])==32 and len(travel['trips'])==4,'team circuit coverage')
    check(len({(w['team'],w['crouch'],w['from']) for w in walks})==8,'unique walk keys')
    check(len(travel['protections'])==2 and sum(sum(m['lines'])+sum(m['pulses'])
            for p in travel['protections'] for m in p['matrices'])==0,'seats protected')
    check([len(b['turns']) for b in travel['bots']]==[35,35] and
          all(len(b['doors'])==7 for b in travel['doorReturns']),'city routes')
    for w in walks:
        check(w['error']<=.002 and w['minGap']>=-1e-9,'return to spawn')
        contacts=[s['id'] for s in w['stops'] if s['contacts']]
        check(contacts==([] if w['crouch'] else ['bench']),'known close touch only')
    legs=[x for v in local['bots'] for x in v['legs']]
    check(len(legs)==512 and all(x['walls']==0 and x['attempts']==1 for x in legs),'bot patrol')
    check(len(visit['visits'])==32 and all(v['plans']==1 for v in visit['visits']),'independent visitor')
    touches=[c for v in visit['visits'] for c in v['touches']]
    for v in visit['visits']:
        row=v['touches']
        east=v['target']=='sailmakers-loft'
        second=east and not(v['team']=='cyan' and v['slot'] in (0,5,6))
        check(v['contacts']==len(row) and [t['nearest']['id']for t in row]==
              ([20,21] if second else [20] if east else []),'contacts by seat')
        if second:check(row[1]['tick']-row[0]['tick']==126,'time between contacts')
    check(all(abs(c['nearest']['gap'])<1e-8 for c in touches),'contact face')
    which=[c['nearest']['id'] for c in touches]
    check(len(which)==29 and which.count(20)==16 and which.count(21)==13,'eastern touches')
    check(old['meshes']==new['meshes'][:1] and len(new['meshes'])==2,'original fabric')
    check(len(new['cameras'])==40 and old['patch']==new['patch'],'close-ups')
    mark='quay-sailmakers'
    for a,b in zip(old['cameras'],new['cameras'],strict=True):
        check(min(b['seen'],key=lambda k:b['seen'][k]['t'])==mark,'new thread at patch')
        check(a['start']==b['start'] and a['seen']=={k:v for k,v in b['seen'].items() if k!=mark},'patch pose')
    clear,empty,live,damage,marked=0,0,0,0,0
    for r,a,b in zip(rays['rays'],old['lines'],new['lines'],strict=True):
        check(a=={k:v for k,v in b.items() if k!=mark} and bool(a)==bool(b),'unaffected triangle test')
        check(r['visible']==(r['hit'] is None),'sight and pulse')
        clear+=r['visible']
        if r['visible']:check(not b,'open segment')
        empty+=not r['visible'] and not b
        if r['roomTest']:
            live+=1
            damage+=bool(r['recipient'])
            check(r['visible']==bool(r['recipient']),'room damage')
        marked+=mark in b
    check((clear,live,damage,marked,empty)==(112,72,24,8,1022),'shot coverage')
    return dict(frames=sum(len(w['samples']) for w in walks),walks=len(walks),legs=len(legs),doors=sum(len(r['doors']) for r in travel['doorReturns']),
                longPatrols=[len(b['turns']) for b in travel['bots']],eastSouth=which.count(20),eastNorth=which.count(21),
                lines=len(rays['rays']),clear=clear,emptyBlocked=empty,roomShots=live,damage=damage,alreadyBlockedOnMark=marked,
                patchViews=len(new['cameras']))

def seal(dest):
    dest.mkdir(parents=True,exist_ok=True)
    builds={}
    data={}
    for phase,version in [('before','Northreed'),('after','Sailcloth')]:
        raw={k:read(WORK/f'{phase}-{k}.json') for k in ('local','return','east','rays','props')}
        rev=raw['local'].pop('mapRevision')
        server=raw['local'].pop('server')
        check(raw['return'].pop('revision')==rev and raw['east'].pop('assembly')==raw['return'].pop('serverSha256')==server,'published assembly')
        raw[phase+'-props']=raw.pop('props')
        for key,blob in raw.items():
            if key in data:check(blob==data[key],key+' parity')
            data[key]=blob
        builds[version]=dict(revision=rev,server=server)
    report=dict(builds=builds,measurements=summary(data),sha256={k:receipt(d) for k,d in data.items()})
    for key,blob in data.items():pack(dest/(key+'.json.gz'),blob)
    save(dest/'comparison.json',report)
    verify(dest)

def verify(dest):
    report=read(dest/'comparison.json')
    data={k:gz(dest/(k+'.json.gz')) for k in FILES}
    check({k:receipt(v) for k,v in data.items()}==report['sha256'],'receipt')
    check(summary(data)==report['measurements'],'recount')
    print(report['measurements'])

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op in ('before','after'):
        native(arg,op)
        props(arg,op)
        east(arg,op)
    elif op=='seal':seal(arg)
    elif op=='verify':verify(arg)
    else:raise ValueError(op)
