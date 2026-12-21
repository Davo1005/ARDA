"""Replay Breakwater delivery against actual room packets, remote actors and both arena backends."""
import argparse
from collections import defaultdict
import gzip
from hashlib import sha256
import json
from math import atan2, cos, degrees, pi, remainder, sin
from pathlib import Path
import shutil
import subprocess
from urllib.request import urlopen

import waypane_delivery_sweep as sweep

QA=Path(__file__).resolve().parent
ARCHIVE=QA.parent/'verification/arda-worlds'
OUT=ARCHIVE/'waypane/delivery'
TAPE=ARCHIVE/'wakebend/turns/records.json.gz'
WORK=Path('.local-check/waypane-delivery')
TAGS=('before','after')
DELAYS={'regular':[0],'late':[70],'burst':[14,20,29,151,18,9,11,32]}
KEYS=('c1','a1','c2','a2')
CAMERAS={'pier':(-13.8,6.3),'lock':(5.68,-11.01),'first':(5.68,-11.01),'track':(-1.29,-4.3),'spawn':(-6.98,7.02)}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def save(path,data):
    path.write_bytes((json.dumps(data,indent=2)+'\n').encode())


def native(server,folder):
    project=folder/'Trial.csproj'
    shutil.copyfile(QA/'RosevaultStep/Step.csproj',project)
    shutil.copyfile(QA/'waypane_delivery.cs',folder/'waypane_delivery.cs')
    subprocess.run(['dotnet','build',project,'-p:GameDir='+str(server.resolve()),'-o',folder/'out','-c','Release','-v:q'],check=True)
    subprocess.run(['dotnet',folder/'out/BotNavigationChecks.dll',server,folder/'room.json'],check=True)


def normalize(folder):
    data=json.loads((folder/'room.json').read_bytes())
    for i,table in enumerate(data['tables']):
        first=table['frames'][0]
        text=json.dumps(table).replace(first['roundId'],'round')
        for key,s in zip(KEYS,first['samples'],strict=True):
            assert key[0]==s['peer']['team'][0]
            text=text.replace(s['peer']['id'],key)
        data['tables'][i]=json.loads(text)
        assert all(f['roundId']=='round' for f in data['tables'][i]['frames'])
    return data


