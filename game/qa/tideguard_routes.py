"""Native and mesh replay, retaining the original Sailcloth paths and shot schedule."""
import json, subprocess, sys
from collections import Counter
from pathlib import Path
import sailcloth_routes as sail
from fanlight_routes import QA,ARCH,check,save,gz,pack,receipt,read,run,file_hash

WORK=QA.parents[1]/'.local-check/tideguard-routes'
BASE=ARCH/'sailcloth/routes'
sail.WORK=WORK
FIELDS=('local','rays','return','east')

def native(pub,phase):
    sail.native(pub,phase)
    sail.east(pub,phase)
    data={}
    for key in FIELDS:
        data[key]=read(WORK/f'{phase}-{key}.json')
    rev=data['local'].pop('mapRevision')
    srv=data['local'].pop('server')
    check(rev==data['return'].pop('revision') and srv==data['return'].pop('serverSha256')==data['east'].pop('assembly'),'publication')
    check(all(v==gz(BASE/(k+'.json.gz')) for k,v in data.items()),'native fixture regression')
    stamp=dict(revision=rev,server=srv)
    if phase=='before':check(stamp==read(BASE/'comparison.json')['builds']['Sailcloth'],'baseline')
    save(WORK/f'{phase}-build.json',dict(stamp=stamp,receipts={k:receipt(v)for k,v in data.items()}))
    print(phase,stamp,'native parity')

GUARD='quay-tide-guards'
GAUGE='quay-tide-gauge'

def props(pub,phase,extra=True):
    lib=(QA/'CeruleanArrivals/lantern.mjs').read_text(encoding='utf8')
    src=lib[:lib.index('const folder=')].replace('lisbon','cape-town')
    loft=(QA/'sailcloth_routes.mjs').read_text(encoding='utf8')
    src+=loft[:loft.index('console.log(')].replace('"quay-sailmakers"]','"quay-sailmakers","'+GUARD+'","'+GAUGE+'"]')
    probe=WORK/'guards.mjs'
    probe.write_text(src+(QA/'tideguard_routes.mjs').read_text(encoding='utf8'),encoding='utf8')
    raw=phase if phase in ('before','after') else 'before'
    args=[WORK/(raw+'-local.json'),WORK/(raw+'-rays.json')]
    if extra:args.append(WORK/(raw+'-fine.json'))
    result=json.loads(subprocess.check_output(['node',probe,pub,*args]))
    save(WORK/(phase+'-props.json'),result)
    return result

def inspect(pub):
    r=props(pub,'pilot',False)
    rows=gz(BASE/'rays.json.gz')['rays']
    print(r['guard'])
    for i in (71,72,73,74,75,76,79,64,None):
        focus=[k for k,v in enumerate(rows) if (v['visible'] if i is None else i in v['faces'])]
        issues=[(k,rows[k]['name']) for k in focus if bool(r['lines'][k])==(i is None)]
        print(i,len(focus),'problems',len(issues),issues[:9])

def fine(pub,phase):
    # Extra millimetre edge probes plus live accepted shots from all paired models.
    root=WORK/phase
    raw=(QA/'sailcloth_routes.cs').read_text(encoding='utf8')
    intro=raw[:raw.index('var walk=')]+raw[raw.index('var opts='):raw.index('(BotPoint p,')]
    trial=raw[raw.index('var rays='):raw.index('Trace("machine"')]
    trial=trial.replace('var rays=', 'string cModel="fitter",aModel="fitter";var rays=')
    trial=trial.replace('_=>"fitter"', 'key=>key=="c1"?cModel:aModel')
    trial=trial.replace('Check(Arena.TryTargetDistance','y=room[shooter].TorsoY;h=room[target].TorsoY;Check(Arena.TryTargetDistance')
    trial=trial.replace('roomTest,recipient','roomTest,cModel,aModel,recipient')
    (root/'Fine.cs').write_text(intro+trial+(QA/'tideguard_routes.cs').read_text(encoding='utf8'))
    target=root/'Fine.csproj'
    target.write_text((root/'Nav.csproj').read_text().replace((QA/'sailcloth_routes.cs').as_posix(),'Fine.cs'))
    run('dotnet','build',target,'-c','Release','--artifacts-path',root/'fobj','-o',root/'fbin',f'-p:GameDir={pub}','-v:q')
    run('dotnet',root/'fbin/BotNavigationChecks.dll',pub,WORK/(phase+'-fine.json'))

