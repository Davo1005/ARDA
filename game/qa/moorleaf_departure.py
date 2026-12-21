"""Replay the first steps of Breakwater bots and measure visible yaw against travel."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from math import atan2, cos, degrees, hypot, sin, tau
from pathlib import Path
import shutil
from urllib.request import urlopen

import moorleaf_departure_trial as trial
import towline_burst as prior
from waypane_delivery import ARCHIVE, DELAYS, TAGS, angle, digest, save, native, normalize, ROOT_PROBE
from waypane_delivery_sweep import RENDER

OUT=ARCHIVE/'moorleaf/departure'
WORK=Path('.local-check/moorleaf-departure')
# Room, player index, first/last 120 Hz frames, camera XZ, two 60 Hz album frames.
VIEWS={'a1':(3,1,1824,1844,9.48,3.57,(916,917)),
       'c2':(3,2,1416,1436,3.14,-17.72,(712,713)),
       'a2':(0,3,752,772,-.31,.8,())}

SAMPLE="""async ({frames,delays,starts,views})=>{
 const {RemotePlayers}=await import('/rival-motion.js'),{DeviceImpacts}=await import('/device-impacts.js');
 const poses={},samples={};
 for(const [name,delay] of Object.entries(delays)){
   const times=[];
   frames.forEach((f,i)=>times.push(Math.max(i?times[i-1]+2:0,f.ms+delay[i%delay.length])));
   const events=times.map((ms,i)=>({ms,i}));
   for(const [i,j] of starts){
      const key=name+'-'+i+'-'+j;
      samples[key]=[];
      for(let dt=0;dt<=200;dt++)events.push({ms:times[i]+dt,key,j});
   }
   if(name==='burst')for(const [seat,[,j,a,b]] of Object.entries(views)){
      poses[seat]=[];
      for(let n=a;n<=b;n++)events.push({ms:n*1000/120,seat,j,n});
   }
   const remote=new RemotePlayers(),impacts=new DeviceImpacts();
   let players;
   for(const {ms,i,seat,n,j,key} of events.sort((a,b)=>a.ms-b.ms)){
      const time=4500+ms;
      if(i!==undefined){
         const f=frames[i];
         players=f.samples.map(s=>s.peer);
         const state={phase:'playing',players,roundId:'round',deviceImpacts:f.deviceImpacts};
         remote.observe(players,'c1',time,impacts.update(state,'c1'),'round');
      }else{
         const actor=remote.sample(players,time)[j];
         if(seat)poses[seat].push({actor,time,n});
         else samples[key].push([actor.x,actor.z,actor.yaw,actor.walkAmount,actor.walkPhase,players[j].yaw]);
      }
   }
 }
 return JSON.stringify({poses,samples});
}"""

LIMITS="""async ()=>{
 const {RemotePlayers}=await import('/rival-motion.js');
 const base={id:'test',isBot:true,snapYaw:false,walkYaw:false,yaw:0,spawnSequence:1,x:0,z:0,
             activeSlot:19,deviceKey:'m4a4',pulseSequence:0};
 function test(kind){
    const remote=new RemotePlayers();
    const initial={...base};
    if(kind==='human')initial.isBot=false;
    if(kind==='legacy')delete initial.walkYaw;
    if(kind==='release')initial.snapYaw=true;
    if(kind==='crossing')initial.yaw=Math.PI-.1;
    const send=(peer,ms,id=1)=>remote.observe([peer],'c1',ms,[],id);
    const read=(peer,ms)=>{
       const {yaw,x,z,walkPhase,walkAmount,catalogUsePulse}=remote.sample([peer],ms)[0];
       return [yaw,x,z,walkPhase,walkAmount,catalogUsePulse];
    };
    send(initial,0);
    const idle={...initial};
    if(kind==='stale')idle.spawnSequence++;
    if(kind==='shift')idle.x=.03;
    if(kind!=='single')send(idle,50);
    const step={...idle,x:.0375,yaw:Math.PI,snapYaw:false,walkYaw:!['other','legacy','idle'].includes(kind)};
    if(kind==='legacy')delete step.walkYaw;
    if(kind==='bad')step.walkYaw=1;
    if(kind==='still')step.x=0;
    if(kind==='crossing')step.yaw=-Math.PI+.1;
    if(kind==='short')step.yaw=Math.PI/2;
    if(kind==='exact')step.yaw=Math.PI*2/3;
    if(kind==='negative')step.yaw=-Math.PI;
    send(step,100);
    const values=[read(step,100),read(step,110)];
    const next={...step,x:.06};
    if(kind==='aim'||kind==='pulse'){next.snapYaw=true;next.walkYaw=false}
    if(kind==='pulse'){next.feedback=1;next.pulseSequence++}
    if(kind==='spawn')next.spawnSequence++;
    if(kind==='noise')next.yaw-=1e-14;
    if(kind==='turn')next.yaw-=.3;
    if(kind==='stop')next.walkYaw=false;
    send(next,110,kind==='round'?2:1);
    for(const ms of [110,125,150,175,200,300])values.push(read(next,ms));
    if(String(read(next,125))!==String(values[3]))throw Error('Repeated read');
    return values;
 }
 const kinds=['regular','negative','aim','pulse','spawn','round','stale','shift','single','release',
              'noise','turn','stop','still','short','exact','crossing','human','legacy','other','bad','idle'];
 return Object.fromEntries(kinds.map(k=>[k,test(k)]));
}"""


def take(url,server,folder):
    from playwright.sync_api import sync_playwright
    from breakwater_views import OPEN,LOAD,VERIFY,DRAW,player,save as save_picture
    data=normalize(folder)
    assert data['assembly']==digest(server/'PrismYard.Server.dll')
    hashes=data['served']={}
    for name in ('rival-motion.js','device-impacts.js','arena.js','world-renderer.js','depot-renderer.js'):
        hashes[name]=digest(server/'wwwroot'/name)
        assert urlopen(url+'/'+name,timeout=10).read()==(server/'wwwroot'/name).read_bytes()
    errors=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        data['chrome']=browser.version
        def fresh():
            page=browser.new_page(viewport=dict(width=640,height=360))
            page.on('pageerror',lambda err:errors.append(str(err)))
            page.goto(url+'/health')
            page.evaluate(OPEN)
            assert page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'harbor')==data['mapRevision']
            return page
        page=fresh()
        prior.replay(page,data,True)
        # The earlier archive already stores the full solo traces. Keep a
        # digest here and compare all records including gait and controls.
        baseline=json.loads(gzip.decompress((prior.OUT/'after-burst.json.gz').read_bytes()))
        for key in ('walks','controls','probe'):
            assert data[key]==baseline[key]
            data[key]=sha256(json.dumps(data[key],separators=(',',':')).encode()).hexdigest()
        del data['shots']
        views=data['poses']={}
        data['limits']=page.evaluate(LIMITS)
        for room,table in enumerate(data['tables']):
            frames=table['frames']
            options=dict(frames=frames,delays=DELAYS,starts=[(i,j)for i,j,_ in trial.departures(frames)],
                         views={k:v for k,v in VIEWS.items()if v[0]==room})
            result=json.loads(page.evaluate(SAMPLE,options))
            views.update(result['poses'])
            table['samples']=result['samples']
        print('Checked solo walks and native inputs',flush=True)
        for seat,rows in views.items():
            _,_,_,_,x,z,marks=VIEWS[seat]
            assert page.evaluate(VERIFY,[[x,0,z]])==[True]
            actor=rows[0]['actor']
            camera=player('a1' if seat=='c2'else 'c1',(x,0,z,atan2(actor['x']-x,actor['z']-z)))
            scenes=[dict(camera=camera,timeMs=row['time'],actor=row['actor'])for row in rows]
            for idx,row in enumerate(rows):
                if not marks or row['n'] not in (2*marks[0],2*marks[1]):
                    continue
                key=seat+('-early' if row['n']==2*marks[0]else '-late')
                q=dict(camera=camera,timeMs=row['time'],actors=[row['actor']],active=True)
                meta=row['photo']=dict(key=key,camera=camera)
                for mode in ('webgl','canvas'):
                    output=page.evaluate(ROOT_PROBE.replace('DRAW_FUNCTION',DRAW),dict(q=q,gpu=mode=='webgl'))
                    rec=meta[mode]=dict(roots=output['roots'],strong=output['strong'],
                                         bounds=output['box'],background=output['background'])
                    print(key,mode,rec['strong'],rec['roots'],flush=True)
                    save_picture(folder,mode+'-'+key,output['pixels'],rec)
            page.close()
            page=fresh()
            for mode in ('webgl','canvas'):
                images=page.evaluate(RENDER,dict(scenes=scenes,gpu=mode=='webgl'))
                for pose,image in zip(rows,images,strict=True):
                    pose[mode]=image
        page.close()
        assert not errors,errors
    save(folder/'varied.json',varied(data,server))
    (folder/'run.json.gz').write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))

def measured(samples):
    assert len(samples)==201
    reverse=distance=0
    for a,b in zip(samples,samples[1:]):
        dx,dz=b[0]-a[0],b[1]-a[1]
        step=1000*hypot(dx,dz)
        distance+=step
        if dx*sin(b[2])+dz*cos(b[2])<0:
            reverse+=step
    lag=[angle(v[2],v[5])for v in samples]
    return dict(reverseMm=round(reverse,3),alignMs=next((i for i,v in enumerate(lag)if v<=5),None),
                peakPerMs=round(max(angle(x[2],y[2])for x,y in zip(samples,samples[1:])),6),
                error50=round(lag[50],5)),round(distance,3)


def inspect_profiles(data):
    results=trial.trial(data['before']['tables'])
    summary=[]
    for idx,cap in enumerate(trial.CAPS):
        vals=[item['cases'][idx] for item in results]
        summary.append(dict(cap=cap,**{k:max(v[k] for v in vals)for k in vals[0]}))
    recordings=[]
    for item in results:
        room,i,j,key=[item[k]for k in ('room','index','slot','schedule')]
        scores={}
        tables=[record['tables'][room]for record in data.values()]
        old,new=[entry['samples'][f'{key}-{i}-{j}'] for entry in tables]
        for x,y in zip(old,new,strict=True):
            assert x[:2]+x[3:]==y[:2]+y[3:]
        for tag,idx,series in (('before',0,old),('after',trial.CAPS.index(2400),new)):
            scores[tag],travel=measured(series)
            assert scores[tag]==item['cases'][idx],(i,key,tag,scores[tag],item['cases'][idx])
        source=tables[0]['frames'][i]
        p=source['samples'][j]['peer']
        recordings.append(dict(room=room,ms=source['ms'],seat=p['id'],clock=key,
                               serverYaw=round(degrees(p['yaw']),6),travelMm=travel,**scores))
    return dict(trials=summary,walks=recordings)


def check_clocks(data):
    before,after=data.values()
    for key in ('mapRevision','chrome','walks','controls','probe'):
        assert before[key]==after[key]
    assert [k for k,v in before['served'].items() if after['served'][k]!=v]==['rival-motion.js']
    baseline=json.loads(gzip.decompress((prior.OUT/'after-burst.json.gz').read_bytes()))
    assert baseline['assembly']==before['assembly'] and baseline['served']==before['served']
    for key in ('walks','controls','probe'):
        assert baseline[key] and sha256(json.dumps(baseline[key],separators=(',',':')).encode()).hexdigest()==before[key]
    clocks={}
    for room,(x,y,base)in enumerate(zip(before['tables'],after['tables'],baseline['tables'],strict=True)):
        for key in ('mode','steps','frames','runs'):
            assert x[key]==base[key]
            if key!='runs':
                assert x[key]==y[key]
        frames=x['frames']
        departures=list(trial.departures(frames))
        starts=[(i,j)for i,j,_ in departures if angle(frames[i]['samples'][j]['peer']['yaw'],
                                                       frames[i-1]['samples'][j]['peer']['yaw'])>120]
        for schedule,delays in DELAYS.items():
            for hz in prior.RATES:
                label=f'{schedule}-{hz}'
                old,new=x['runs'][label],y['runs'][label]
                assert old['other']==new['other']
                events=prior.clock([f['ms']for f in frames],delays,hz)
                received={i:tick for tick,i,arrival in events if arrival}
                counts=clocks.setdefault(label,dict(frames=0,changed=0,tracking=0,spawn=0,lock=0,pulses=0,
                                                   peakBefore=0,peakAfter=0,maxDrift=0))
                previous=None
                for (tick,i,arrival),a,b in zip(events,old['log'],new['log'],strict=True):
                    if not arrival:
                        counts['frames']+=1
                    for j,s in enumerate(frames[i]['samples']):
                        p=s['peer']
                        if p['snapYaw'] or not s['current']:
                            assert a[j]==b[j]==p['yaw']
                        if p['snapYaw'] and not arrival:
                            counts['tracking']+=1
                        if j and arrival and i:
                            earlier=frames[i-1]['samples'][j]
                            if p['spawnSequence']!=earlier['peer']['spawnSequence']:
                                assert a[j]==b[j]==p['yaw']
                                counts['spawn']+=1
                            elif p['snapYaw'] and not earlier['aiming']:
                                counts['lock']+=1
                            if p['pulseSequence']>earlier['peer']['pulseSequence']:
                                assert a[j]==b[j]
                                counts['pulses']+=1
                        startup=any(slot==j and 0<=tick-received[k]<=300 for k,slot in starts)
                        drift=angle(a[j],b[j])
                        if drift>1e-7:
                            assert startup and p['walkYaw'],(room,j,label,tick,i,drift)
                            if not arrival:
                                counts['changed']+=1
                                counts['maxDrift']=max(counts['maxDrift'],drift)
                        if startup and not arrival:
                            for name,series,k in (('peakBefore',a,0),('peakAfter',b,1)):
                                counts[name]=max(counts[name],angle(previous[k][j],series[j]))
                    if not arrival:
                        previous=a,b
                if room==3:
                    assert counts['spawn']==11 and counts['lock']==50 and counts['pulses']==65
                    assert 0<counts['peakAfter']<=2400/hz+1e-6 and counts['peakAfter']<counts['peakBefore']
                    for k in ('peakAfter','peakBefore','maxDrift'):
                        counts[k]=round(counts[k],6)
    return clocks


def boundaries(data):
    old,new=[d['limits']for d in data.values()]
    assert old.keys()==new.keys() and len(old)==22
    headings={}
    for k,v in new.items():
        for a,b in zip(old[k],v,strict=True):
            assert a[1:]==b[1:]
        yaws=headings[k]=[round(degrees(row[0]),5)for row in v]
        if k in ('aim','pulse','round','spawn','stop'):
            assert old[k][2:]==v[2:]
            if k!='stop':
                assert yaws[2]==180
        elif k in ('regular','negative','noise'):
            assert list(map(abs,yaws))==[0,24,24,60,120,180,180,180]
        elif k=='turn':
            assert yaws[:7]==[0,24,24,40.2,67.2,94.2,121.2] and yaws[-1]==round(180-degrees(.3),5)
        else:
            assert old[k]==v
    return headings


def scenes(data):
    photos,headings,sweeps={},{},{}
    for seat,(room,j,start,end,_,_,marks)in VIEWS.items():
        old,new=[d['poses'][seat] for d in data.values()]
        assert len(old)==len(new)==21
        for a,b in zip(old,new,strict=True):
            assert a['time']==b['time'] and a['n']==b['n']
            assert dict(a['actor'],yaw=b['actor']['yaw'])==b['actor']
            if seat=='a2' or a['n']in(start,end):
                assert a==b
        for tag,poses in zip(TAGS,(old,new)):
            assert [p['n']for p in poses]==list(range(start,end+1))
            peaks=sweeps.setdefault(seat,{})[tag]={}
            table=data[tag]['tables'][room]
            times=[f['ms']for f in table['frames']]
            for hz in prior.RATES:
                step=120//hz
                log=table['runs'][f'burst-{hz}']['log']
                reference={tick:angles[j]for (tick,_,arrival),angles in
                           zip(prior.clock(times,DELAYS['burst'],hz),log,strict=True) if not arrival}
                sample=poses[::step]
                for p in sample:
                    assert angle(p['actor']['yaw'],reference[p['n']*25])<1e-7
                peak=max(angle(x['canvas']['yaw'],y['canvas']['yaw'])for x,y in zip(sample,sample[1:]))
                peaks[str(hz)]=round(peak,5)
                if tag=='after':
                    assert peak<=2400/hz+1e-5
            for pose in poses:
                assert pose['actor']['id']==seat and pose['canvas']['yaw']==pose['webgl']['yaw']
                assert min(pose[m]['strong']for m in ('webgl','canvas'))>2000
                assert angle(pose['actor']['yaw'],pose['canvas']['yaw'])<1e-5
                if 'photo' not in pose:
                    continue
                assert pose['n']//2 in marks
                photo=pose['photo']
                key=photo['key']
                headings.setdefault(key,{})[tag]=round(degrees(pose['webgl']['yaw']),5)
                for mode in ('webgl','canvas'):
                    img=photo[mode]
                    assert img['roots']==[pose[mode]['yaw']]
                    left,top,right,bottom=img['bounds']
                    assert 0<left<right<640 and 0<top<bottom<360 and img['strong']>2500
                    assert img['background']==old[pose['n']-start]['photo'][mode]['background']
                    name=mode+'-'+key+'.webp'
                    photos.setdefault(name,{})[tag]=img['sha256']
                    assert digest(OUT/(tag+'-'+name))==img['sha256']
    assert len(photos)==8 and all(p['before']!=p['after'] for p in photos.values())
    return dict(photos=photos,headings=headings,sweeps=sweeps)


def varied(data,server):
    import subprocess
    tables=[dict(frames=q['frames'])for q in data['tables']]
    starts=[[room,i,j]for room,q in enumerate(tables)for i,j,_ in trial.departures(q['frames'])]
    payload=json.dumps(dict(tables=tables,starts=starts,delays=DELAYS['burst'])).encode()
    js=Path(__file__).with_name('moorleaf_departure_clocks.mjs')
    return json.loads(subprocess.check_output(['node',js,server],input=payload))


def varied_results(old,new,data):
    assert len(old)==len(new)==56
    report=[]
    for shift in range(8):
        batch=zip(old[shift*7:shift*7+7],new[shift*7:shift*7+7],strict=True)
        measurements={tag:[]for tag in TAGS}
        for a,b in batch:
            assert a['shift']==b['shift']==shift
            assert {**a,'samples':b['samples']}==b
            for x,y in zip(a['samples'],b['samples'],strict=True):
                assert x[:2]+x[3:]==y[:2]+y[3:]
            for tag,run in zip(TAGS,(a,b)):
                samples=run['samples']
                if not shift:
                    room,i,j=[run[k]for k in ('room','index','slot')]
                    chrome=data[tag]['tables'][room]['samples'][f'burst-{i}-{j}']
                    for v,w in zip(samples,chrome,strict=True):
                        assert all(abs(x-y)<1e-10 for x,y in zip(v,w,strict=True))
                measurements[tag].append(measured(samples)[0])
        result=dict(offset=shift)
        for tag,values in measurements.items():
            unresolved=sum(s['alignMs'] is None for s in values)
            result[tag]=dict(reverseMm=max(v['reverseMm']for v in values),unresolved=unresolved,
                             alignMs=None if unresolved else max(v['alignMs']for v in values))
        report.append(result)
    assert max(q['after']['reverseMm']for q in report)<max(q['before']['reverseMm']for q in report)
    assert all(not q['after']['unresolved']for q in report)
    return report


def archive(work=None):
    data,records={},{}
    if work:
        OUT.mkdir(exist_ok=True,parents=True)
    for tag in TAGS:
        path=OUT/f'{tag}-departure.json.gz'
        if work:
            shutil.copyfile(work/tag/'run.json.gz',path)
            for seat,view in VIEWS.items():
                if view[-1]:
                    for frame in ('early','late'):
                        for mode in ('webgl','canvas'):
                            name=f'{mode}-{seat}-{frame}.webp'
                            shutil.copyfile(work/tag/name,OUT/(tag+'-'+name))
        data[tag]=json.loads(gzip.decompress(path.read_bytes()))
        records[tag]=digest(path)
    extra=OUT/'offsets.json.gz'
    if work:
        rows=[json.loads((work/tag/'varied.json').read_bytes())for tag in TAGS]
        extra.write_bytes(gzip.compress(json.dumps(rows,separators=(',',':')).encode(),mtime=0))
    old,new=json.loads(gzip.decompress(extra.read_bytes()))
    result=dict(records=records,offsets=varied_results(old,new,data),offsetsHash=digest(extra),
                baseline=digest(prior.OUT/'after-burst.json.gz'),delays=DELAYS,
                clocks=check_clocks(data),boundaries=boundaries(data),**inspect_profiles(data),**scenes(data))
    path=OUT/'departure.json'
    if work:
        save(path,result)
    assert json.loads(path.read_bytes())==result
    print('Verified 32 uninterrupted tracks, 4 rooms, 7 departures, 8 image pairs')
    print('Trial maxima',result['trials'])
    print('A1 rendered steps',result['sweeps']['a1'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=(*TAGS,'seal','verify'))
    parser.add_argument('--url')
    parser.add_argument('--server',type=Path)
    parser.add_argument('--work',type=Path,default=WORK)
    args=parser.parse_args()
    if args.command in TAGS:
        modern=args.command=='after'
        server=args.server or Path('.local-check')/('moorleaf-live' if modern else 'towline-live')
        folder=args.work/args.command
        folder.mkdir(exist_ok=True,parents=True)
        native(server,folder)
        url=args.url or 'http://127.0.0.1:'+('7304' if modern else '5081')
        take(url.rstrip('/'),server,folder)
    else:
        archive(args.work if args.command=='seal' else None)
