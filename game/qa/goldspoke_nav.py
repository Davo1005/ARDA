"""Follow the finished Bicycle walk out to the studio and back with the actual Explore controls."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path

ROUTE = [
    ('stand',22.55,10.5), ('aisle',22.55,13.35), ('lamp',23.62,14.6),
    ('rear',23.62,16.5), ('turn',23.62,18.6), ('yard',19.8,18.6),
    ('north',8,18.6), ('studio',8,20.75), ('transom',8,22.55),
    ('cycle',11.5,22.55), ('lane',13,22.55), ('south',13,18.6)
]
ROUTE += ROUTE[5::-1]
KEY = 'arda.montreal-bicycle-walk.v1'


def require(test, message):
    if not test:
        raise AssertionError(message)


def save(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')


def field(origin, out, phone):
    from playwright.sync_api import sync_playwright
    name = 'touch' if phone else 'keyboard'
    width,height = (320,568) if phone else (1120,790)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader']) as browser:
        page=browser.new_page(viewport={'width':width,'height':height},is_mobile=phone,has_touch=phone)
        errors=[]
        page.on('pageerror',lambda error: errors.append(str(error)))
        # The separate original driver earns and restores the whole walk.
        # Start this extra trip from its normal resume action at stop three.
        page.add_init_script(f"sessionStorage.setItem('{KEY}','3')")
        page.goto(origin,wait_until='domcontentloaded')
        page.locator('#arda-intro-skip').click()
        page.locator('#world option').first.wait_for(state='attached')
        if not page.locator('#world option[value="montreal"]').count():
            page.locator('#world-archive').click()
        page.locator('#world').select_option('montreal')
        revision=page.evaluate("""async () => {
          const {SoloCamera} = await import('/solo-camera.js');
          const step = SoloCamera.prototype.step;
          window.frames=[];
          SoloCamera.prototype.step = function(...args) {
            const p=step.apply(this,args);
            const f=[p.x,p.y,p.z,p.yaw];
            if(!window.pose||f.some((v,i)=>v!==window.pose[i])) frames.push(f);
            window.pose=f;
            return p;
          };
          return (await (await fetch('/api/arena?world=montreal')).json()).mapRevision;
        }""")
        page.locator('#inspect-lobby').click()
        toggle=page.locator('#station-walk-toggle')
        toggle.wait_for()
        require(toggle.inner_text()=='Resume walk','Wrong initial progress')
        toggle.tap() if phone else toggle.click()
        page.wait_for_function('window.pose && Math.hypot(pose[0]-22.55,pose[2]-10.5)<.001')
        page.evaluate('window.frames=[pose]')
        touch=page.context.new_cdp_session(page) if phone else None
        def hold(key,ms):
            if phone:
                button=page.locator(f'#inspect-touch [data-key="{key}"]')
                box=button.bounding_box()
                point=dict(x=box['x']+box['width']/2,y=box['y']+box['height']/2,id=1)
                require(button.evaluate('e=>{const b=e.getBoundingClientRect();return e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))}'),'Button obscured')
                touch.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[point]))
            else:
                page.keyboard.down(key)
            try:
                page.wait_for_timeout(ms)
            finally:
                if phone:
                    touch.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
                else:
                    page.keyboard.up(key)
        stops=[]
        for i,(label,tx,tz) in enumerate(ROUTE):
            for turn in range(40):
                x,y,z,yaw,n=page.evaluate('[...pose,frames.length]')
                distance=math.hypot(tx-x,tz-z)
                if distance<=.39:
                    break
                angle=math.remainder(math.atan2(tx-x,tz-z)-yaw,2*math.pi)
                if abs(angle)>.142:
                    hold('ArrowRight' if angle>0 else 'ArrowLeft',min(570,max(30,abs(angle)*391)))
                else:
                    hold('ArrowUp',min(395,max(38,(distance-.16)*152)))
            else:
                raise AssertionError((name,i,label,tx,tz,x,z,yaw,distance))
            print(name,i,label,n,round(x,3),round(z,3),flush=True)
            stops.append(dict(name=label,frame=n-1))
            if i==5:
                require(page.locator('#station-walk-stop').inner_text()=='Bicycle walk complete','Missed yard')
        page.wait_for_timeout(180)
        frames=page.evaluate('frames')
        progress=page.evaluate('k=>sessionStorage.getItem(k)',KEY)
        require(progress=='4' and not errors,(progress,errors))
        result=dict(revision=revision,device=name,viewport=[width,height],stops=stops,frames=frames,
                    progress=progress,errors=errors)
        save(out/(name+'.json'),result)
        verify_path(result)


def verify_path(result):
    stops,frames=result['stops'],result['frames']
    require(result['progress']=='4' and not result['errors'],'Walk not completed')
    require(len(stops)==len(ROUTE),'Missing waypoints')
    require([p['frame'] for p in stops]==sorted(set(p['frame'] for p in stops)),'Stop order')
    for stop,(label,x,z) in zip(stops,ROUTE):
        a,y,b,_=frames[stop['frame']]
        require(stop['name']==label and math.hypot(x-a,z-b)<=.39,label)
    require(not any(p[1] for p in frames),'Ground height')
    length=0
    for a,b in zip(frames,frames[1:]):
        step=math.hypot(a[0]-b[0],a[2]-b[2])
        require(step<=.600001,'Discontinuity')
        length+=step
    crossings=[]
    for lo,hi,sign in ((2,4,1),(13,15,-1)):
        start,end=stops[lo]['frame'],stops[hi]['frame']
        section=frames[start:end+1]
        crossing=next(i for i,(a,b) in enumerate(zip(section,section[1:]))
                      if sign*(a[2]-16.5)<=0<sign*(b[2]-16.5))
        a,b=section[crossing:crossing+2]
        x=a[0]+(b[0]-a[0])*(16.5-a[2])/(b[2]-a[2])
        require(23.10<=x<=24.14,('rear door',x))
        crossings.append(round(x,5))
    return dict(metres=round(length,3),movementFrames=len(frames),outX=crossings[0],backX=crossings[1])


QA=Path(__file__).resolve().parent
ARCHIVE=QA.parent/'verification/arda-worlds/goldspoke/routes'
HISTORY=('clasp-release','imprint-press')
PACKAGES=HISTORY+('punchmark-print','goldspoke-loft')
PHASES=('before','after')
COMMON=('city-walk-guide.js','montreal-bicycle-walk.js','solo-camera.js','movement-stance.js',
        'assets/maps/montreal.json','assets/frontlines.json','assets/worlds/montreal/snowline.js')


def read(path):
    return json.loads(path.read_bytes())


def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def run(*args):
    import subprocess
    subprocess.run(list(map(str,args)),check=True)


def source_receipts(work,publications):
    def sha(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    source={}
    for phase,pub in zip(PHASES,publications):
        root=pub/'wwwroot'
        source[phase]=dict(server=sha(pub/'PrismYard.Server.dll'),renderer=sha(root/'world-renderer.js'),
                           common={f:sha(root/f) for f in COMMON})
    require(source['before']['common']==source['after']['common'],'Walk or floor source changed')
    save(work/'files.json',source)


def capture(work,publications,origins):
    import shutil
    import sys
    import subprocess
    driver=QA/'ParallaxArrivals'
    source_receipts(work,publications)
    checkfile='BotNavigationChecks.dll'
    court=work/'court'
    run('dotnet','build',QA/'BotNavigationChecks','-c','Release','--artifacts-path',
        court/'obj','-o',court/'bin','-v:q')
    for phase,label,pub,origin in zip(PHASES,('Punchmark','Goldspoke'),publications,origins):
        d=work/phase
        d.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(pub/'PrismYard.Server.dll',court/'bin/PrismYard.Server.dll')
        run(sys.executable,'-B',driver/'run.py',phase,pub,work/'native',label,'--world','frostwheel')
        run('dotnet',work/'native'/('bin-'+phase)/checkfile,'--frostwheel-lane',pub,d/'lane.json','fixed')
        # Keep the standard walk driver unchanged. Direct calls use clean profiles.
        with subprocess.Popen(['dotnet',court/'bin'/checkfile,'--frostwheel-encounters',pub,d/'rooms.json']) as rooms:
            run(sys.executable,'-B',QA/'station_walk_check.py',origin,'--channel','chrome',
                '--evidence',d/'walk','--world','montreal')
            for phone in (False,True):
                field(origin,d,phone)
            require(rooms.wait()==0,'Bot rooms')
    run(sys.executable,'-B',QA/'frostwheel_trail_check.py',*origins,work/'trail.json')
    east(work,publications)


def east(work,publications,history=False):
    import shutil
    dest=work/'east'
    run('dotnet','build',QA/'goldspoke_nav.csproj','-c','Release','--artifacts-path',
        dest/'obj','-o',dest/'bin','-p:GameDir='+str(publications[-1]),'-v:q')
    for label,pub in zip(HISTORY if history else PACKAGES[2:],publications):
        dll=dest/'bin/BotNavigationChecks.dll'
        shutil.copyfile(pub/'PrismYard.Server.dll',dest/'bin/PrismYard.Server.dll')
        run('dotnet',dll,pub,dest/(label+'.json'),'normal')
        if label==PACKAGES[-1]:
            run('dotnet',dll,pub,dest/'parallel.json','parallel')
        if history:
            runner=work/'history'/label
            shutil.copytree(work/'native/bin-before',runner,dirs_exist_ok=True)
            shutil.copyfile(pub/'PrismYard.Server.dll',runner/'PrismYard.Server.dll')
            run('dotnet',runner/dll.name,'--frostwheel-lane',pub,runner.with_suffix('.json'),'fixed')


def plain(data):
    # Strip only the two version stamps and human release name. The route
    # and race logic in run.py independently verifies each version stamp.
    d={k:v for k,v in data.items() if k not in ('revision','mapRevision','serverSha256','release')}
    if 'race' in d:
        d['race']=dict(d['race'])
        del d['race']['mapRevision']
    return d


def verify_stops(data):
    flag=('hiddenAndReopened','resumedFromFirstStop','reloadedCompleted',
          'replayed','resumedFromJournal','restoredLegacyYerevanCheckpoint')
    require(all(data[k] for k in flag) and not data['browserErrors'],'Walk progress')
    require(data['stops']==['Market aisle','Workshop lane','Repair stand','Delivery yard'],'Four stops')
    require(len(data['feet'])==4 and all(p[1]==0 for p in data['feet']),'Walk floor')
    require('mechanic' in data['finishClue'].lower(),'Return clue')


def verify_lane(lane,probe):
    require(lane['serverSha256']==probe['server'] and lane['mapRevision']==probe['mapRevision'],'Lane package')
    require(lane['expectation']=='fixed' and lane['controls']==len(lane['trials'])==16
            and not lane['blocked'] and not lane['rescued'],'Lane blocked')
    require(len(probe['trials'])==16 and probe['mode']=='normal','Probe size')
    for test,extra in zip(lane['trials'],probe['trials']):
        for leg in ('approach','exit','northbound','southbound'):
            row=test[leg]
            require(row['arrived'] and row['plans']==1 and row['emptyPlans']==row['anchorRetries']==0,'Bad plan')
        require(extra['team']==test['team'] and extra['slot']==test['slot']
                and extra['from']==test['exit']['start'] and extra['at']==test['exit']['lastTick'],'Native timing')
        final=extra['trace'][-1]
        require(test['exit']['end']==dict(x=final['x'],z=final['z']),'Native endpoint')


def eastern_evidence(data):
    probes=[data['trace-'+v] for v in PACKAGES]
    lanes=[data['lane-'+v] for v in PACKAGES]
    for lane,probe in zip(lanes,probes):
        verify_lane(lane,probe)
    for versions in (probes,lanes):
        require(versions[1]['trials']==versions[2]['trials']==versions[3]['trials'],'Change since Imprint')
    require(lanes[0]['trials']==read(ARCHIVE.parents[1]/'spokeline/lane/after.json')['trials'],'Early reference')
    alt=data['parallel']
    require(alt['server']==probes[-1]['server'] and alt['mapRevision']==probes[-1]['mapRevision']
            and alt['mode']=='parallel' and len(alt['trials'])==16,'Parallel version')
    slots=[]
    for old,new,trial,l,m in zip(probes[0]['trials'],probes[-1]['trials'],alt['trials'],
                                  lanes[0]['trials'],lanes[-1]['trials']):
        require(l['approach']==m['approach'] and all(l[k]['lastTick']==m[k]['lastTick']
                for k in ('southbound','northbound')),'Other travel')
        require(all(old[k]==new[k]==trial[k] for k in ('team','slot','from','offset','last','end','anchor',
                'next','first','direct','parallelClear','wx','sx','wantX','drop')),'Setup changed')
        require(trial['parallelClear'] and not trial['contacts'] and trial['at']<=old['at'],'Parallel test')
        end=trial['trace'][-1]
        require(math.hypot(end['x']-m['exit']['goal']['x'],end['z']-m['exit']['goal']['z'])<.081,
                'Parallel endpoint')
        if new['direct']:
            require(old==new==trial and not new['contacts'],'Changed direct control')
        else:
            require(not new['first'] and new['sx']!=new['wx']==new['wantX'] and not new['drop'],
                    'Expected lateral ledge')
            require(old['trace'][0]['cursor']==15 and new['trace'][0]['cursor']==1
                    and old['contacts']==new['contacts']==1,'Contact or cursor changed')
        slots.append(dict(team=new['team'],slot=new['slot'],old=old['at'],current=new['at'],test=trial['at'],
                          initialCursor=new['trace'][0]['cursor'],firstLongRun=next(t['tick'] for t in new['trace']
                          if t['cursor']==new['last']),contacts=new['contacts'],
                          clippedMm=round((new['sx']-new['wx'])*1000,5)))
    require(sum(row['old']!=row['current'] for row in slots)==15,'Timing difference')
    return slots


def compare(data):
    state=data['native']
    require(state['fingerprints']==read(ARCHIVE.parents[1]/'spokeline/after-frostwheel.json')['fingerprints'],
            'Lost historical traces')
    require(state['arrivalFirsts']['races']==128 and state['splitWindows']==109 and not state['changedWhenHeld'],
            'Arrival conditions')
    builds={}
    for phase,version,id in zip(PHASES,state['publications'],PACKAGES[2:]):
        rev=version['mapRevision']
        receipts=data['files'][phase]
        require(receipts['common']==data['files']['before']['common'] and
                set(receipts['common'])==set(COMMON),'Route source')
        require(receipts['common']['assets/maps/montreal.json']==data['returns']['mapSha256'],'Map hash')
        require(rev==data['trail'][phase]==data['lane-'+id]['mapRevision'],'Map revision')
        require(version['serverSha256']==data['lane-'+id]['serverSha256'],'Bot version')
        evidence={}
        for device in ('keyboard','touch'):
            path=data[phase+'-'+device]
            driver=data[phase+'-guide-'+device]
            require(path['device']==driver['input']==device and path['revision']==rev,'Explore version')
            verify_stops(driver)
            evidence[device]=verify_path(path)
        rooms=data[phase+'-rooms']
        require(rooms['serverSha256']==version['serverSha256']==receipts['server']
                and receipts['renderer']==rooms['rendererSha256']
                and receipts['common']['assets/frontlines.json']==rooms['layoutSha256'],'Room code')
        rows=rooms['observations']
        require(len(rows)==4 and {(r['mode'],r['sample']) for r in rows}
                =={(m,n) for m in ('classic','gun-game') for n in (1,2)},'Rooms')
        for r in rows:
            require(r['MapRevision']==rev and r['elapsedSeconds']>=90 and r['snapshots']>0
                    and len(r['activity'])==r['deviceUsers']==3 and r['botToBotImpacts']>0
                    and all(p['observedMetres']>0 for p in r['activity']),'Bots')
        builds[phase]=dict(**version,extended=evidence,rooms={k:sum(r[k] for r in rows)
            for k in ('snapshots','deviceUsers','botToBotImpacts','botToStationaryHostImpacts')})
    require(builds['before']['mapRevision']!=builds['after']['mapRevision'],'Same map revision')
    old,new=(data[phase+'-guide-keyboard'] for phase in PHASES)
    require(old['finishClue']==new['finishClue'],'Clue changed')
    trail=data['trail']
    require(len(trail['trials'])==24 and trail['matchingFrames']==12212 and
            all(t['treads']==10 and abs(t['peakMetres']-1.6)<=math.ulp(1.6)
                for t in trail['trials'] if t['name']!='workshop'),
            'Street trials')
    plates=data['seats']
    starts=plates['doorReturns']
    pairs=0
    for stance in plates['protections']:
        for matrix in stance['matrices']:
            require(len(matrix['lines'])==len(matrix['pulses'])==matrix['opposingSeatsPerStart']==8
                    and not any(matrix['lines']+matrix['pulses']),'Unprotected')
            pairs+=64
    require(pairs==256 and len(starts)==32 and all(len(s['doors'])==8 and len(s['shelterReturns'])==3 for s in starts),
            'Door returns')
    trips=data['returns']['trips']
    bots=data['returns']['bots']
    require(len(trips)==4 and all(len(t['routes'])==28 and len(t['rooms'])==5 and not t['replans']
            and len(t['sight'])==2 for t in trips),'Circuits')
    require(len(bots)==2 and all(len(t['turns'])==11 and all(v['plans']==1 for v in t['turns'])for t in bots),'Patrols')
    summary=dict(teams=len(bots),patrolLegs=22,circuits=len(trips),routes=sum(len(t['routes'])for t in trips),
                 protectedPairs=pairs,doorReturns=8*len(starts),shelterReturns=3*len(starts),
                 maxReturnError=max(v['returnError'] for s in starts for k in ('doors','shelterReturns') for v in s[k]),
                 crossings=sum(len(t['crossings']) for t in trips),nativeTicks=sum(t['totalTicks'] for t in trips),
                 samples=state['samples'],assignments=state['arrivalFirsts']['races'],split=state['splitWindows'],
                 streetTrials=len(trail['trials']),streetFrames=trail['matchingFrames'])
    return dict(builds=builds,summary=summary,eastLane=eastern_evidence(data),
                ledgers={k:fingerprint(v) for k,v in data.items()})

def seal(work,dest):
    source=work/'native/sealed'
    files={'native':source/'comparison.json','trail':work/'trail.json','parallel':work/'east/parallel.json',
           'files':work/'files.json'}
    for edition in PACKAGES:
        files['trace-'+edition]=work/'east'/(edition+'.json')
    for edition in HISTORY:
        files['lane-'+edition]=work/'history'/(edition+'.json')
    for phase,edition in zip(PHASES,PACKAGES[2:]):
        d=work/phase
        files['lane-'+edition]=d/'lane.json'
        for k in ('keyboard','touch','rooms'):
            files[phase+'-'+k]=d/(k+'.json')
        files[phase+'-guide-keyboard']=d/'walk/walk.json'
        files[phase+'-guide-touch']=d/'walk/portrait/walk.json'
    for name in ('seats','returns','contact','parked','openings'):
        left,right=[plain(read(source/(p+'-frostwheel-'+name+'.json'))) for p in PHASES]
        require(left==right,name+' changed')
        if name in ('seats','returns'):
            files[name]=source/('after-frostwheel-'+name+'.json')
    raw={k:v.read_bytes() if v.exists() else gzip.decompress((ARCHIVE/(k+'.json.gz')).read_bytes())
         for k,v in files.items() if v.exists() or any(k==q+'-'+h for h in HISTORY for q in ('trace','lane'))}
    require(raw.keys()==files.keys(),'Missing results')
    report=compare({key:json.loads(body) for key,body in raw.items()})
    dest.mkdir(exist_ok=True,parents=True)
    for name,body in raw.items():
        file=dest/(name+'.json.gz')
        compressed=gzip.compress(body,mtime=0)
        if not file.exists() or file.read_bytes()!=compressed:
            file.write_bytes(compressed)
    save(dest/'comparison.json',report)
    verify(dest)


def verify(folder):
    summary=read(folder/'comparison.json')
    data={k:json.loads(gzip.decompress((folder/(k+'.json.gz')).read_bytes())) for k in summary['ledgers']}
    require(compare(data)==summary,'Evidence mismatch')
    print('Goldspoke',summary['summary'],summary['builds'])



if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('keyboard','touch','seal','verify','capture','history'))
    parser.add_argument('folder',type=Path)
    parser.add_argument('target',nargs='?')
    parser.add_argument('--origins',nargs=2,default=['http://127.0.0.1:5081','http://127.0.0.1:7032'])
    parser.add_argument('--publications',nargs=2,type=Path)
    args=parser.parse_args()
    if args.mode in ('keyboard','touch'):
        field(args.target,args.folder,args.mode=='touch')
    elif args.mode=='seal':
        seal(args.folder,Path(args.target))
    elif args.mode in ('history','capture'):
        historical=args.mode=='history'
        labels=HISTORY if historical else PACKAGES[2:]
        pubs=args.publications or [Path('.local-check')/name for name in labels]
        if historical:
            east(args.folder,[p.resolve() for p in pubs],True)
        else:
            capture(args.folder,[p.resolve() for p in pubs],args.origins)
    else:
        verify(args.folder)
