"""Replay confirmed Breakwater walking turns at independent client refresh rates."""
from argparse import ArgumentParser
import gzip
import json
from math import atan2, cos, degrees, sin, tau
from pathlib import Path
import shutil
from urllib.request import urlopen

import waypane_delivery as prev
from waypane_delivery import DELAYS, TAPE, TAGS, angle, digest, save
from waypane_delivery_sweep import RENDER, WINDOWS

OUT=prev.ARCHIVE/'towline/burst'
ROOT=Path('.local-check/towline-burst')
RATES=(30,60,120)
PHOTOS=(23,24,167,168)
SWEEP=(*range(38,55),*range(326,345))


def tracks():
    records=json.loads(gzip.decompress(TAPE.read_bytes()))['after']['records']
    assert len(records)==32
    result={}
    for key,rows in records.items():
        # Solo approach runs never have opponents. Confirm continuous travel
        # before marking snapshots eligible for the server's walking bit.
        assert rows[0][5]>0 and all(x[5]<y[5] for x,y in zip(rows,rows[1:]))
        assert all(angle(x[4],y[4])<6.00001 for x,y in zip(rows,rows[1:]))
        result[key]=[[x,y,z,yaw,walls]for x,y,z,_,yaw,_,walls in rows[2::3]]
    return result


