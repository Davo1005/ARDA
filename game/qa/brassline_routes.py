"""Brassline. Exercise normal desktop and portrait controls with no guide."""
import datetime
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys

import claywing_routes as previous
from goldspoke_nav import require, save, read, run

WORK=previous.ROOT/'.local-check/brassline-nav'
previous.WORK=WORK
PATH=[[-2,12],[-2.44,13.20],[-2.44,15],[-2,17]]
PATH+=PATH[-2::-1]

def exercise(browser,url,phone,crouch):
    kind='portrait' if phone else 'desktop'
    width,height=(320,568) if phone else (1120,790)
    page=browser.new_page(viewport={'width':width,'height':height},is_mobile=phone,has_touch=phone)
    page.set_default_timeout(45000)
    errors=[]
    page.on('pageerror',lambda error: errors.append(str(error)))
    start=datetime.datetime(2026,12,20,10,0,tzinfo=datetime.timezone.utc)
    page.clock.install(time=start)
    page.goto(url.rstrip('/')+'/?world=yerevan',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    revision=page.evaluate("""async () => {
        const {SoloCamera}=await import('/solo-camera.js');
        window.log=[];
        const step=SoloCamera.prototype.step;
        SoloCamera.prototype.step=function(dt,...args){
            const p=step.call(this,dt,...args);
            window.feet=[p.x,p.y,p.z,p.yaw,p.crouching,p.sprinting,dt];
            if(window.tracing)log.push(feet);
            return p;
        };
        return (await (await fetch('/api/arena?world=yerevan')).json()).mapRevision;
    }""")
    def press(selector):
        el=page.locator(selector)
        el.tap() if phone else el.click()
    press('#inspect-lobby')
    press('#station-walk-toggle')
    page.wait_for_function('window.feet&&feet[0]===-2&&feet[2]===12&&feet[3]===0')
    press('#station-walk-toggle')
    page.locator('#station-walk').wait_for(state='hidden')
    if phone:
        page.locator('#inspect-pace').select_option('crouch' if crouch else 'walk')
        session=page.context.new_cdp_session(page)
        def touch(action,x=None,y=None):
            points=[] if x is None else [dict(x=x,y=y,id=1)]
            session.send('Input.dispatchTouchEvent',dict(type=action,touchPoints=points))
        button=page.locator('#inspect-touch [data-key="ArrowUp"]')
        box=button.bounding_box()
        require(button.evaluate('e=>{const b=e.getBoundingClientRect();return e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))}'),'arrow covered')
    elif crouch:
        page.keyboard.down('c')
    view=page.locator('#inspect-view')
    rect=view.bounding_box()
    cx=rect['x']+rect['width']/2
    cy=rect['y']+rect['height']/2
    scale=view.evaluate('v=>v.clientWidth')/math.pi
    page.clock.pause_at(start+datetime.timedelta(minutes=3))
    page.clock.run_for(48)
    def steer(delta):
        n=math.ceil(abs(delta)/2.7)
        for i in range(n):
            half=scale*delta/n/2
            if abs(half)<4:
                continue
            if phone:
                touch('touchStart',cx-half,cy)
                touch('touchMove',cx+half,cy)
                touch('touchEnd')
            else:
                page.mouse.move(cx-half,cy)
                page.mouse.down()
                page.mouse.move(cx+half,cy)
                page.mouse.up()
        page.clock.run_for(32)
    def advance(ticks):
        if phone:
            touch('touchStart',box['x']+box['width']/2,box['y']+box['height']/2)
        else:
            page.keyboard.down('w')
        page.clock.run_for(ticks*16)
        if phone:
            touch('touchEnd')
        else:
            page.keyboard.up('w')
        page.clock.run_for(16)
    page.evaluate('window.tracing=true')
    stops=[0]
    page.clock.run_for(16)
    for tx,tz in PATH[1:]:
        x,_,z,yaw=page.evaluate('feet')[:4]
        steer(math.remainder(math.atan2(tx-x,tz-z)-yaw,math.tau))
        advance(round(math.hypot(tx-x,tz-z)/(.016*(3 if crouch else 6))))
        pose=page.evaluate('feet')
        print(kind,crouch,tx,tz,[round(v,4)for v in pose[:4]],flush=True)
        require(math.hypot(tx-pose[0],tz-pose[2])<.10,'missed turn')
        stops.append(page.evaluate('log.length-1'))
    trace=page.evaluate('log')
    require(page.locator('#station-walk').is_hidden() and not errors,'guide visible or browser error')
    result=dict(revision=revision,device=kind,crouch=crouch,stops=stops,frames=trace,
                viewport=[width,height],guideHidden=True,errors=errors)
    page.close()
    return result

def manual(phase,url):
    from playwright.sync_api import sync_playwright
    dest=WORK/phase
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader']) as browser:
        for phone in [False,True]:
            for crouch in [False,True]:
                row=exercise(browser,url,phone,crouch)
                save(dest/f'walk-{int(phone)}-{int(crouch)}.json',row)


def cabinet(phase,publication):
    dest=WORK/phase
    run('node',previous.QA/'brassline_routes.mjs',publication,dest/'bands.json')
    # An additional input to the same native movement and assigned-goal driver.
    # Its full station loop is always run separately against the unaltered guide.
    save(dest/'maneuver.json',dict(path=PATH[:4]))
    run('dotnet',dest/'bin/BotNavigationChecks.dll',publication,dest/'maneuver-native.json',
        dest/'maneuver.json',dest/'targets.json')

def inspect(row):
    frames=row['frames']
    stops=row['stops']
    require(stops[0]==0 and stops[-1]==len(frames)-1 and stops==sorted(set(stops)),'leg order')
    require(row['guideHidden'] and not row['errors'],'guide or browser')
    errors=[math.dist((frames[i][0],frames[i][2]),p)for i,p in zip(stops,PATH,strict=True)]
    require(errors[0]<1e-7 and max(errors)<.055 and errors[-1]<.015,'turn accuracy')
    crouch=row['crouch']
    speed=3 if crouch else 6
    passes=[]
    for i,(first,last)in enumerate(zip(stops,stops[1:])):
        positions=frames[first:last+1]
        sign=1 if i<3 else -1
        travelled=0
        band=[]
        for a,b in zip(positions,positions[1:]):
            x,y,z,yaw,down,sprint,dt=b
            require(not y and down==crouch and not sprint and abs(dt-.016)<1e-6,'pace or floor')
            step=math.hypot(x-a[0],z-a[2])
            if step==0:
                continue
            require(sign*(z-a[2])>0 and math.hypot(x-a[0]-math.sin(yaw)*dt*speed,
                    z-a[2]-math.cos(yaw)*dt*speed)<1e-8,'contact or mismatch')
            travelled+=step
            # Clip each track segment to the expanded cabinet's depth.
            for q in [a[2],z,13.225,14,14.775]:
                if 13.225<=q<=14.775 and min(a[2],z)<=q<=max(a[2],z):
                    band.append((q,a[0]+(x-a[0])*(q-a[2])/(z-a[2])))
        require(travelled>1,'short leg')
        if i in [1,4]:
            middle=next(x for z,x in band if z==14)
            gap=-1.975-max(x for z,x in band)
            require(gap>.44 and abs(middle+2.44)<.025,'missed lane')
            passes.append(dict(atZ14=round(middle,6),westClearanceMm=round(1000*gap,3)))
    return dict(device=row['device'],crouch=crouch,steps=len(frames)-1,
                maxTurnErrorMm=round(1000*max(errors),3),returnErrorMm=round(1000*errors[-1],3),
                out=passes[0],back=passes[1])


def check(lines):
    require(lines['centreMm']==-2440 and lines['desk']==dict(x=-.4,z=14,w=2.25,d=.65,h=1.85),
            'cabinet')
    rows=lines['bands']
    settings=[(rate,c,r)for rate in [30,60]for c in [False,True]for r in [False,True]]
    for row,setting in zip(rows,settings,strict=True):
        require((row['rate'],row['crouch'],row['reverse'])==setting,'settings')
        require(row['spans']==[{'from':-465,'through':True,'to':465},
                               {'from':466,'through':False,'to':466}],'offset interval')
        for anchor,offset in zip(row['anchors'],[-465,-100,0,100,440,464,465,466],strict=True):
            end=(12 if row['reverse'] else 16) if offset<=465 else (14.775 if row['reverse'] else 13.225)
            require(anchor['mm']==offset and abs(anchor['x']+2.44-.001*offset)<1e-9 and
                    (anchor['contact'] is None)==(offset<=465) and abs(anchor['end']-end)<1e-7,'anchor')
    return dict(sets=len(rows),samples=932*len(rows),through=931*len(rows),firstBlockedMm=466)


def uncompress(folder,key):
    return gzip.decompress((folder/(key+'.json.gz')).read_bytes())


def native(data):
    require([[p['x'],p['z']]for p in data['path']]==PATH[:4],'painted corner')
    people=data['human']
    require([(v['team'],v['crouch'])for v in people]==
        [(t,c)for t in ['cyan','amber']for c in [False,True]],'teams')
    legs=[leg for v in people for leg in v['legs']]
    for v in people:
        require([leg['reverse']for leg in v['legs']]==[False,True],'directions')
        for leg in v['legs']:
            waypoints=PATH[4:] if leg['reverse'] else PATH[1:4]
            require(leg['block']==92 and leg['min']>.44 and leg['t']==len(leg['frames']),'desk contact')
            for index,goal in enumerate(waypoints,1):
                frames=[f for f in leg['frames'] if f['leg']==index]
                require(all(f['y']==0 for f in frames) and
                        math.dist([frames[-1]['x'],frames[-1]['z']],goal)<.002,'corner visit')
    agents=data['bots']
    require([(a['team'],a['slot'])for a in agents]==
        [(t,i)for t in ['cyan','amber']for i in range(1,9)],'assigned seats')
    paths=[leg for b in agents for leg in b['legs']]
    for b in agents:
        assignment=PATH+[[b['spawn'][k]for k in 'xz']]
        for leg,target in zip(b['legs'],assignment,strict=True):
            require(leg['plans']==1 and leg['contacts']==0 and
                    [leg['goal'][k]for k in 'xz']==target and
                    math.dist([leg['feet'][k]for k in 'xz'],target)<.5,'assigned arrival')
    return dict(playerSteps=sum(l['t']for l in legs),minGapMm=round(1000*min(l['min']for l in legs),3),
                botLegs=len(paths),botTicks=sum(l['ticks']for l in paths),wallContacts=0)


def payload(folder):
    old=previous.ROOT/'game/verification/arda-worlds/claywing/routes'
    oldmeta=read(old/'comparison.json')['packages']['after']
    report=read(folder/'comparison.json')
    packages=report['packages']
    require(packages['before']==oldmeta,'baseline is not original Claywing')
    station=uncompress(old,'station')
    for field in ('server','mapRevision'):
        station=station.replace(oldmeta[field].encode(),packages['after'][field].encode(),1)
    return dict(station=station,camera=uncompress(old,'camera'),bird=uncompress(folder,'bird'))


def analyze(folder,packages):
    manual=uncompress(folder,'manual')
    rows=json.loads(manual)
    require(rows['path']==PATH,'line changes')
    days=[]
    for phase in previous.PHASES:
        records=rows[phase]
        for entry,mode in zip(records,[(d,c)for d in ['desktop','portrait']for c in [False,True]],strict=True):
            require((entry['device'],entry['crouch'])==mode and
                    entry['viewport']==([1120,790] if mode[0]=='desktop' else [320,568]) and
                    entry['revision']==packages[phase]['mapRevision'],'publication or control type')
        days.append([inspect(entry)for entry in records])
    require(days[0]==days[1],'changes at stripe')
    require([{k:v for k,v in rec.items() if k!='revision'}for rec in rows['before']]==
            [{k:v for k,v in rec.items() if k!='revision'}for rec in rows['after']],'camera frame drift')
    require(all(rows['native'][k]==packages['after'][k] for k in ('server','mapRevision')),
            'active corner trace')
    for phase,edition in packages.items():
        restored=dict(rows['native'],server=edition['server'],mapRevision=edition['mapRevision'])
        require(rows['keys'][phase]==
                hashlib.sha256(json.dumps(restored,separators=(',',':')).encode()).hexdigest(),
                'reconstructed corner movement')
    inlay=rows['inlay']
    require(abs(inlay['minX']+2.78)<1e-7 and abs(inlay['maxX']+2.10)<1e-7 and
            inlay['minLateralMm']==125 and inlay['middleVertexMm']==225,'inlay position')
    return dict(sha256=hashlib.sha256(manual).hexdigest(),walks=days[0],lateral=check(rows['line']),inlay=inlay,
                native=native(rows['native']))


def seal(dest):
    # Compare both runs and verify all native bytes. The original station
    # and camera records can be used offline once version stamps are restored.
    cache=WORK/'checked'
    previous.seal(cache)
    dest.mkdir(parents=True,exist_ok=True)
    report=read(cache/'comparison.json')
    require(read(WORK/'before/bands.json')==read(WORK/'after/bands.json'),'changed tolerance')
    data=dict(line=read(WORK/'after/bands.json'),inlay=read(WORK/'after/inlay.json'),path=PATH,keys={})
    for phase in previous.PHASES:
        model=read(WORK/phase/'maneuver-native.json')
        require(all(model[k]==report['packages'][phase][k]for k in ('mapRevision','server')),
                'native build mismatch')
        data['keys'][phase]=hashlib.sha256(json.dumps(model,separators=(',',':')).encode()).hexdigest()
        data['native']=model
        data[phase]=[read(WORK/phase/f'walk-{p}-{c}.json')for p in [0,1] for c in [0,1]]
    (dest/'manual.json.gz').write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
    (dest/'bird.json.gz').write_bytes((cache/'bird.json.gz').read_bytes())
    report['manual']=analyze(dest,report['packages'])
    save(dest/'comparison.json',report)
    verify(dest)


def verify(dest):
    report=read(dest/'comparison.json')
    require(previous.analyze(payload(dest),report['packages'])==report['matched'],'old controls changed')
    require(analyze(dest,report['packages'])==report['manual'],'manual checks changed')
    print('PASS',report['manual'])


if __name__=='__main__':
    op=sys.argv[1]
    if op=='manual':
        manual(sys.argv[2],sys.argv[3])
    elif op in previous.PHASES:
        previous.capture(op,Path(sys.argv[2]).resolve(),sys.argv[3])
        cabinet(op,Path(sys.argv[2]).resolve())
        manual(op,sys.argv[3])
    elif op=='seal':
        seal(Path(sys.argv[2]))
    elif op=='verify':
        verify(Path(sys.argv[2]))
    else:
        raise ValueError(op)