def pier():
    track=json.loads(gzip.decompress(TAPE.read_bytes()))['after']['records']['a6a']
    frames=[]
    for tick in range(3,len(track)+1,3):
        x,y,z,_,yaw,_,walls=track[tick-1]
        peer=dict(id='a6',team='amber',modelId='fitter',isBot=True,activeSlot=19,deviceKey='m4a4',
                  x=x,y=y,z=z,yaw=yaw,spawnSequence=1,grounded=True,crouching=False,pulseSequence=0,
                  wallContactSequence=walls,activeSkinId='m4a4-base')
        frames.append(dict(ms=tick*1000//60,roundId='round',deviceImpacts=[],samples=[dict(peer=peer)]))
    return dict(mode='pier',steps=[50],frames=frames)


def clock(frames,delays):
    # Thirds of a millisecond keep exact 60 Hz boundaries. Reliable ordered
    # transport can queue snapshots briefly after a late predecessor.
    arrivals=[]
    for i,f in enumerate(frames):
        arrivals.append(max(arrivals[-1]+6 if i else 0,3*(f['ms']+delays[i%len(delays)])))
    events=[(t,i,True) for i,t in enumerate(arrivals)]
    i=0
    for t in range(((arrivals[0]+49)//50)*50,arrivals[-1]+151,50):
        while i+1<len(arrivals) and arrivals[i+1]<=t:
            i+=1
        events.append((t,i,False))
    return sorted(events,key=lambda row:(row[0],not row[2]))


# Record each heading on delivery and on the animation clock. Hash every
# other sampled field so a change to gait, movement or feedback is visible.
REPLAY="""async ({frames,schedules,shots})=>{
 const {RemotePlayers}=await import('/rival-motion.js'),{DeviceImpacts}=await import('/device-impacts.js');
 const out={},photos={};
 for(const [name,events] of Object.entries(schedules)){
   const tracker=new RemotePlayers(),impacts=new DeviceImpacts(),log=[],other=[];
   let players;
   for(const [tick,i,arrived] of events){
     const f=frames[i],time=tick/3+4500;
     if(arrived){
       players=f.samples.map(p=>p.peer);
       const state={phase:'playing',players,deviceImpacts:f.deviceImpacts,roundId:f.roundId};
       tracker.observe(players,'c1',time,impacts.update(state,'c1'),f.roundId);
     }
     const shown=tracker.sample(players,time);
     log.push(shown.map(p=>p.yaw));
     other.push(shown.map(({yaw,snapYaw,...p})=>p));
     for(const [key,s] of Object.entries(shots)){
       if(s[0]===name&&f.ms===s[1]&&arrived===s[2]&&!photos[key]){
         const actor=shown.find(p=>p.id===s[3]);
         photos[key]={time,actor,server:players.find(p=>p.id===s[3]),tick,i,arrived};
       }
     }
   }
   const digest=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(other)));
   out[name]={log,other:Array.from(new Uint8Array(digest),n=>n.toString(16).padStart(2,'0')).join('')};
 }
 return {out,photos};
}"""

PROBE="""async ()=>{
 const {RemotePlayers}=await import('/rival-motion.js');
 const cases={};
 for(const kind of ['bot','pulse','human','legacy','plain','fresh','newRound','release']){
   const tracker=new RemotePlayers();
   const peer={id:'test',isBot:kind!=='human',activeSlot:19,deviceKey:'m4a4',pulseSequence:0,
               spawnSequence:1,x:0,z:0,yaw:0};
   const observe=(x,ms,round=1)=>tracker.observe([x],'c1',ms,[],round);
   const read=(x,ms)=>{
     const {x:pos,yaw,walkPhase,walkAmount,catalogUsePulse}=tracker.sample([x],ms)[0];
     return [pos,yaw,walkPhase,walkAmount,catalogUsePulse];
   };
   observe(peer,0);
   const walk={...peer,yaw:1,x:.30};
   observe(walk,50);
   const target={...walk};
   if(kind!=='legacy')target.snapYaw=!['plain','fresh','newRound'].includes(kind);
   if(kind==='pulse'){target.feedback=1;target.pulseSequence=1}
   if(kind==='fresh')target.spawnSequence++;
   const before=read(walk,60);
   observe(target,60,kind==='newRound'?2:1);
   const now=read(target,60);
   if(kind==='release')observe({...target,snapYaw:false,yaw:1.5},70);
   cases[kind]=[before,now,...[70,95,120].map(ms=>read(target,ms))];
 }
 return cases;
}"""


def replay(page,tables):
    shots={}
    for i,table in enumerate([*tables,pier()]):
        if i==0:
            wanted={'lock':['late',5400,True,'c2'],'first':['late',5400,False,'c2'],'spawn':['burst',7400,True,'a2']}
        elif i==3:
            wanted={'track':['regular',13309,True,'a2']}
        elif i==4:
            wanted={'pier':['burst',2750,False,'a6']}
        else:
            wanted={}
        frames=table['frames']
        schedules={name:clock(frames,delays) for name,delays in DELAYS.items()}
        result=page.evaluate(REPLAY,dict(frames=frames,schedules=schedules,shots=wanted))
        assert result['photos'].keys()==wanted.keys(),(i,result['photos'].keys())
        shots.update(result['photos'])
        table['measurements']=result['out']
        if i==4:
            tables.append(table)
    return shots


def capture(url,folder,server):
    from playwright.sync_api import sync_playwright
    from breakwater_views import OPEN,LOAD,VERIFY,DRAW,player,save as save_picture
    data=normalize(folder)
    assert digest(server/'PrismYard.Server.dll')==data['assembly']
    hashes=data['served']={}
    for name in ('rival-motion.js','device-impacts.js','arena.js','world-renderer.js','depot-renderer.js'):
        content=urlopen(url+'/'+name,timeout=8).read()
        hashes[name]=sha256(content).hexdigest()
        assert hashes[name]==digest(server/'wwwroot'/name)
    errors=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        data['chrome']=browser.version
        page=browser.new_page(viewport=dict(width=640,height=360))
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url+'/health')
        page.evaluate(OPEN)
        assert page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'harbor')==data['mapRevision']
        data['probe']=page.evaluate(PROBE)
        shots=data['shots']=replay(page,data['tables'])
        for name,shot in shots.items():
            x,z=CAMERAS[name]
            assert page.evaluate(VERIFY,[[x,0,z]])==[True]
            actor=shot['actor']
            camera=player('a1' if actor['team']=='cyan' else 'c1',(x,0,z,atan2(actor['x']-x,actor['z']-z)))
            shot['camera']=camera
            scene=dict(camera=camera,actors=[actor],timeMs=shot['time'],active=True)
            for mode in ('webgl','canvas'):
                output=page.evaluate(ROOT_PROBE.replace('DRAW_FUNCTION',DRAW),dict(q=scene,gpu=mode=='webgl'))
                meta=shot[mode]=dict(roots=output['roots'],pixels=output['count'],strong=output['strong'],
                                      bounds=output['box'],background=output['background'])
                print(name,mode,meta['strong'],meta['bounds'],meta['roots'],flush=True)
                save_picture(folder,mode+'-'+name,output['pixels'],meta)
        # Each run uses a new scene clock. Preserve the independent camera
        # and animation state used for the recorded continuous sweeps.
        page.close()
        page=browser.new_page(viewport=dict(width=640,height=360))
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url+'/health')
        page.evaluate(OPEN)
        assert page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'harbor')==data['mapRevision']
        add_sweep(page,data)
        assert not errors,errors
    (folder/'run.json.gz').write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))