def clock(times,delays,hz):
    arrivals=[]
    for i,ms in enumerate(times):
        arrivals.append(max(arrivals[-1]+6 if i else 0,3*(ms+delays[i%len(delays)])))
    step=3000//hz
    events=[(t,i,True)for i,t in enumerate(arrivals)]
    i=0
    for tick in range(((arrivals[0]+step-1)//step)*step,arrivals[-1]+151,step):
        while i+1<len(times) and arrivals[i+1]<=tick:
            i+=1
        events.append((tick,i,False))
    return sorted(events,key=lambda row:(row[0],not row[2]))


RUN="""async ({rates,delays,rows,frames,key,modern,marks,extra})=>{
 const {RemotePlayers}=await import('/rival-motion.js'),{DeviceImpacts}=await import('/device-impacts.js');
 const out={},shots={},poses=[];
 const moving=Boolean(rows),viewer=moving?'observer':'c1';
 if(moving)frames=rows.map(([x,y,z,yaw,wallContactSequence],i)=>{
   const p={id:key.slice(0,2),team:key[0]==='a'?'amber':'cyan',isBot:true,modelId:'fitter',
     activeSlot:19,deviceKey:'m4a4',activeSkinId:'m4a4-base',x,y,z,yaw,grounded:true,crouching:false,
     wallContactSequence,spawnSequence:1,pulseSequence:0,snapYaw:false};
   if(modern)p.walkYaw=true;
   if(extra==='human'){p.isBot=false;p.walkYaw=false}
   if(extra==='rest'){p.x=-12;p.z=12.8;p.walkYaw=false}
   return {ms:50*(i+1),samples:[{peer:p}],roundId:'round',deviceImpacts:[]};
 });
 for(const [name,delay] of Object.entries(delays)){
   const times=[];
   frames.forEach((f,i)=>times.push(Math.max(i?times[i-1]+6:0,3*(f.ms+delay[i%delay.length]))));
   for(const hz of rates){
     const remote=new RemotePlayers(),impact=new DeviceImpacts(),log=[],other=[];
     const step=3000/hz;
     let next=0,players;
     function take(t,receive){
       const f=frames[next-1],time=t/3+4500;
       if(receive){
          players=f.samples.map(s=>s.peer);
          const state={phase:'playing',players,roundId:'round',deviceImpacts:f.deviceImpacts};
          remote.observe(players,viewer,time,impact.update(state,viewer),state.roundId);
       }
       const shown=remote.sample(players,time);
       log.push(shown.map(p=>p.yaw));
       other.push(shown.map(({yaw,walkYaw,...p})=>p));
       if(receive)return;
       if(name==='burst'&&key==='a6a'&&hz===120&&!extra&&marks.includes(t/step))
         poses.push({frame:t/step,time,actor:shown[0]});
       if(hz!==60)return;
       if(name==='burst'&&key==='a6a'){
          if(!extra&&[23,24,167,168].includes(t/step))shots[t/step]={time,actor:shown[0]};
          if(extra&&t/step===24)shots[extra]={time,actor:shown[0]};
       }
       if(key==='room0'&&name==='late'&&f.ms===5400&&!shots.aim)shots.aim={time,actor:shown[2]};
       if(key==='room0'&&name==='late'&&f.ms===7400&&!shots.spawn)shots.spawn={time,actor:shown[3]};
     }
     for(let t=Math.ceil(times[0]/step)*step;t<=times.at(-1)+150;t+=step){
       while(next<times.length&&times[next]<=t)take(times[next++],true);
       take(t,false);
     }
     const bytes=new TextEncoder().encode(JSON.stringify(other));
     const hash=await crypto.subtle.digest('SHA-256',bytes);
     out[name+'-'+hz]={log,other:Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('')};
   }
 }
 return JSON.stringify({out,shots,poses});
}"""


# Cross the eligibility boundary while retaining a large outstanding turn.
BOUNDARY="""async ()=>{
 const {RemotePlayers}=await import('/rival-motion.js'),out={};
 const cases=['legacy','otherWorld','human','badFlag','walking','rest','released','fresh','aim','pulse','newRound','wrap'];
 for(const key of cases){
   const track=new RemotePlayers();
   const start={id:'p',x:0,z:0,yaw:0,isBot:true,walkYaw:true,snapYaw:false,spawnSequence:1,
     activeSlot:19,deviceKey:'m4a4',pulseSequence:0};
   if(key==='legacy')delete start.walkYaw;
   if(key==='badFlag')start.walkYaw=1;
   if(key==='otherWorld')start.walkYaw=false;
   if(key==='human')start.isBot=false;
   if(key==='wrap')start.yaw=Math.PI-.04;
   function take(p,ms,round=1){track.observe([p],'c1',ms,[],round)}
   function read(p,ms){
     const {x,z,yaw,walkPhase,walkAmount,catalogUsePulse}=track.sample([p],ms)[0];
     return [yaw,x,z,walkPhase,walkAmount,catalogUsePulse];
   }
   take(start,0);
   const turn={...start,x:.3,yaw:key==='wrap'?-Math.PI+.04:Math.PI/2};
   if(key==='released')turn.walkYaw=false;
   take(turn,100);
   const now=read(turn,110);
   const current={...turn};
   if(key==='fresh')current.spawnSequence++;
   if(key==='rest')current.walkYaw=false;
   if(key==='aim'||key==='pulse'){current.snapYaw=true;current.walkYaw=false}
   if(key==='pulse'){current.pulseSequence++;current.feedback=1}
   take(current,110,key==='newRound'?2:1);
   const samples=[110,125,150,175,184,200].map(t=>read(current,t));
   // A second read and an out-of-order read cannot advance the interpolation.
   const first=read(current,125);
   if(String(first)!==String(samples[1]))throw Error('Stateful sampling');
   out[key]=[now,...samples];
 }
 return out;
}"""


def replay(page,data,modern):
    all_tracks=tracks()
    shots={}
    for key,row in [*all_tracks.items(),*((f'room{i}',None)for i in range(4))]:
        args=dict(key=key,marks=SWEEP,rates=RATES,delays=DELAYS,modern=modern,rows=row)
        if row is None:
            args['frames']=data['tables'][int(key[-1])]['frames']
        result=json.loads(page.evaluate(RUN,args))
        if row is None:
            data['tables'][int(key[-1])]['runs']=result['out']
        else:
            data.setdefault('walks',{})[key]=result['out']
        shots.update(result['shots'])
        if key=='a6a':
            data['poses']=result['poses']
            for control in ('human','rest'):
                ctrl=json.loads(page.evaluate(RUN,dict(args,extra=control,delays={'burst':DELAYS['burst']})))
                shots.update(ctrl['shots'])
                data.setdefault('controls',{})[control]=ctrl['out']
    assert len(shots)==8,shots.keys()
    data['shots']=shots
    data['probe']=page.evaluate(BOUNDARY)


def capture(url,server,folder,modern):
    from playwright.sync_api import sync_playwright
    from breakwater_views import OPEN,LOAD,VERIFY,DRAW,player,save as save_picture
    data=prev.normalize(folder)
    assert data['assembly']==digest(server/'PrismYard.Server.dll')
    hashes=data['served']={}
    for name in ('rival-motion.js','device-impacts.js','arena.js','world-renderer.js','depot-renderer.js'):
        hashes[name]=digest(server/'wwwroot'/name)
        assert urlopen(url+'/'+name,timeout=10).read()==(server/'wwwroot'/name).read_bytes()
    errors=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        data['chrome']=browser.version
        def fresh():
            p=browser.new_page(viewport=dict(width=640,height=360))
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.goto(url+'/health')
            p.evaluate(OPEN)
            assert p.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'harbor')==data['mapRevision']
            return p
        page=fresh()
        replay(page,data,modern)
        print('Sampled 32 approaches and 4 rooms',flush=True)
        def camera(w):
            _,_,x,z,u,v=WINDOWS[w]
            return player('c1',(x,0,z,atan2(u-x,v-z)))
        for key,shot in data['shots'].items():
            actor=shot['actor']
            if key in ('aim','spawn'):
                x,z=prev.CAMERAS['first' if key=='aim' else key]
                eye=player('a1' if actor['team']=='cyan' else 'c1',(x,0,z,atan2(actor['x']-x,actor['z']-z)))
            else:
                eye=camera(int(key in ('167','168')))
            assert page.evaluate(VERIFY,[[eye['x'],0,eye['z']]])==[True]
            shot['camera']=eye
            scene=dict(camera=eye,actors=[actor],timeMs=shot['time'],active=True)
            for mode in ('webgl','canvas'):
                output=page.evaluate(prev.ROOT_PROBE.replace('DRAW_FUNCTION',DRAW),dict(q=scene,gpu=mode=='webgl'))
                meta=shot[mode]=dict(roots=output['roots'],strong=output['strong'],
                                      bounds=output['box'],background=output['background'])
                print(key,mode,meta['strong'],meta['roots'],flush=True)
                save_picture(folder,mode+'-'+key,output['pixels'],meta)
        page.close()
        page=fresh()
        for i in (0,1):
            rows=[p for p in data['poses']if (p['frame']<100)==(i==0)]
            assert rows
            scenes=[dict(camera=camera(i),timeMs=p['time'],actor=p['actor']) for p in rows]
            for mode in ('webgl','canvas'):
                images=page.evaluate(RENDER,dict(scenes=scenes,gpu=mode=='webgl'))
                for pose,image in zip(rows,images,strict=True):
                    pose[mode]=image
        page.close()
        assert not errors,errors
    (folder/'run.json.gz').write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))

