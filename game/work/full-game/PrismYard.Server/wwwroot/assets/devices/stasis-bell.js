import { box, face } from "../depot/geometry.js";
import { band, device, jewel, slab } from "./forms.js";

const art=device("stasis-bell",{skinPanel:"#758fc6", shade:"#4d507f", frost:"#c7dbed", chime:"#b19fd0"});
const part=art.mesh;
const z=0.083;
const levels=[[0.037,0.149],[0.065,0.167],[0.107,0.126],[0.174,0.106],[0.23,0.091],[0.262,0.052]];
const sides=12;
const rings=levels.map(([y,r])=>Array.from({length:sides},(_,i)=>{
  const a=(i+0.5)*Math.PI*2/sides;
  return [r*Math.sin(a),y,z+r*Math.cos(a)];
}));
for(let j=1;j<rings.length;j++)for(let i=0;i<sides;i++) {
  const k=(i+1)%sides;
  face(part,j===1?"frost":(i%3===0?"shade":"skinPanel"),[rings[j-1][i],rings[j-1][k],rings[j][k],rings[j][i]]);
}
face(part,"chime",rings.at(-1));
band(part,z,0.288,0.046,0.052,0.012,0.028,12,"chime","frost");
box(part,"shade",0,0.075,z,0.019,0.19,0.019);
jewel(part,[[z-0.038,0.0],[z,0.039],[z+0.038,0.0],[z,-0.046]],0.041,"chime","frost");
slab(part,[[-0.133,-0.022],[-0.093,-0.042],[0.018,0.145],[-0.015,0.171]],0.059,"shade","chime");
export default art;
