"""Run the Coalclay allocation, departure and sweep comparisons."""
import argparse
import gzip
import json
import os
from pathlib import Path
import statistics
import subprocess
import time
import imprint_nav

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/'verification/arda-worlds/imprint/routes'
check=imprint_nav.check
digest=imprint_nav.digest


def build(project,game,dest):
    subprocess.run(['dotnet','build',HERE/(project+'.csproj'),'-c','Release',
                    '--artifacts-path',dest/'obj','-o',dest/'bin','-p:GameDir='+str(game),'-v:q'],check=True)
    return dest/'bin/BotNavigationChecks.dll'


def play(phase,game,work):
    out=work/phase
    out.mkdir(parents=True,exist_ok=True)
    cost=build('quillbend_nav_cost',game,work/(phase+'-quillbend_nav_cost'))
    subprocess.run(['dotnet',cost,game,out/'allocations.json'],
                   env=dict(os.environ,DOTNET_TieredCompilation='0'),check=True)
    imprint_nav.play(phase,game,work)
    edges=build('punchmark_nav_edges',game,work/(phase+'-edges'))
    subprocess.run(['dotnet',edges,game,out/'edges.json'],check=True)


def bench(before,pilot,work,repeat=24,ready=False,tiered=False):
    # Both processes stay warm. Only the process asked for a batch is active.
    handles={}
    results={}
    try:
        for name,game in [('before',before),('pilot',pilot)]:
            folder=work/('perf-'+name)
            dll=folder/'bin/BotNavigationChecks.dll' if ready else build('punchmark_nav',game,folder)
            handles[name]=subprocess.Popen(['dotnet',dll,game],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                text=True,env=dict(os.environ,DOTNET_TieredCompilation='1' if tiered else '0'))
        for name,p in handles.items():
            results[name]=dict(info=json.loads(p.stdout.readline()),batches=[])
        if tiered:
            for _ in range(40):
                for p in handles.values():
                    p.stdin.write('next\n')
                    p.stdin.flush()
                    json.loads(p.stdout.readline())
        print('Ready for timing',flush=True)
        order=[]
        start=time.perf_counter()
        for i in range(repeat):
            for name in list(handles)[::1 if i%2==0 else -1]:
                worker=handles[name]
                worker.stdin.write('next\n')
                worker.stdin.flush()
                results[name]['batches'].append(json.loads(worker.stdout.readline()))
                order.append(name)
        print('Timed in',time.perf_counter()-start,'s')
    finally:
        for p in handles.values():
            p.stdin.close()
            p.wait(timeout=10)
    for name,entry in results.items():
        batches=entry['batches']
        entry['medianUs']=[round(statistics.median(r['us'] for r in col),4)for col in zip(*batches)]
        print(name,entry['medianUs'],[r['bytes'] for r in batches[0]])
    path=work/('tiered.json' if tiered else 'timing.json')
    path.write_text(json.dumps(dict(order=order,tiered=tiered,**results),indent=2)+'\n',encoding='utf8')


PHASES=('before','after')
NATIVE=('identity','allocations','cost','edges')
TIMINGS=('first-timing','first-tiered','timing','tiered')
MARKS=('serverSha256','mapRevision')


def replay_inputs():
    # Imprint stores the corrected trajectories. Reconstruct every larger
    # ledger from its existing immutable archive instead of copying it.
    summary=json.loads((PRIOR/'comparison.json').read_bytes())
    records={k:gzip.decompress((PRIOR/(k+'.json.gz')).read_bytes()) for k in summary['records']}
    check(all(digest(body)==summary['records'][key] for key,body in records.items()),'Reference checksum')
    _,reference=imprint_nav.reconstruct(records)
    check({k:digest(v) for k,v in reference.items()}==summary['current'],'Reference body')
    reference['departure']=records['after-departure']
    return reference


def expected_for(identity,reference):
    source=json.loads(reference['departure'])
    ledger=dict(reference)
    for kind in ('return','walk','departure'):
        for k in MARKS:
            token=source[k].encode()
            check(ledger[kind].count(token)==1,kind+' '+k)
            ledger[kind]=ledger[kind].replace(token,identity[k].encode(),1)
    return ledger


def verify_cost(labels,runs,phase):
    check(len(labels)==len(runs)==3,'Missing cost samples')
    check([c['name'] for c in labels]==['approach','clear','blocked'],'Unexpected setup')
    check([c['cursor'] for c in labels]==[0,12,1],'Expected approach, clear merge and safe first cell')
    for trial,samples in zip(labels,runs):
        check(trial['name']==samples['name'] and trial['start']==samples['start']
              and trial['cursor']==samples['cursor'],'Different cursor or start')
        check(samples['count']==100 and len(samples['samples'])==9
              and all(a['bytes']==trial['total'] for a in samples['samples']),'Unstable byte count')
        check(trial['total']==trial['plan']+trial['steer'] and not trial['follow'],'Reused steering')
        for key in ('ground','axisX','axisZ','deckX','deckZ'):
            check(trial[key]==(32 if phase=='before' else 0),'Sweep allocation '+key)
        if phase=='after':
            check(all(trial[key]==0 for key in ('steer','direct','entry','exit')),'Sweep still allocating')
    expected=[2600,5480,6120] if phase=='before' else [840]*3
    check([trial['total'] for trial in labels]==expected,'Plan allocation')