def audit_signed(data):
    r=gz(BASE/'rays.json.gz')['rays']
    old=gz(BASE/'after-props.json.gz')
    check(data['original']==old['meshes'][0]['sha256'] and len(data['changes'])==16 and
          all(p['xyz'][2]==-24 for p in data['changes']) and
          data['meshes'][1]==old['meshes'][1] and data['patch']==old['patch'] and
          data['cameras']==old['cameras'],'original path and cloth retained')
    check(not data['guard']['packedDifferences'] and
          all(v['vertices']==0 for v in data['guard']['outside']),'guard bounds')
    def keep(d):return {k:v for k,v in d.items() if k not in (GUARD,GAUGE)}
    count={}
    for v,a,b in zip(r,old['lines'],data['lines'],strict=True):
        check(a==keep(b),'old intersections')
        check(v['visible']!=bool(b),'shot / mesh mismatch '+v['name'])
        if v['roomTest']:check(bool(v['recipient'])==v['visible'],'real damage')
        if not b:continue
        wall=str(min(v['faces']))
        q=count.setdefault(wall,dict(stopped=0,filled=0,real=0,realFilled=0))
        q['stopped']+=1
        q['filled']+=not bool(a)
        q['real']+=v['roomTest']
        q['realFilled']+=v['roomTest'] and not a
    covered=sum(v['filled'] for v in count.values())
    check((covered,count['71']['filled'],count['79']['filled'],count['64']['filled'])==(1022,128,296,2),'coverage')
    return dict(total=len(r),newlyMarked=covered,clear=sum(v['visible']for v in r),byFirstIndex=count)

def edge(quad,r):
    # Use the actual end face, independently of the ray/triangle test.
    xs=sorted({p[0]for p in quad})
    ys=sorted({p[1]for p in quad})
    check(len(xs)==len(ys)==2 and {tuple(p)for p in quad}=={(x,y,-18)for x in xs for y in ys},'end cap')
    a,b=r['start'],r['end']
    check(a[2]==b[2]==-18,'coplanar')
    x=sum(xs)/2
    t=(x-a[0])/(b[0]-a[0])
    y=a[1]+t*(b[1]-a[1])
    check(0<t<1 and ys[0]<y<ys[1],'in face')
    return dict(x=x,y=y,margin=min(y-ys[0],ys[1]-y))

def intervals(rows,flags,quad):
    tracks={'west':[], 'east':[], 'market':[]}
    cases=[]
    for i,(r,m) in enumerate(zip(rows,flags,strict=True)):
        check(r['visible']==(r['hit'] is None),'fine sight disagreement')
        if (r['roomTest'] or r['name']=='west:6000' or
            r['name'] in ('west:-50','west:-1','east:-50','east:-1',
                          'market:1195','market:1196','market:1197','market:1198')):
            case=dict(i=i,shot=r,mask=m)
            if r['name']=='west:6000':case['inside']=edge(quad,r)
            cases.append(case)
        if r['roomTest']:continue
        name,mm=r['name'].split(':')
        runs=tracks[name]
        key=[name,r['faces'],m]
        if not runs or runs[-1]['key']!=key:
            runs.append(dict(key=key,first=mm,last=mm,n=0))
        runs[-1]['n']+=1
        runs[-1]['last']=mm
    return dict(runs=sum(tracks.values(),[]),cases=cases)

