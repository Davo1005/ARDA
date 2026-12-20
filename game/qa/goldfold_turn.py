"""Observe the inherited north-jamb retry alongside unmodified production steering."""
import gzip
import json
from pathlib import Path
import sys
from goldspoke_nav import QA, read, save, require, run, fingerprint
from kilnmark_routes import native as kiln

ROOT=QA.parents[1]
WORK=ROOT/'.local-check/goldfold-nav'
REFERENCE=ROOT/'game/verification/arda-worlds/kilnmark/routes'
PHASES=('before','after')


def inject(source,old,new):
    require(source.count(old)==1,'QA observer anchor '+old)
    return source.replace(old,new)


def capture(phase,game):
    dest=WORK/phase/'corner'
    dest.mkdir(parents=True,exist_ok=True)
    project=(QA/'fifthnote_routes.csproj').read_text()
    project=project.replace('fifthnote_routes.cs','goldfold_turn.cs').replace('<Compile Include="',
        '<Compile Include="'+QA.as_posix()+'/')
    # The two scratch hooks collect input before the handoff and exact movement after.
    # The legacy Trip, StudioTurn and walker run unchanged in the same process.
    files=QA/'BotNavigationChecks'
    walker=(files/'CoalclayReturn.cs').read_text(encoding='utf8')
    tick='            Ticks++;'
    walker=inject(walker,tick,tick+' Goldfold.Step(body,from,stop,left);')
    (dest/'Walker.cs').write_text(walker,encoding='utf8')
    project=project.replace((files/'CoalclayReturn.cs').as_posix(),'Walker.cs')
    glaze=(files/'GlazeReturn.cs').read_text(encoding='utf8')
    start='var walker = new PublishedRouteWalker(world,mesh,player,crouch);'
    glaze=inject(glaze,start,start+' if(traceJamb)Goldfold.Arm();')
    trace='if (traceJamb) return StudioTurn'
    glaze=inject(glaze,trace,'if(traceJamb)Goldfold.Run(world,mesh,player,team,crouch); '+trace)
    (dest/'Glaze.cs').write_text(glaze,encoding='utf8')
    project=project.replace('</ItemGroup>','<Compile Include="Glaze.cs"/></ItemGroup>')
    (dest/'turn.csproj').write_text(project)
    run('dotnet','build',dest/'turn.csproj','-c','Release','--artifacts-path',dest/'obj',
        '-o',dest/'bin','-p:GameDir='+str(game),'-v:q')
    run('dotnet',dest/'bin/BotNavigationChecks.dll',game,dest)
    kiln(dest/'guide',game)


def original(name):
    return json.loads(gzip.decompress((REFERENCE/(name+'.json.gz')).read_bytes()))


def compare(runs):
    baseline=original('return')
    stations=original('workshop')
    legs=[leg for b in stations['bots']for leg in b['legs']]
    patrols=[turn for b in baseline['bots']for turn in b['turns']]
    require(len(legs)==416 and not any(l['contacts']for l in legs) and len(patrols)==36,'preserved circuits')
    require(len(runs)==36,'trial count')
    production=[]
    forced=[]
    scripted=[]
    proactive=[]
    for t in baseline['studioTurns']:
        subset=[r for r in runs if r['team']==t['team'] and r['crouchPrefix']==t['crouch']]
        low=t['crouch']
        require(len(subset)==(11 if low else 7),'test matrix')
        for r in subset:
            if not r['reverse']:
                require(r['origin']==t['start'] and r['goal']==t['goal'],'exact prefix')
            else:
                prev=next(x for x in subset if x['policy']==r['policy'] and x['rate']==r['rate'] and not x['reverse'])
                require(r['origin']==prev['end'] and r['goal']==t['start'],'continuous return')
            require(r['error']<(.0021 if r['policy'] in ('script','split') else .5),'missed target')
            first=r['first']
            require(not r['contacts'] if first is None else first['sequence']==1,'first touch')
            require(sum(bool(f['contact'])for f in r['frames'])==r['contactTicks'],'contact count')
            record={k:r[k] for k in ('team','crouchPrefix','rate','reverse','tick','error','contacts','contactTicks','nearest')}
            record.update(firstTick=first and first['tick'],planRecords=len(r['plans']))
            if r['policy']=='steer':
                require(not r['crouched'] and r['contacts']==0 and len(r['plans'])==1,'shipped steering')
                production.append(record)
            elif r['policy']=='forced':
                require(low and r['crouched'] and r['contacts']==(2 if r['reverse'] else 4)
                        and len(r['plans'])==r['contacts']+1,'forced stance')
                forced.append(record)
            elif r['policy']=='split':
                split=r['twoStep']
                require(not split['direct'] and not r['contacts'] and not r['plans'] and r['nearest']>.0048,
                        'split control')
                proactive.append(record)
            else:
                require(r['policy']=='script' and r['rate']==60 and r['crouched']==low,'walker')
                require(len(r['plans'])==int(low and not r['reverse']),'scripted replans')
                if r['reverse']:
                    require(r['contacts']==0,'scripted return')
                else:
                    require(r['contacts']==1 and first['tick']==(508 if low else 257) and
                            first['to']['x']==t['west'] and first['to']['z']<t['north'],'scripted contact')
                    if low:
                        last=t['nodes'][-1]
                        control=t['clearanceControl']
                        require(last['blocked'] and last['end']==r['plans'][0]['at'] and len(t['retry'])==6 and
                                not control['singleSegmentVerified'] and control['margin']>.0059 and
                                control['hallError']<.002,'archive retry')
                scripted.append(record)
    require([len(a)for a in (production,forced,scripted,proactive)]==[16,8,8,4],'coverage')
    return dict(originalLegs=len(legs),patrolTurns=len(patrols),steer=production,forced=forced,script=scripted,
                split=proactive,sha256=fingerprint(runs))


def seal(dest):
    packages={}
    for phase in PHASES:
        d=WORK/phase/'corner'
        history=read(d/'returns.json')
        w=read(d/'guide/workshop.json')
        require(w.pop('mapRevision')==history['revision'] and w.pop('server')==history['serverSha256'],'edition')
        require(original('workshop')==w and original('camera')==read(d/'guide/camera.json'),'Kilnmark guide changed')
        require(original('return')=={k:history[k]for k in ('trips','bots','studioTurns')},'patrol or retry changed')
        packages[phase]=dict(revision=history['revision'],server=history['serverSha256'],map=history['mapSha256'],
                             guideSha256=fingerprint(w),returnsSha256=fingerprint(original('return')))
        raw=(d/'corner.json').read_bytes()
        if phase=='before':
            first=raw
        else:
            require(raw==first,'Glaze corner traces differ')
    result=compare(json.loads(raw))
    dest.mkdir(parents=True,exist_ok=True)
    (dest/'corner.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    save(dest/'comparison.json',dict(packages=packages,matched=result))
    verify(dest)


def verify(dest):
    record=read(dest/'comparison.json')
    runs=json.loads(gzip.decompress((dest/'corner.json.gz').read_bytes()))
    for package in record['packages'].values():
        require(package['guideSha256']==fingerprint(original('workshop')) and
                package['returnsSha256']==fingerprint(original('return')),'baseline digest')
    require(compare(runs)==record['matched'],'turn digest')
    print('PASS 36 turn trials, 416 assigned legs, 36 patrol turns')


if __name__=='__main__':
    op=sys.argv[1]
    if op in PHASES:
        capture(op,Path(sys.argv[2]).resolve())
    elif op=='seal':
        seal(Path(sys.argv[2]))
    elif op=='verify':
        verify(Path(sys.argv[2]))
    else:
        raise ValueError(op)