# Both renderers use jointTransform([x, hipsY, z], [0, yaw, 0]). Read its
# actual Float32 root matrix while leaving the constructed array intact.
ROOT_PROBE="""async args=>{
 const actor=args.q.actors[0],roots=[],original=window.Float32Array;
 window.Float32Array=new Proxy(original,{construct(target,params){
   const a=new target(...params);
   if(a.length===16&&a[12]===Math.fround(actor.x)&&a[14]===Math.fround(actor.z)&&a[5]===1&&a[15]===1)
      roots.push(Math.atan2(a[8],a[10]));
   return a;
 }});
 try{return {...await (DRAW_FUNCTION)(args),roots}}
 finally{window.Float32Array=original}
}"""

def angle(a,b):
    return abs(degrees(remainder(a-b,2*pi)))


def describe(series):
    return dict(samples=len(series),delayed=sum(d>1e-7 for d in series),maxDegrees=round(max(series),6))



def interpolation(frames,events,log):
    # Independent shortest-arc reference. Aim, first observation and
    # generation changes cancel any unfinished turn. Repeated yaw on its
    # own does not restart interpolation.
    turns={}
    def at(tick,turn):
        start,origin,target,_=turn
        if tick>=start+150:
            return target
        return origin+atan2(sin(target-origin),cos(target-origin))*(tick-start)/150
    for (tick,i,arrived),angles in zip(events,log,strict=True):
        for s,actual in zip(frames[i]['samples'],angles,strict=True):
            p=s['peer']
            key,target,life=p['id'],p['yaw'],p['spawnSequence']
            if arrived:
                if key=='c1' or key not in turns or turns[key][3]!=life or p.get('snapYaw'):
                    turns[key]=(tick,target,target,life)
                elif turns[key][2]!=target:
                    turns[key]=(tick,at(tick,turns[key]),target,life)
            assert angle(actual,at(tick,turns[key]))<1e-8,(key,i,tick,actual,turns[key])


def add_sweep(page,data):
    table=data['tables'][-1]
    frames=table['frames']
    data['sweep']=sweep.capture(page,frames,clock(frames,DELAYS['burst']))


def sweep_summary(data):
    table=data['tables'][-1]
    frames=table['frames']
    log=table['measurements']['burst']['log']
    events=clock(frames,DELAYS['burst'])
    report=sweep.summarize(data['sweep'],events,log)
    trials={key:sweep.cap_trial(frames,clock(frames,delays),table['measurements'][key]['log'])
            for key,delays in DELAYS.items()}
    return dict(windows=report,renderedPairs=2*len(data['sweep']),trials=trials)

