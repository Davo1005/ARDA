import {getStationPassengerFrame} from "../../mechanics/station-passenger.js";

// Three basis columns and an origin. Preserve the crew rig's X/Y/Z joint
// rotation order while attaching each child to its posed parent.
function transform(pivot, [rx,ry,rz]) {
  const sx = Math.sin(rx), cx = Math.cos(rx), sy = Math.sin(ry), cy = Math.cos(ry);
  const sz = Math.sin(rz), cz = Math.cos(rz);
  return [
    [cy*cz, cx*sz + sx*sy*cz, sx*sz - cx*sy*cz],
    [-cy*sz, cx*cz - sx*sy*sz, sx*cz + cx*sy*sz],
    [sy, -sx*cy, cx*cy], pivot
  ];
}
function place(basis, [x,y,z], translate) {
  return [0,1,2].map(i => basis[0][i]*x + basis[1][i]*y + basis[2][i]*z + (translate ? basis[3][i] : 0));
}

const windowPosition = [6.600,.443649,6.640];
// The porters weave two cream bands into the red wool. Each row follows
// the lapel. The loose fringe trails the turn while the knot stays fixed.
function scarfFaces(torso,time) {
  const red=[197,48,27],cream=[255,240,180];
  const rows=[
    [.414,-.033,.086,.114], [.388,-.046,.096,.139],
    [.343,-.066,.108,.15], [.295,-.078,.114,.154],
    [.275,-.082,.116,.155], [.254,-.085,.118,.156],
    [.234,-.088,.116,.156], [.211,-.09,.114,.155]
  ];
  const faces=[];
  const sway=.012*Math.sin((time-2.1)*4.6)*Math.max(0,Math.min(1,(time-2.1)*2));
  function stitch([y,x,w,z],u) {
    const drape=(.414-y)/.203;
    const fold=.005*Math.sin(2.5*Math.PI*u+.6*drape);
    return place(torso,[x+w*(u-.5)+sway*drape*drape,y+.012*(u-.5)*drape,
      z+fold+.024*(u-.5)],true);
  }
  for(let j=1;j<rows.length;j++){
    const dye=j===4 || j===6 ? cream : red;
    for(let i=0;i<7;i++){
      const a=i/7,b=(i+1)/7;
      const fade=[.77,.84,.96,1,.91,.82,.94][i];
      faces.push({color:dye.map(c=>Math.round(c*fade)),points:[
        stitch(rows[j],a),stitch(rows[j],b),stitch(rows[j-1],b),stitch(rows[j-1],a)
      ]});
    }
  }
  for(let i=0;i<10;i++){
    const a=(i+.15)/10,b=(i+.86)/10,row=rows.at(-1);
    const tip=[.183+.006*Math.sin(i*3),-.093,.119,.154];
    faces.push({color:i%2 ? [186,54,30] : [230,87,40],points:[
      stitch(tip,a),stitch(tip,b),stitch(row,b),stitch(row,a)
    ]});
  }
  return faces;
}

const frames = new Map();
const markedFrames = new Map();
export function passengerFaces(seconds,marked=false) {
  return passengerFrame(seconds,marked).faces;
}

function passengerFrame(seconds,marked) {
  // Hold the final pointing pose. Sampling at 12 Hz also bounds the cache to
  // the three-second gesture regardless of how long someone watches it.
  const tick = Math.round(Math.max(0,Math.min(3.1,seconds))*12);
  const cache=marked ? markedFrames : frames;
  if (cache.has(tick)) return cache.get(tick);
  if (marked) {
    // Reuse the posed portrait, limbs and coat. Never recolour a match frame.
    passengerFrame(tick/12,false);
    const {faces,torso,collar,tail}=frames.get(tick);
    const dressed=faces.slice();
    for(const [index,shade] of collar){
      const light=.60+shade*.042;
      dressed[index]={...faces[index],color:[180,48,29].map(c=>Math.round(c*light))};
    }
    dressed.splice(tail.start,tail.count,...scarfFaces(torso,tick/12));
    const frame={faces:dressed};
    markedFrames.set(tick,frame);
    return frame;
  }
  const time = tick / 12;
  const turn = Math.max(0, Math.min(1, (time - 2.10) / .95));
  const yaw = -Math.PI / 2 + (-.985128 + Math.PI / 2) * turn * turn * (3 - 2 * turn);
  const root = transform(windowPosition,[0,yaw,0]);
  const {model,pose} = getStationPassengerFrame(time);
  const joints = new Map();
  const colors = Object.fromEntries(Object.entries(model.materials).map(([key, paint]) =>
    [key,[1,3,5].map(at => parseInt(paint.color.slice(at,at+2),16))]));
  const faces = [],collar=[],tail={start:0,count:0};
  for (const part of model.parts) {
    const parent = part.parent ? joints.get(part.parent) : root;
    const joint = transform(part.pivot, pose[part.id] ?? [0,0,0])
      .map((column,index) => place(parent,column,index === 3));
    joints.set(part.id,joint);
    const vertices = part.mesh.vertices.map(p => place(joint,p,true));
    for (const face of part.mesh.faces) {
      if(part.id==="torso"){
        if(face.material.startsWith("rib"))collar.push([faces.length,Number(face.material.slice(3))]);
        if(face.material==="scarf" || face.material==="knit"){
          if(!tail.count)tail.start=faces.length;
          tail.count++;
        }
      }
      faces.push({color:colors[face.material],points:face.indices.map(i => vertices[i])});
    }
  }
  const frame={faces,torso:joints.get("torso"),collar,tail};
  frames.set(tick,frame);
  return frame;
}