class Turn:
    """Independent elapsed-time reference for the short arc between packets."""
    def __init__(self):
        self.generation=None
        self.walk=False
        self.extensions=[]

    def observe(self,ms,yaw,generation=1,walk=False,instant=False):
        if self.generation!=generation or instant:
            self.duration=50
            self.origin=self.target=yaw
            self.at=ms
            self.arc=0
        elif yaw!=self.target:
            self.origin=self.sample(ms)
            self.target=yaw
            self.at=ms
            self.arc=atan2(sin(yaw-self.origin),cos(yaw-self.origin))
            self.duration=max(50,abs(degrees(self.arc))/1.08) if walk and self.walk else 50
            if self.duration>50:
                self.extensions.append(self.duration-50)
        elif not walk:
            self.duration=50
        self.generation=generation
        self.walk=walk

    def sample(self,ms):
        if ms-self.at>=self.duration:
            return self.target
        return self.origin+self.arc*(ms-self.at)/self.duration


def motions(data):
    journeys=tracks()
    result={}
    for name,delays in DELAYS.items():
        for hz in RATES:
            label=f'{name}-{hz}'
            measures={}
            for key,source in journeys.items():
                old,new=[data[tag]['walks'][key][label]for tag in TAGS]
                assert old['other']==new['other'],(label,key)
                if name!='burst':
                    assert old==new
                timeline=clock(range(50,50*len(source)+1,50),delays,hz)
                changes,prior,peak,drift=[],None,[0,0],0
                lag,heading=[[],[]],[Turn(),Turn()]
                for (tick,index,received),(a,),(b,) in zip(timeline,old['log'],new['log'],strict=True):
                    target=source[index][3]
                    for i,current in enumerate((a,b)):
                        if received:
                            heading[i].observe(tick/3,target,walk=bool(i))
                        assert angle(current,heading[i].sample(tick/3))<1e-7,(key,label,index,i)
                        if not received:
                            lag[i].append(angle(current,target))
                            if prior:
                                peak[i]=max(peak[i],angle(current,prior[i]))
                    if not received:
                        prior=(a,b)
                        drift=max(drift,angle(a,b))
                        changes.append(angle(a,b)>1e-7)
                assert peak[1]<=1080/hz+1e-7
                assert angle(heading[1].sample(tick/3+200),source[-1][3])<1e-7
                measures[key]=dict(changes=sum(changes),drift=drift,lag=lag,peak=peak,extra=heading[1].extensions)
            def combined(values):
                values=list(values)
                summary=dict(changed=sum(v['changes']for v in values),affected=sum(bool(v['changes'])for v in values),
                             frames=sum(len(v['lag'][0])for v in values),
                             maxChange=round(max(v['drift']for v in values),6),
                             extended=sum(len(v['extra'])for v in values),
                             maxAddedMs=round(max((max(v['extra'],default=0)for v in values)),6))
                for i,tag in enumerate(TAGS):
                    lag=sorted(v for measure in values for v in measure['lag'][i])
                    summary[tag]=dict(peak=round(max(m['peak'][i]for m in values),6),
                                      worstLag=round(max(lag),6),p95=round(lag[int(.95*len(lag))],6))
                return summary
            result[label]=dict(all=combined(measures.values()),pier=combined([measures['a6a']]))
    return result


