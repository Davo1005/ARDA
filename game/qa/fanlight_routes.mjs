// Executed inside the original Wickglass finite-segment checker by fanlight_routes.py.
// Keep old shaft, solid box, painted foot and new iron frame independently observable.
const frame=model('fanlight-frame');
const faceHits={},focusHits=[],contacts78=[],classes={},byHeight={};
const record=(label,t,p,d,lo,hi,old,bar)=>{
  const xyz=k=>p.map((v,i)=>round(v+k*d[i]));
  const sample=hit=>hit?[hit.face,...xyz(hit.t)]:null;
  const a=xyz(lo),b=xyz(hi);
  contacts78.push([label,t,a,b,sample(old),sample(bar)]);
  const key=Math.floor((a[1]+b[1])*5)/10;
  const group=byHeight[key]??={total:0,old:0,added:0,residual:0};
  group.total++;
  if(old)group.old++;
  else if(bar)group.added++;
  else group.residual++;
};
const complete={any:0,clearHits:0,outside:0,added:0,repeat:0,moving:0,parked:0};
const violations=[];
for(const c of contacts){
  const label='C'+c.cyan+'/A'+c.amber+' '+c.cyanMark+c.amberMark;
  const from=paths['c'+c.cyan+'-'+c.cyanMark],to=paths['a'+c.amber+'-'+c.amberMark];
  for(let t=0;t<=c.throughTick;t++){
    const p=from[t], d=sub(to[t],p), box=interval(p,d,bounds);
    const bar=frame?.hit(p,d), old=lamp.hit(p,d);
    if(bar){
      complete.any++;
      const clear=c.cyanToAmber.some(([a,b])=>a<=t&&t<=b);
      if(clear)complete.clearHits++;
      if(!box)complete.outside++;
      if(clear||!box)violations.push([label,t,bar.face]);
      if(box){
         const key=old?'repeat':'added';
         complete[key]++;
         const face=faceHits[bar.face]??={repeat:0,added:0};
         face[key]++;
      }
    }
    if(box){
      record(label,t,p,d,...box,old,bar);
      const perPair=classes[label]??={shaft:0,added:0,residual:0};
      perPair[old?'shaft':bar?'added':'residual']++;
    }
  }
}
for(const c of focus.assignments)for(const f of c.samples){
  for(const kind of (c.pair==='c8-a6'?['moving','parked']:['moving'])){
    const pose=a=>[a.x,a.torsoY,a.z];
    const p=pose(f.cyan),d=sub(pose(kind==='moving'?f.amber:focus.rosterAtSpawn.a3),p);
    const bar=frame?.hit(p,d),old=lamp.hit(p,d);
    const span=interval(p,d,bounds);
    const clear=kind==='moving'?f.cyanToAmber.pulseReaches:
      parked.cases.find(r=>r.cyanMark===c.cyanMark).samples[f.tick].aimedAtParkedA3.pulseReaches;
    if(bar&&(!span||clear))violations.push([c.pair,kind,c.cyanMark,f.tick,bar.face]);
    complete[kind]++;
    focusHits.push([c.pair,c.cyanMark,kind,f.tick,!!span,old?.face??null,bar?.face??null,clear]);
  }
}
const remaining=total.lanternCrossings-total.combined-complete.added;
// A pulse travels to the first selected cylinder, which can be a bystander.
// The true slope is measured to that body along the original firing heading.
const directed={attempts:0,intended:0,bystander:0,miss:0,blockedByMesh:0,occupiedIntercepts:[]};
for(const c of focus.assignments)for(const f of c.samples)for(const shooter of ['cyan','amber']){
  const source=f[shooter],other=f[shooter==='cyan'?'amber':'cyan'];
  const {aimYaw}=shooter==='cyan'?f.cyanToAmber:f.amberToCyan;
  const [dx,dz]=[Math.sin(aimYaw),Math.cos(aimYaw)];
  for(const room of [f.duel,f.occupied,...Object.values(f.omittedSeats)]){
    directed.attempts++;
    const seat=room[shooter+'Recipient'];
    if(!seat){directed.miss++;continue;}
    const shifted=seat!==other.id;
    const actor=shifted?room.otherRecipientPoses[seat]:other;
    const offset=[actor.x-source.x,actor.z-source.z];
    const centre=dx*offset[0]+dz*offset[1],across=dz*offset[0]-dx*offset[1];
    const entry=centre-Math.sqrt(.45*.45-across*across);
    const chord=f[shooter+'AimBodies'].find(x=>x.body===seat);
    if(!chord.reachableEnemy||!(entry>0)||Math.abs(entry-chord.entryM)>1e-7)
      throw new Error('Invalid occupied pulse distance');
    const p=[source.x,source.torsoY,source.z];
    const d=[entry*dx,(actor.torsoY-source.torsoY)*entry/centre,entry*dz];
    if(lamp.hit(p,d)||marker.hit(p,d)||frame?.hit(p,d))directed.blockedByMesh++;
    if(shifted&&room===f.occupied)
      directed.occupiedIntercepts.push([c.cyanMark,f.tick,source.id,other.id,seat,round(entry),p.map((x,i)=>round(x+d[i]))]);
    directed[shifted?'bystander':'intended']++;
  }
}
const tour=await import(new URL('../frontline-tour.js',root));
const crew=tour.crewView(world,scene),cover=tour.coverView(world,scene),control=tour.machineLog(world,scene);
const panels=tour.platformViews(world,scene,crew,false).slice(1);
const parcel=tour.fieldStory(world,crew,cover,control,panels);
const trail=tour.wickglassStory();
const story={parcel,panels,trail};
const result={story,directed,frame,complete,remaining,background,retainedGeometry,total,parkedChecks,marker,lamp,
  height:height.map(round),probes,violations,faceHits,byHeight,classes,focusHits,contacts78};
console.log(JSON.stringify(result));