def recount(detail,new):
    runs=detail['runs']
    cases=detail['cases']
    for run in runs:
        name,faces,mask=run['key']
        count=4 if name=='west' and run['first']=='6000' else 8
        check(run['n']==count*(int(run['last'])-int(run['first'])+1),'paired stances')
        expected=0 if not faces else 2 if name=='west' and run['first']=='6000' else 3
        check(mask==expected,'unexpected fine rail '+str(run))
    check(sum(r['n']for r in runs)==122824 and
          sum(r['n']for r in runs if not r['key'][1])==2368,'fine lines')
    ends=[c for c in cases if 'inside' in c]
    check(len(ends)==8 and all(edge(new['guard']['westEnds'][0],v['shot'])==v['inside'] for v in ends),'end')
    tests=[c for c in cases if c['shot']['roomTest']]
    view={v['i']:v['result'] for v in new['other']}
    old={v['i']:v['result'] for v in detail['prior']}
    check({k:v for k,v in old.items() if k>=122824}=={k:{m:c for m,c in row.items() if m not in (GAUGE,GUARD)}
          for k,row in view.items()},'margin geometry')
    check(not any(k<122824 for k in view),'extra guard crossed an open line')
    check(len(new['mixed'])==9 and all(v==200 for v in detail['mixed'].values()) and
          all(v==0 for v in new['mixed'].values()),'model height sweep')
    check(len(tests)==216 and all(not c['shot']['recipient'] and c['shot']['faces'] and view[c['i']] for c in tests),'all models')
    prior=Counter((i%16,r['cape-quay-sail-loft']['face'])for i,r in old.items() if i<122824)
    check(prior=={(3,56):50,(7,57):50,(11,129):50,(15,128):50} and
          all(i<800 for i in old if i<122824),'known bottom overhang')
    return dict(grid=122824,open=2368,stops=120456,strictDouble=120448,packed=120456,
                coplanar=8,minimumEndMargin=min(c['inside']['margin'] for c in ends),roomShots=len(tests),
                priorOnOpen=len(old)-len(tests),finalOnOpen=len(view)-len(tests),
                newRoomIntersections=sum(bool(c['mask'])for c in tests))

def seal(dest):
    old=read(WORK/'before-props.json')
    new=read(WORK/'after-props.json')
    check(all(old[k]==v for k,v in gz(BASE/'after-props.json.gz').items()),'Sailcloth geometry replay')
    check(not any(old['added']),'baseline new rails absent')
    stamps=[read(WORK/(p+'-build.json')) for p in ('before','after')]
    check(stamps[0]['receipts']==stamps[1]['receipts'],'native equality')
    before=file_hash(WORK/'before-fine.json')
    check(before==file_hash(WORK/'after-fine.json'),'fine native equality')
    data=intervals(read(WORK/'after-fine.json'),new.pop('added'),new['guard']['westEnds'][0])
    data['prior']=old['other']
    data['mixed']=old['mixed']
    report=dict(builds=dict(Sailcloth=stamps[0]['stamp'],Tideguard=stamps[1]['stamp']),
                native=stamps[0]['receipts'],fullFineSha=before,geometrySha=receipt(new),extraSha=receipt(data),
                original=audit_signed(new),fine=recount(data,new))
    dest.mkdir(parents=True,exist_ok=True)
    pack(dest/'geometry.json.gz',new)
    pack(dest/'extra.json.gz',data)
    save(dest/'comparison.json',report)
    verify(dest)

def verify(dest):
    summary=read(dest/'comparison.json')
    new=gz(dest/'geometry.json.gz')
    extra=gz(dest/'extra.json.gz')
    check(summary['native']=={k:receipt(gz(BASE/(k+'.json.gz'))) for k in FIELDS},'native controls')
    check(summary['geometrySha']==receipt(new) and summary['extraSha']==receipt(extra),'signed data')
    check(summary['original']==audit_signed(new) and summary['fine']==recount(extra,new),'recount')
    print(summary['original'],summary['fine'])

if __name__=='__main__':
    phase=sys.argv[1]
    path=Path(sys.argv[2]).resolve()
    if phase in ('before','after'):
        native(path,phase)
        fine(path,phase)
        props(path,phase)
    elif phase=='inspect':inspect(path)
    elif phase=='seal':seal(path)
    elif phase=='verify':verify(path)
    else:raise ValueError(phase)