def rooms(a,b):
    totals=dict(states=0,human=0,aim=0,lock=0,spawn=0,expired=0,rest=0,walk=0,pulses=0)
    counts={}
    for left,right in zip(a['tables'],b['tables'],strict=True):
        assert left['mode']==right['mode'] and left['steps']==right['steps']
        frames=right['frames']
        totals['states']+=len(frames)
        for i,(old,new) in enumerate(zip(left['frames'],frames,strict=True)):
            cleaned=json.loads(json.dumps(new))
            for j,s in enumerate(cleaned['samples']):
                p=s['peer']
                assert p['snapYaw']==s['aiming']
                walk=p.pop('walkYaw')
                assert walk is (s['isMoving'] and s['current'] and not s['aiming'] and p['isBot'])
                if not j:
                    totals['human']+=1
                    assert not walk and not p['isBot']
                    continue
                totals['expired' if not s['current'] else 'aim' if s['aiming'] else 'walk' if walk else 'rest']+=1
                if i:
                    prior=frames[i-1]['samples'][j]
                    if prior['peer']['spawnSequence']!=p['spawnSequence']:
                        totals['spawn']+=1
                    elif s['aiming'] and not prior['aiming']:
                        totals['lock']+=1
                    if p['pulseSequence']>prior['peer']['pulseSequence']:
                        totals['pulses']+=1
                        assert p['snapYaw']
            assert cleaned==old
        for name,delays in DELAYS.items():
            for hz in RATES:
                label=f'{name}-{hz}'
                old,new=left['runs'][label],right['runs'][label]
                assert old['other']==new['other']
                stats=counts.setdefault(label,dict(frames=0,tracking=0,walkingChanges=0,otherChanges=0,extended=0,maxAddedMs=0))
                timeline=clock([f['ms']for f in frames],delays,hz)
                predictions=[[Turn()for _ in range(4)]for tag in TAGS]
                for (tick,i,arrival),original,updated in zip(timeline,old['log'],new['log'],strict=True):
                    if not arrival:
                        stats['frames']+=1
                    for j,s in enumerate(frames[i]['samples']):
                        p=s['peer']
                        for k,value in enumerate((original[j],updated[j])):
                            model=predictions[k][j]
                            if arrival:
                                model.observe(tick/3,p['yaw'],p['spawnSequence'],k==1 and p['walkYaw'],p['snapYaw'] or not j)
                            assert angle(model.sample(tick/3),value)<1e-7,(label,tick,i,j)
                            if p['snapYaw'] or not s['current']:
                                assert value==p['yaw']
                        if p['snapYaw'] and not arrival:
                            stats['tracking']+=1
                        if angle(original[j],updated[j])>1e-7:
                            stats['walkingChanges' if p['walkYaw'] else 'otherChanges']+=1
                for tracker in predictions[1]:
                    stats['extended']+=len(tracker.extensions)
                    stats['maxAddedMs']=round(max(stats['maxAddedMs'],max(tracker.extensions,default=0)),6)
    assert totals['states']==1115 and totals['lock']==50 and totals['spawn']==11 and totals['pulses']==65
    assert all(not stats['otherChanges']for stats in counts.values())
    assert all(not stats['walkingChanges']for key,stats in counts.items()if not key.startswith('burst-'))
    assert departure(a)==departure(b)
    return dict(**totals,runs=counts,departure=departure(b))



