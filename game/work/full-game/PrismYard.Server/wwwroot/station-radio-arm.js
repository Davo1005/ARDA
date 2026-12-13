const difference = (a,b) => a.map((value,i) => value-b[i]);
const dot = (a,b) => a.reduce((sum,value,i) => sum+value*b[i],0);
const cross = ([x,y,z],[u,v,w]) => [y*w-z*v,z*u-x*w,x*v-y*u];
function unit(v) {
  const length=Math.hypot(...v);
  return v.map(value=>value/length);
}

// The right hand and its attached device share one joint. The station supplies
// the replacement glove and radio for this actor in the same frame.
export function sceneDrawsHand(actor,joint) {
  return actor.radioInHand === true && joint.id === 'handR';
}

// The crew mesh's sleeve runs down local Y. Connect both ends even when
// the passenger scene extends the radio a little beyond the normal reach.
function sleeveMatrix(origin,end,length,forward) {
  const span=difference(origin,end);
  const y=unit(span);
  const reference=Math.abs(dot(y,forward))>.99 ? [0,1,0] : forward;
  const x=unit(cross(y,reference));
  return new Float32Array([...x,0,...span.map(value=>value/length),0,...cross(x,y),0,...origin,1]);
}

export function poseStationRadioArm(joints,matrices,wrist,yaw) {
  if (!wrist || wrist.length!==3 || !wrist.every(Number.isFinite)) return;
  const upper=joints.findIndex(joint=>joint.id==='upperArmR');
  const lower=joints.findIndex(joint=>joint.id==='forearmR');
  const hand=joints.findIndex(joint=>joint.id==='handR');
  const shoulder=Array.from(matrices[upper].subarray(12,15));
  const upperLength=Math.hypot(...joints[lower].pivot);
  const lowerLength=Math.hypot(...joints[hand].pivot);
  const span=difference(wrist,shoulder);
  const reach=Math.hypot(...span);
  if (reach<.0001) return;
  const axis=unit(span);
  const forward=[Math.sin(yaw),0,Math.cos(yaw)];
  const outside=[Math.cos(yaw),-.8,-Math.sin(yaw)];
  const pole=Math.abs(dot(axis,unit(outside)))>.99 ? forward : outside;
  const bend=unit(pole.map((value,i)=>value-axis[i]*dot(pole,axis)));
  const nominal=Math.max(Math.abs(upperLength-lowerLength)+.0001,Math.min(reach,upperLength+lowerLength));
  const along=(upperLength**2-lowerLength**2+nominal**2)/(2*nominal);
  const rise=Math.sqrt(Math.max(0,upperLength**2-along**2));
  const elbow=shoulder.map((value,i)=>value+axis[i]*along*reach/nominal+bend[i]*rise);
  matrices[upper]=sleeveMatrix(shoulder,elbow,upperLength,forward);
  matrices[lower]=sleeveMatrix(elbow,wrist,lowerLength,forward);
  matrices[hand].set(wrist,12);
}
