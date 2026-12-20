"""Trace Coil doorways in a 16-seat room. Compare the same posed actors by mesh part."""
from pathlib import Path
from sys import argv
from collections import Counter
import gzip
import json
import subprocess
from brassline_edges import QA, ARCHIVE, COIL, capture, read, write, sha, sync_playwright
from goldfold_checks_local import PAIRS
from shutterfin_checks_side import PROBES


def fixtures():
    shots=read(ARCHIVE/'shutterfin/checks/regression.json')['coil']['sideShots']['wayfinder']
    sites={}
    for k,(a,b) in (PAIRS|PROBES).items():
        for team,origin,goal in [('amber',a,b),('cyan',b,a)]:
            name=f'{k}/{team}'
            indices=[]
            if name=='lane/0/amber':
                indices=[107,107]  # second entry selects the walking angle
            if name=='return/0/cyan':
                indices=[16,103,100,101,102,104,105,106,108]
            if k.startswith('gap/'):
                hits=[i for i,v in enumerate(shots[f'wayfinder/{k}/{team[0]}/SS']) if v=='*']
                if hits:indices=sorted({hits[0],hits[len(hits)//2],hits[-1]})
            sites[name]=dict(world=COIL,team=team,observer=origin,target=goal,
                             indices=indices,sample=True,walk=name in ('lane/0/amber','return/0/cyan'))
    return sites


def native(pkg,work):
    work.mkdir(exist_ok=True,parents=True)
    write(work/'fixtures.json',fixtures())
    # Reuse the published-room checker. Enable both stances for moving controls.
    source=(QA/'brassline_edges.cs').read_text(encoding='utf-8-sig')
    guard='stance == "SS" && test.Walk'
    assert source.count(guard)==1
    (work/'room.cs').write_text(source.replace(guard,'test.Walk'),encoding='utf-8')
    project=(QA/'brassline_edges.csproj').read_text(encoding='utf-8-sig')
    project=project.replace('brassline_edges.cs','room.cs').replace('BotNavigationChecks/RoomDamageReplay.cs',
                           '$(Sources)/BotNavigationChecks/RoomDamageReplay.cs')
    (work/'door.csproj').write_text(project,encoding='utf-8')
    subprocess.run(['dotnet','build',str(work/'door.csproj'),f'-p:Sources={QA}',f'-p:Publication={pkg}',
                    '-c','Release','--artifacts-path',str(work/'obj'),'-o',str(work/'bin'),'-v:q'],check=True)
    subprocess.run(['dotnet',str(work/'bin/BotNavigationChecks.dll'),str(pkg),str(work/'fixtures.json'),
                    str(work/'room.json')],check=True)


def select(data):
    rows={}
    for k,r in data['rows'].items():
        site,i,team,stance,tick,heading=k.split('/')
        if (site in ('counter','gap') or r['recipient'] or tick!='0' or
            k.startswith(('lane/0/amber/','return/0/cyan/'))):
            rows[k]=r
    return rows


def measure(work,url):
    data=read(work/'room.json')
    rows=select(data)
    # Brassline's camera harness dispatches keys beginning with counter/ to Coil.
    # Keep the original tokens separately so no two sites share a key.
    names={f"counter/{i}/"+key.split('/',2)[2]:key for i,key in enumerate(rows)}
    data['rows']={k:rows[v] for k,v in names.items()}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for part in ('full','body','gear'):
            sample=capture(browser,data,url,COIL,part)
            assert sample.keys()==names.keys()
            write(work/f'{part}.json',{names[k]:v for k,v in sample.items()})
            print(part,len(sample),flush=True)



def seal(root,before,files):
    reference=read(ARCHIVE/'shutterfin/checks/regression.json')['coil']
    baseline=read(root/'before-door/room.json')
    candidate=read(root/'after-door/room.json')
    for phase,room in [('before',baseline),('after',candidate)]:
        assert room['server']==files[phase]['serverSha256']
    assert {k:v for k,v in baseline.items() if k!='server'}=={k:v for k,v in candidate.items() if k!='server'}
    assert baseline['radius']==.45
    assert sum(map(len,baseline['sweeps'].values()))==102896
    parts={p:read(root/f'before-door/{p}.json') for p in ('full','body','gear')}
    rows=select(baseline)
    assert all(v.keys()==rows.keys() for v in parts.values())
    blocks=read(before/'wwwroot/assets/maps/tokyo.json')['blocks']
    traces={}
    stats={}
    priorTrim=Counter()
    examples={}
    for k,r in rows.items():
        site,i,team,stance,tick,heading=k.split('/')
        actual=r['recipient']==r['target']
        if tick!='0':
            assert r['walking']
            group='stepCentre' if heading=='8' else 'stepOffset'
        elif heading=='8' and actual:
            group='direct'
        elif k.startswith(('lane/0/amber/','return/0/cyan/')):
            if heading=='8':group='doorCentre'
            elif site=='lane' and stance[1]=='S':group='standingLane'
            else:group='doorOffset'
        elif heading!='8':
            group='gapOffset'
        else:
            group=site
        visible={p:t[k]['visible'] for p,t in parts.items()}
        full=parts['full'][k]
        first=full['shotMesh']
        beforeEntry=bool(first and first['d']<r['entry'])
        statsRow=stats.setdefault(group,Counter())
        statsRow.update(tests=1,hit=int(actual),visibleBoth=int(all(visible['full'])),
            bodyBoth=int(all(visible['body'])),gearBoth=int(all(visible['gear'])),
            bodyOnRay=int(parts['body'][k]['body'] is not None),weaponOnRay=int(parts['gear'][k]['body'] is not None),
            staticBeforeEntry=int(beforeEntry),outsidePose=int(full['min']>0 or full['max']<0),
            invisibleHit=int(actual and not any(visible['full'])))
        if group=='direct':
            assert all(visible['full'])
        if group=='gapOffset':
            if beforeEntry: priorTrim[first['id']+'/'+first['material']]+=1
            assert actual
            original=reference['retargeted']['samples'][f'gap/{i}/{team}/{stance}/{heading}'][1]
            assert visible['full']==[original[0],original[3]],k
        if group=='counter':
            original=reference['comparison']['poses'][f'counter/{i}/{team}/{stance}']
            assert visible['full']==original['after'] and not actual,k
        if group=='counter' and any(visible['full']) or group in ('doorCentre','doorOffset','standingLane','stepCentre','stepOffset'):
            block=r['index']
            examples[k]=dict(hit=actual,firstBlock=block,
                name=blocks[block]['id'] if block is not None else None,
                firstDistance=r['first']['distance'] if r['first'] else None,
                radiusEntry=r['entry'],lateral=r['side'],staticBeforeEntry=beforeEntry,**visible)
        traces[k]=dict(group=group,native=r,**{p:t[k] for p,t in parts.items()})
    assert stats['direct']['tests']==400 and stats['gapOffset']['tests']==108
    assert stats['counter']['visibleBoth']==5
    assert stats['doorOffset']['hit']==stats['doorOffset']['outsidePose']==38
    assert not stats['doorOffset']['staticBeforeEntry']
    assert stats['direct']['bodyBoth']==400 and stats['gapOffset']['bodyBoth']==108
    assert stats['counter']['bodyBoth']==5 and stats['counter']['gearBoth']==0
    assert stats['stepCentre']['tests']==stats['stepOffset']['tests']==48
    destination=root/'verified'
    destination.mkdir(exist_ok=True)
    archive=destination/'coil.json.gz'
    evidence=dict(radius=baseline['radius'],offsets=baseline['offsets'],fixtures=fixtures(),sweeps=baseline['sweeps'],traces=traces)
    archive.write_bytes(gzip.compress(json.dumps(evidence,separators=(',',':')).encode(),mtime=0))
    return dict(revision=baseline['maps'][COIL],shots=sum(map(len,baseline['sweeps'].values())),
        nativeParity=True,roomRows=len(baseline['rows']),views=len(rows),traceSha256=sha(archive),
        groups=stats,gapTrim=priorTrim,examples=examples)


if __name__=='__main__':
    work=Path(argv[2]).resolve()
    if argv[1]=='native':
        native(Path(argv[3]).resolve(),work)
    elif argv[1]=='render':
        measure(work,argv[3])