def departure(data):
    # The first step from rest deliberately uses the ordinary 50 ms blend.
    # Preserve the largest 60 Hz example for a separate review.
    room=data['tables'][3]
    frames=room['frames']
    assert room['mode']=='gun-game' and room['steps']==[35,50,37,52]
    start=next(i for i,f in enumerate(frames)if f['ms']==15223)
    previous,current=[frames[index]['samples'][1]for index in (start-1,start)]
    assert not previous['isMoving'] and current['isMoving']
    for sample in (previous,current):
        assert sample['current'] and not sample['aiming'] and sample['peer']['id']=='a1'
    assert current['peer']['spawnSequence']==previous['peer']['spawnSequence']
    report=dict(mode=room['mode'],steps=room['steps'],actor='a1',previousMs=frames[start-1]['ms'],
                sourceMs=frames[start]['ms'],fromDegrees=round(degrees(previous['peer']['yaw']),6),
                toDegrees=round(degrees(current['peer']['yaw']),6),clocks={})
    for hz in RATES:
        timeline=clock([f['ms']for f in frames],DELAYS['burst'],hz)
        shots=[]
        for (tick,i,arrival),values in zip(timeline,room['runs']['burst-'+str(hz)]['log'],strict=True):
            if i==start and arrival:
                report['receivedMs']=tick/3
            if start<=i<=start+1 and not arrival:
                shots.append([round(tick/3,4),round(degrees(values[1]),6)])
        report['clocks'][str(hz)]=shots
    assert abs(report['clocks']['60'][1][1]-report['clocks']['60'][2][1])>59.96
    return report


def boundaries(a,b):
    assert a['controls']==b['controls']
    result={}
    for key,prior in a['probe'].items():
        now=b['probe'][key]
        for r,s in zip(prior,now,strict=True):
            assert r[1:]==s[1:]
        if key in ('walking','fresh','newRound','rest','aim','pulse'):
            assert abs(degrees(now[0][0])-10.8)<1e-8
            if key=='walking':
                assert abs(degrees(now[3][0])-54)<1e-8 and angle(now[-1][0],tau/4)<1e-8
            else:
                assert now[1:]==prior[1:]
                if key!='rest':
                    assert now[1][0]==tau/4
        else:
            assert now==prior,key
        result[key]=[round(degrees(v[0]),4)for v in now]
    return result