def inspect_room(table,events,log,series,updated):
    frames=table['frames']
    acquired={}
    for (tick,i,arrival),display in zip(events,log,strict=True):
        f=frames[i]
        assert len(display)==len(f['samples'])==4 and tick>=3*f['ms']
        for j,s in enumerate(f['samples']):
            p=s['peer']
            assert p['id']==KEYS[j] and p['isBot']==bool(j)
            error=angle(display[j],p['yaw'])
            if updated:
                assert p['snapYaw'] is s['aiming']
            else:
                assert 'snapYaw' not in p
            if not j:
                assert not s['aiming'] and not error
                continue
            if s['aiming']:
                assert s['current'] and p['yaw']==s['yaw']
                if updated:
                    assert not error
                series['tracking' if arrival else 'painted'].append(error)
            if not arrival:
                continue
            if not s['current']:
                series['expired'].append(error)
                assert not s['aiming']
            if not i:
                continue
            prev=frames[i-1]['samples'][j]
            if p['spawnSequence']!=prev['peer']['spawnSequence']:
                assert not error and p['yaw']==s['yaw']
                series['spawn'].append(error)
                acquired.pop(j,None)
            elif s['aiming'] and not prev['aiming']:
                series['acquired'].append(error)
                acquired[j]=f['ms']
            elif not s['aiming']:
                acquired.pop(j,None)
            if p['pulseSequence']>prev['peer']['pulseSequence']:
                assert s['aiming']
                series['pulse'].append(error)
                if j in acquired:
                    series['firstPulse'].append(error)
                    series['waitMs'].append(f['ms']-acquired.pop(j))


def inspect_pier(table):
    frames=table['frames']
    assert frames==pier()['frames']
    source=[f['samples'][0]['peer']['yaw'] for f in frames]
    def largest(values):
        return round(max(angle(x,y) for x,y in zip(values,values[1:])),6)
    summary=dict(packets=len(source),serverPeakDegrees=largest(source))
    for name,delays in DELAYS.items():
        log=table['measurements'][name]['log']
        actual,server,arrivals=[],[],[]
        for (tick,i,arrived),(yaw,) in zip(clock(frames,delays),log,strict=True):
            if arrived:
                arrivals.append(tick)
            else:
                actual.append(yaw)
                server.append(source[i])
        assert actual[-1]==source[-1]
        summary[name]=dict(frames=len(actual),longestGapMs=max(y-x for x,y in zip(arrivals,arrivals[1:]))//3,
                           screenPeakDegrees=largest(actual),latestPeakDegrees=largest(server),
                           worstLagDegrees=round(max(map(angle,actual,server)),6))
    return summary


def summarize(data,updated):
    assert len(data['tables'])==5
    for table in data['tables']:
        for name,delays in DELAYS.items():
            interpolation(table['frames'],clock(table['frames'],delays),table['measurements'][name]['log'])
    summary={}
    for name,delays in DELAYS.items():
        rows=defaultdict(list)
        frames=packets=0
        for room in data['tables'][:-1]:
            events=clock(room['frames'],delays)
            inspect_room(room,events,room['measurements'][name]['log'],rows,updated)
            packets+=len(room['frames'])
            frames+=len(events)-len(room['frames'])
        wait=rows.pop('waitMs')
        assert packets==1115 and len(rows['acquired'])==50 and len(rows['spawn'])==11
        assert len(rows['expired'])==11 and min(wait)>=600
        assert all(abs(v)<1e-10 for v in rows['spawn'])
        summary[name]=dict(states=packets,frames=frames,minFirstMs=min(wait),maxFirstMs=max(wait),
                           **{k:describe(v) for k,v in rows.items()})
    summary['pier']=inspect_pier(data['tables'][-1])
    return summary


