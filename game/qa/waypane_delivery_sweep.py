"""Measure two visible runs of delayed A6 movement through the shipped rig."""
from math import atan2, degrees, remainder, tau

WINDOWS=((10,30,-8.16,10.7,-11.8,12.8),(150,170,-13.8,6.3,-10.65,9.25))

# Replay the same production tracker. Stop after the second window and
# request both compiled actor paths for every 60 Hz sample in each window.
SAMPLE="""async ({frames,events,windows})=>{
 const {RemotePlayers}=await import('/rival-motion.js');
 const remote=new RemotePlayers(),poses=[];
 let players;
 for(const [tick,i,arrived] of events){
   const time=tick/3+4500;
   if(arrived){
     players=frames[i].samples.map(s=>s.peer);
     remote.observe(players,'c1',time,[],'round');
   }else if(windows.some(([start,end])=>tick>=start*50&&tick<=end*50)){
     const [actor]=remote.sample(players,time);
     poses.push({frame:tick/50,time,source:i,actor});
   }
 }
 return poses;
}"""

RENDER="""async ({scenes,gpu})=>{
 const {depot,canvas}=view,shots=[];
 const roots=[],original=window.Float32Array;
 let actor;
 const draw=(q,occupied)=>{
   view.render(q.camera,occupied?[actor]:[],q.camera.yaw,q.timeMs,true,[],[],[],null);
   if(depot.gl.getError()||Boolean(view.software)===gpu||canvas.width!==640||canvas.height!==360)
     throw Error('Wrong renderer');
   return view.ctx.getImageData(0,0,640,360).data;
 };
 try{
   view.depot=gpu?depot:null;
   view.software=null;
   view.movement.reset();
   depot.lastView=null;
   window.Float32Array=new Proxy(original,{construct(target,args){
     const a=new target(...args);
     if(a.length===16&&a[12]===Math.fround(actor.x)&&a[14]===Math.fround(actor.z)&&a[5]===1&&a[15]===1)
       roots.push(Math.atan2(a[8],a[10]));
     return a;
   }});
   for(const q of scenes){
     actor=q.actor;
     roots.length=0;
     const clean=draw(q,false),picture=draw(q,true);
     let strong=0;
     for(let i=0;i<clean.length;i+=4){
       if(Math.max(...[0,1,2].map(j=>Math.abs(clean[i+j]-picture[i+j])))>=32)strong++;
     }
     if(roots.length!==1||strong<2000)throw Error('Unexpected rig or missing actor '+JSON.stringify({strong,roots}));
     const hash=await crypto.subtle.digest('SHA-256',picture);
     shots.push({yaw:roots[0],strong,sha256:Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('')});
   }
 }finally{view.depot=depot;window.Float32Array=original}
 return shots;
}"""


def capture(page,frames,events):
    from breakwater_views import player,VERIFY
    poses=page.evaluate(SAMPLE,dict(frames=frames,events=events,windows=WINDOWS))
    data=[]
    for start,end,x,z,aim_x,aim_z in WINDOWS:
        camera=player('c1',(x,0,z,atan2(aim_x-x,aim_z-z)))
        assert page.evaluate(VERIFY,[[x,0,z]])==[True]
        rows=[p for p in poses if start<=p['frame']<=end]
        assert len(rows)==end-start+1
        scenes=[dict(camera=camera,timeMs=p['time'],actor=p['actor'])for p in rows]
        for backend in ('webgl','canvas'):
            images=page.evaluate(RENDER,dict(scenes=scenes,gpu=backend=='webgl'))
            for pose,shot in zip(rows,images,strict=True):
                pose[backend]=shot
        data.extend(rows)
    return data


def summarize(sweep,clock,measurements):
    events={tick//50:(source,row[0])for (tick,source,arrived),row in zip(clock,measurements,strict=True)if not arrived}
    assert len(sweep)==42
    summary=[]
    for start,end,*_ in WINDOWS:
        rows=[q for q in sweep if start<=q['frame']<=end]
        assert [q['frame']for q in rows]==list(range(start,end+1))
        for row in rows:
            source,yaw=events[row['frame']]
            assert source==row['source'] and row['actor']['yaw']==yaw
            assert row['webgl']['yaw']==row['canvas']['yaw']
            assert abs(degrees(remainder(row['webgl']['yaw']-yaw,tau)))<.00001
            assert min(row[k]['strong'] for k in ('webgl','canvas'))>2000
        changes=[abs(degrees(remainder(y['webgl']['yaw']-x['webgl']['yaw'],tau))) for x,y in zip(rows,rows[1:])]
        peak=round(max(changes),4)
        summary.append(dict(start=start,end=end,peakDegrees=peak,
                            peakFrames=[start+i+1 for i,s in enumerate(changes) if round(s,4)==peak]))
    return summary


def cap_trial(frames,clock,measurements):
    """Counterfactual only. Limit visible walking yaw on the recorded 60 Hz clock."""
    samples=[(row[0],frames[i]['samples'][0]['peer']['yaw'])
             for (_,i,arrival),row in zip(clock,measurements,strict=True) if not arrival]
    results=[]
    for cap in (None,6,9,12,15,18):
        shown=samples[0][0]
        steps,drift,lag=[],[],[]
        for yaw,target in samples:
            delta=degrees(remainder(yaw-shown,tau))
            step=max(-cap,min(cap,delta)) if cap else delta
            steps.append(abs(step))
            shown=yaw if step==delta else remainder(shown+step*tau/360,tau)
            lag.append(abs(degrees(remainder(target-shown,tau))))
            drift.append(abs(degrees(remainder(yaw-shown,tau))))
        results.append(dict(cap=cap,affected=sum(v>1e-7 for v in drift),peakStep=round(max(steps),3),
                            maxAddedError=round(max(drift),3),p95Lag=round(sorted(lag)[int(.95*len(lag))],3),
                            maxLag=round(max(lag),3),finalLag=round(lag[-1],3)))
    return results