def renders(data):
    photos,headings,frames={},{},{}
    for key in data['before']['shots']:
        a,b=[data[tag]['shots'][key]for tag in TAGS]
        assert a['camera']==b['camera'] and a['time']==b['time']
        assert {k:v for k,v in a['actor'].items() if k not in ('yaw','walkYaw')}=={
            k:v for k,v in b['actor'].items() if k not in ('yaw','walkYaw')}
        headings[key]={}
        for mode in ('webgl','canvas'):
            assert a[mode]['background']==b[mode]['background']
            pair={}
            for tag,row in zip(TAGS,(a,b)):
                meta=row[mode]
                l,t,r,bt=meta['bounds']
                assert 0<l<r<640 and 0<t<bt<360 and meta['strong']>3000
                assert len(meta['roots'])==1 and angle(meta['roots'][0],row['actor']['yaw'])<.00001
                value=round(degrees(meta['roots'][0]),6)
                assert headings[key].setdefault(tag,value)==value
                pair[tag]=meta['sha256']
            if key.isnumeric():
                assert pair['before']!=pair['after']
                name=f'{mode}-{key}.webp'
                for tag,sha in pair.items():
                    assert digest(OUT/(tag+'-'+name))==sha
                photos[name]=pair
            else:
                assert pair['before']==pair['after']
    for tag,row in data.items():
        poses=row['poses']
        assert [q['frame']for q in poses]==list(SWEEP)
        for pose in poses:
            assert pose['webgl']['yaw']==pose['canvas']['yaw']
            assert angle(pose['webgl']['yaw'],pose['actor']['yaw'])<.00001
            assert min(pose[m]['strong']for m in ('webgl','canvas'))>2000
        frames[tag]={}
        for hz in RATES:
            rate=120//hz
            test=[p for p in poses if p['frame']%rate==0]
            walk=row['walks']['a6a'][f'burst-{hz}']
            events=clock(range(50,11851,50),DELAYS['burst'],hz)
            timed={tick:sample[0]for (tick,_,arrival),sample in zip(events,walk['log'],strict=True)if not arrival}
            assert all(p['actor']['yaw']==timed[p['frame']*25]for p in test)
            peak=max(angle(y['canvas']['yaw'],x['canvas']['yaw'])for x,y in zip(test,test[1:])
                     if y['frame']-x['frame']==rate)
            frames[tag][str(hz)]=dict(samples=len(test),peakDegrees=round(peak,5))
    return dict(photos=photos,headings=headings,sweeps=frames)


def archive(work=None):
    data,books={},{}
    if work:
        OUT.mkdir(exist_ok=True,parents=True)
    for tag in TAGS:
        path=OUT/f'{tag}-burst.json.gz'
        if work:
            shutil.copyfile(work/tag/'run.json.gz',path)
            for mode in ('webgl','canvas'):
                for frame in PHOTOS:
                    name=f'{mode}-{frame}.webp'
                    shutil.copyfile(work/tag/name,OUT/(tag+'-'+name))
        books[tag]=digest(path)
        data[tag]=json.loads(gzip.decompress(path.read_bytes()))
    a,b=data.values()
    assert a['assembly']!=b['assembly'] and a['mapRevision']==b['mapRevision'] and a['chrome']==b['chrome']
    assert [k for k,v in a['served'].items() if v!=b['served'][k]]==['rival-motion.js']
    result=dict(records=books,tape=digest(TAPE),delays=DELAYS,approaches=motions(data),
                rooms=rooms(a,b),boundaries=boundaries(a,b),**renders(data))
    path=OUT/'burst.json'
    if work:
        save(path,result)
    assert json.loads(path.read_bytes())==result
    print(result['rooms'],result['sweeps'])
    for hz in RATES:
        print(hz,result['approaches'][f'burst-{hz}'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=(*TAGS,'seal','verify'))
    parser.add_argument('--url')
    parser.add_argument('--server',type=Path)
    parser.add_argument('--work',type=Path,default=ROOT)
    args=parser.parse_args()
    if args.command in TAGS:
        modern=args.command=='after'
        server=args.server or Path('.local-check')/('towline-live' if modern else 'waypane-live')
        folder=args.work/args.command
        folder.mkdir(exist_ok=True,parents=True)
        prev.native(server,folder)
        url=args.url or 'http://127.0.0.1:'+('7304' if modern else '5081')
        capture(url.rstrip('/'),server,folder,modern)
    else:
        archive(args.work if args.command=='seal' else None)