def compare(raw,work=None):
    data={k:json.loads(v) for k,v in raw.items()}
    reference=replay_inputs()
    builds={}
    cost={}
    maps={}
    for phase in PHASES:
        identity=data[phase+'-identity']
        check(identity['shots']==132 and identity['segments']==21600,'Van control count')
        expected=expected_for(identity,reference)
        if work:
            for name,body in expected.items():
                check((work/phase/(name+'.json')).read_bytes()==body,phase+' differs from Imprint in '+name)
        auth={k:identity[k] for k in MARKS}
        builds[phase]=dict(**auth,checksums={k:digest(v) for k,v in expected.items()})
        trial=data[phase+'-allocations']
        old=data[phase+'-cost']
        edges=data[phase+'-edges']
        check(trial['repeats']==100 and all(trial[k]==auth[k] for k in MARKS),'Allocation version')
        check(edges['server']==old['serverSha256']==auth['serverSha256'],'Server identification')
        cost[phase]=trial['trials']
        verify_cost(cost[phase],old['timing'],phase)
        maps[phase]={m['key']:m for m in edges['maps']}
        check(len(edges['maps'])==len(maps[phase])==24
              and maps[phase]['gyumri']['mapRevision']==auth['mapRevision'],'Coverage')
    check(builds['before']['serverSha256']!=builds['after']['serverSha256'],'No server change')
    for x,y in zip(*cost.values()):
        check(all(x[k]==y[k] for k in ('start','target','safe','name','cursor')),'Sweep changed')
    old,new=maps.values()
    check(old.keys()==new.keys(),'Maps changed')
    for k,row in old.items():
        check(dict(row,mapRevision=new[k]['mapRevision'])==new[k],k+' collision changed')
        check(row['height']==98*row['surfaces'] and row['ground']==224*row['surfaces']
              and row['axis']==row['ground']+84*row['blocks'],k+' edge controls missing')
    totals={key:sum(m[key] for m in old.values())
            for key in ('blocks','surfaces','height','ground','stop','drop','axis','clipped')}
    changed=sum(m['mapRevision']!=new[k]['mapRevision'] for k,m in old.items())
    timing={}
    for key in TIMINGS:
        run=data[key]
        check(run['tiered']==key.endswith('tiered'),'Tiering')
        check(run['order']==['before','pilot','pilot','before']*12,'Timing sequence')
        timing[key]={}
        for name,p in zip(('before','pilot'),PHASES):
            t=run[name]
            check(t['info']==dict(server=builds[p]['serverSha256'],mapRevision=builds[p]['mapRevision'],
                                  count=200),'Timing identity')
            check(len(t['batches'])==24 and all(len(row)==3 for row in t['batches']),'Timing batches')
            for batch in t['batches']:
                for r,c in zip(batch,cost[p]):
                    check(r['name']==c['name'] and r['cursor']==c['cursor'] and r['here']==c['start']
                          and r['bytes']==c['total'] and 0<r['us']<float('inf'),'Batch metadata')
            values=[round(statistics.median(s['us'] for s in case),4) for case in zip(*t['batches'])]
            check(values==t['medianUs'],'Timing median')
            timing[key][p]=values
    return dict(builds=builds,changedMapRevisions=changed,equalMapSweeps=len(old),totals=totals,
                pairedMedianUs=timing,bytes={k:[{n:r[n] for n in ('name','cursor','plan','steer','follow','total')}
                                           for r in costs] for k,costs in cost.items()},
                records={k:digest(v) for k,v in raw.items()})


def seal(work,dest):
    raw={phase+'-'+name:(work/phase/(name+'.json')).read_bytes() for phase in PHASES for name in NATIVE}
    raw.update({name:(work/(name+'.json')).read_bytes() for name in TIMINGS})
    summary=compare(raw,work)
    dest.mkdir(parents=True,exist_ok=True)
    for k,body in raw.items():
        (dest/(k+'.json.gz')).write_bytes(gzip.compress(body,mtime=0))
    (dest/'comparison.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8',newline='\n')
    verify(dest)


def verify(dest):
    report=json.loads((dest/'comparison.json').read_bytes())
    raw={k:gzip.decompress((dest/(k+'.json.gz')).read_bytes()) for k in report['records']}
    check(compare(raw)==report,'Archive mismatch')
    print('Checked Imprint trajectories, 24 maps, both allocation ledgers and four timing sets.')
    print(report['totals'])


def time_pair(before,after,work):
    for i in range(2):
        for tiered in (False,True):
            bench(before,after,work,ready=bool(i or tiered),tiered=tiered)
            if not i:
                tag='tiered' if tiered else 'timing'
                (work/(tag+'.json')).replace(work/('first-'+tag+'.json'))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    cmd=parser.add_subparsers(dest='cmd',required=True)
    for phase in ('before','after'):
        run=cmd.add_parser(phase)
        run.add_argument('game',type=Path)
        run.add_argument('work',type=Path)
    perf=cmd.add_parser('bench')
    perf.add_argument('before',type=Path)
    perf.add_argument('pilot',type=Path)
    perf.add_argument('work',type=Path)
    perf.add_argument('--ready',action='store_true')
    perf.add_argument('--repeat',type=int,default=24)
    perf.add_argument('--tiered',action='store_true')
    run=cmd.add_parser('time-pair')
    run.add_argument('before',type=Path)
    run.add_argument('after',type=Path)
    run.add_argument('work',type=Path)
    run=cmd.add_parser('seal')
    run.add_argument('work',type=Path)
    run.add_argument('dest',type=Path)
    cmd.add_parser('verify').add_argument('dest',type=Path)
    a=parser.parse_args()
    if a.cmd=='bench':
        bench(a.before.resolve(),a.pilot.resolve(),a.work.resolve(),a.repeat,a.ready,a.tiered)
    elif a.cmd in ('before','after'):
        play(a.cmd,a.game.resolve(),a.work.resolve())
    elif a.cmd=='time-pair':
        time_pair(a.before.resolve(),a.after.resolve(),a.work.resolve())
    elif a.cmd=='seal':
        seal(a.work,a.dest)
    elif a.cmd=='verify':
        verify(a.dest)
