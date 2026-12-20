"""Compare Coalclay's two published ends, including real Classic bots and team pings."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sunplume_routes as old

HERE=Path(__file__).resolve().parent
REF=HERE.parent/'verification/arda-worlds/sunplume/routes'
PAIRED=('triangles','nose')
SHARED=('probes','van','rooms','fan')
check=old.check


def play(phase,game,work):
    dest=work/phase
    dest.mkdir(parents=True,exist_ok=True)
    for project in ('sunplume_routes','clasp_nav'):
        build=work/(phase+'-'+project)
        args=['dotnet','build',HERE/(project+'.csproj'),'-c','Release','--artifacts-path',build/'obj',
              '-o',build/'bin','-p:GameDir='+str(game),'-v:q']
        subprocess.run(args,check=True)
        subprocess.run(['dotnet',build/'bin/BotNavigationChecks.dll',game,dest],check=True)
        # Both publications contain the Sunplume signs. The old checker calls that state "after".
        subprocess.run(['node',HERE/(project+'.mjs'),game,dest,*(['after'] if project=='sunplume_routes' else [])],check=True)


def digest(body):
    return hashlib.sha256(body).hexdigest()


def read(dest,stem):
    return gzip.decompress((dest/(stem+'.json.gz')).read_bytes())


def geometry(paired,original,van,fan):
    old_lines=json.loads(paired['triangles'])
    new_lines=json.loads(paired['nose'])
    result={}
    for name,poses,marks in [('sunplume',original,old_lines['shots']),('additional',van,new_lines['van'])]:
        check(len(poses)==len(marks),name)
        missing=[]
        hits=0
        for i,(p,m) in enumerate(zip(poses,marks)):
            check(p['clear']==m['clear']==p['visible']==bool(p['victim']),name+' room')
            if p['clear']:
                check(not m['current'] and p['victim']==p['to'],name+' obstructed')
                hits+=1
            elif not m['current']:
                missing.append(i)
            elif name=='additional':
                check(m['current'][0]=='frontline-salvage','unexpected obstacle')
        result[name]={'shots':len(marks),'successful':hits,'stopped':len(marks)-hits,'missingIndices':missing}
    check(old_lines['bounds']==[1.29,2.33] and sum(g['clear'] for g in old_lines['fan'])==936,'Gate tangents')
    check(len(fan)==len(new_lines['hits'])==21600,'Grid size')
    ends={k:dict(segments=0,blocked=0,open=0,missing=0) for k in ['nose','rear']}
    for vector,hit in zip(fan,new_lines['hits']):
        side=ends['rear' if vector[10]==1 else 'nose']
        side['segments']+=1
        check((vector[6]>0)==(vector[9]>0),'Offset and native contact disagree')
        if vector[6]>0:
            side['blocked']+=1
            if hit:
                check(hit[0]=='frontline-salvage','Wrong surface')
            else:
                side['missing']+=1
        else:
            check(not hit,'Open sample touched a triangle')
            side['open']+=1
    result['fan']=ends
    return result


def inspect(identities,raw,paired):
    before,after=identities
    ref={s:read(REF,s.removesuffix('.json')) for s in old.FILES}
    base=old.receipt(ref)
    base['triangles']=digest(paired[0]['triangles'])
    check(base==json.loads((REF/'comparison.json').read_bytes())['after'],'Historical baseline')
    check(ref['probes.json']==raw['probes'],'Legacy probes')
    historic=old.inspect(ref,read(REF,'before-triangles'),paired[0]['triangles'])
    for identity in identities:
        check(identity['shots']==132 and identity['segments']==21600,'Missing probes')
    check(all(base[k]==before[k] for k in ['serverSha256','mapRevision']),'Unexpected starting publication')
    check(before['mapRevision']!=after['mapRevision'],'Unchanged map revision')
    original=json.loads(ref['grazing.json'])+json.loads(raw['probes'])['shots']
    van=json.loads(raw['van'])
    fan=json.loads(raw['fan'])
    a,b=[geometry(p,original,van,fan) for p in paired]
    check(a['sunplume']['missingIndices']==[50,51] and not b['sunplume']['missingIndices'],'Legacy van contact')
    check(a['additional']['successful']==36 and len(a['additional']['missingIndices'])==30 and
          not b['additional']['missingIndices'],'Extra contacts')
    for end,missing in [('nose',4292),('rear',2696)]:
        check(a['fan'][end]['missing']==missing and not b['fan'][end]['missing'],end)
    rooms=json.loads(raw['rooms'])
    regular=rooms[:5]
    check(len(rooms)==9 and [r['size'] for r in regular]==[1,2,3,5,8],'Classic room matrix')
    for r in regular:
        check(r['count']==1800 and not r['ping'] and not r['bumps'] and len(r['stats'])==2*r['size']-1 and
              all(p['range']>1 and p['minMargin']>10 for p in r['stats']),'Ordinary room')
    motion=[]
    for r in rooms[5:]:
        west=next(f['tick'] for f in r['log'] if f['tick']>=300 and f['x'] < -24.7)
        east=next(f['tick'] for f in r['log'] if f['tick']>=480 and f['x'] > -20.1)
        motion.append(dict(fromSouth=r['fromSouth'],z=r['z'],bumps=r['bumps'],west=west,east=east,
                           minMargin=r['stats'][0]['minMargin']))
    check([len(q['bumps']) for q in motion]==[0,0,1,0] and motion[2]['bumps'][0]['tick']==311,'Team ping')
    fields=['ticks','sideBySideDoors','coldShutters','archivedBotLegs','waypointBots','tangentProbes']
    return dict(unaltered={n:historic[n] for n in fields},before=a,after=b,botPings=motion,
                unpromptedClosestMargin=min(p['minMargin'] for r in regular for p in r['stats']))


def report(identities,raw,paired):
    summary=inspect(identities,raw,paired)
    raw0={s:read(REF,s.removesuffix('.json')) for s in old.FILES}
    replacement={'before':identities[1],'after':identities[0]}
    raw1=old.baseline_bytes(raw0,replacement)
    return dict(builds=identities,legacy=[old.receipt(a) for a in (raw0,raw1)],
                shared={s:digest(d) for s,d in raw.items()},
                geometry=[{s:digest(d) for s,d in version.items()} for version in paired],summary=summary)


def seal(work,dest):
    versions=[work/p for p in ('before','after')]
    identities=[json.loads((v/'identity.json').read_bytes()) for v in versions]
    raw,repeat=[{s:(v/(s+'.json')).read_bytes() for s in SHARED} for v in versions]
    check(raw==repeat,'Room damage, motion or tracking mismatch')
    paired=[{s:(v/(s+'.json')).read_bytes() for s in PAIRED} for v in versions]
    result=report(identities,raw,paired)
    check([old.receipt(old.phase_files(v)) for v in versions]==result['legacy'],'Changed native route')
    dest.mkdir(parents=True,exist_ok=True)
    def write(s,d):
        (dest/(s+'.json.gz')).write_bytes(gzip.compress(d,mtime=0))
    for s,d in raw.items():
        write(s,d)
    for phase,records in zip(('before','after'),paired):
        for s,d in records.items():
            write(phase+'-'+s,d)
    (dest/'comparison.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    verify(dest)


def verify(dest):
    expected=json.loads((dest/'comparison.json').read_bytes())
    raw={s:read(dest,s) for s in SHARED}
    paired=[{s:read(dest,phase+'-'+s) for s in PAIRED} for phase in ('before','after')]
    check(expected==report(expected['builds'],raw,paired),'Ledger mismatch')
    print('Verified 88 original + 132 new room shots, 21,600 grid segments, 9 rooms and both route ledgers.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='cmd',required=True)
    for name in ('before','after'):
        cmd=sub.add_parser(name)
        cmd.add_argument('game',type=Path)
        cmd.add_argument('work',type=Path)
    cmd=sub.add_parser('seal')
    cmd.add_argument('work',type=Path)
    cmd.add_argument('dest',type=Path)
    sub.add_parser('verify').add_argument('dest',type=Path)
    a=parser.parse_args()
    if a.cmd=='verify':
        verify(a.dest)
    elif a.cmd=='seal':
        seal(a.work,a.dest)
    else:
        play(a.cmd,a.game.resolve(),a.work.resolve())