def compare_inputs(a,b):
    # Strip only the new boolean from a copy of each public packet. This
    # includes long uses, impacts, spawn counters, gear and positions.
    assert a['chrome']==b['chrome'] and a['mapRevision']==b['mapRevision']
    assert a['assembly']!=b['assembly']
    assert [k for k,v in a['served'].items() if b['served'][k]!=v]==['rival-motion.js']
    for x,y in zip(a['tables'],b['tables'],strict=True):
        assert x['mode']==y['mode'] and x['steps']==y['steps']
        for f,g in zip(x['frames'],y['frames'],strict=True):
            cleaned=json.loads(json.dumps(g))
            for s in cleaned['samples']:
                s['peer'].pop('snapYaw',None)
            assert f==cleaned,(x['mode'],f['ms'])
        for name in DELAYS:
            assert x['measurements'][name]['other']==y['measurements'][name]['other']
    assert a['tables'][-1]==b['tables'][-1] and a['sweep']==b['sweep']
    for kind,old in a['probe'].items():
        new=b['probe'][kind]
        if kind in ('pulse','bot','release'):
            assert new[0]==old[0] and old[1][1]==.2 and new[1][1]==1
            assert new[1][0]==old[1][0]==.06
            for before,after in zip(old,new,strict=True):
                assert before[:1]+before[2:]==after[:1]+after[2:]
            if kind=='pulse':
                assert new[1][-1]==1
            if kind=='release':
                assert [v[1] for v in new[2:]]==[1,1.25,1.5]
        else:
            assert old==new
            assert new[1][1]==(1 if kind in ('fresh','newRound') else .2)


def compare_photos(data):
    photos,headings={},{}
    for name in CAMERAS:
        old,new=[data[tag]['shots'][name] for tag in TAGS]
        assert old['time']==new['time'] and old['camera']==new['camera']
        assert old['actor']=={k:(old['actor']['yaw'] if k=='yaw' else v) for k,v in new['actor'].items() if k!='snapYaw'}
        assert new['actor']['yaw']==new['server']['yaw'] or name=='pier'
        headings[name]=dict(deliveryMs=round(new['time']-4500,3),serverYaw=round(degrees(new['server']['yaw']),5))
        for mode in ('webgl','canvas'):
            filename=mode+'-'+name+'.webp'
            assert old[mode]['background']==new[mode]['background']
            hashes=photos[filename]={}
            for tag,shot in zip(TAGS,(old,new)):
                meta=shot[mode]
                left,top,right,bottom=meta['bounds']
                assert 0<left<right<640 and 0<top<bottom<360 and meta['strong']>2500
                roots=meta['roots']
                assert len(roots)==1 and angle(roots[0],shot['actor']['yaw'])<.00001
                assert headings[name].setdefault(tag,round(degrees(roots[0]),5))==round(degrees(roots[0]),5)
                path=OUT/(tag+'-'+filename)
                hashes[tag]=digest(path)
                assert hashes[tag]==meta['sha256']
            assert (hashes['before']==hashes['after'])==(name in ('pier','spawn'))
    return photos,headings


def archive(work=None):
    data,books={},{}
    if work:
        OUT.mkdir(exist_ok=True,parents=True)
    for tag in TAGS:
        path=OUT/(tag+'-delivery.json.gz')
        if work:
            shutil.copyfile(work/tag/'run.json.gz',path)
        books[tag]=digest(path)
        data[tag]=json.loads(gzip.decompress(path.read_bytes()))
        if work:
            for image in (work/tag).glob('*.webp'):
                shutil.copyfile(image,OUT/(tag+'-'+image.name))
    report={tag:summarize(data[tag],tag=='after') for tag in TAGS}
    compare_inputs(*data.values())
    photos,headings=compare_photos(data)
    result=dict(tape=digest(TAPE),sweep=sweep_summary(data["after"]),records=books,delays=DELAYS,headings=headings,photos=photos,**report)
    path=OUT/'delivery.json'
    if work:
        save(path,result)
    assert json.loads(path.read_bytes())==result
    print(len(photos),'verified photo pairs')
    print('Before',report['before']['regular'])
    print('After',report['after']['regular'])
    print('Walking',report['after']['pier'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=(*TAGS,'seal','verify'))
    parser.add_argument('--url')
    parser.add_argument('--server',type=Path)
    parser.add_argument('--work',type=Path,default=WORK)
    args=parser.parse_args()
    if args.command in TAGS:
        latest=args.command=='after'
        server=args.server or Path('.local-check')/('waypane-live' if latest else 'kilnrest-release')
        folder=args.work/args.command
        folder.mkdir(exist_ok=True,parents=True)
        native(server,folder)
        url=args.url or 'http://127.0.0.1:'+('7304' if latest else '5081')
        capture(url.rstrip('/'),folder,server)
    else:
        archive(args.work if args.command=='seal' else None)
