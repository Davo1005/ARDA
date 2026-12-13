import { device, jewel, slab } from "./forms.js";

const art=device("orbit-fan",{skinPanel:"#e88a50", flame:"#f4b862", spine:"#65424c", pearl:"#ffdb9e"});
const part=art.mesh;
slab(part,[[-0.042,-0.067],[0.014,-0.072],[0.065,0.092],[0.002,0.115]],0.069,"spine","flame");
const hub=[0.041,0.096];
for(let i=0;i<5;i++) {
  const a=(-0.86+i*0.425), span=0.171, length=0.251+0.025*Math.cos(a);
  const point=(angle,r)=>[hub[0]+Math.sin(angle)*r,hub[1]+Math.cos(angle)*r];
  slab(part,[point(a-0.08,0.039),point(a-span,length*0.89),point(a,length),
    point(a+span,length*0.94),point(a+0.08,0.039)],0.024,i%2 ? "flame" : "skinPanel","spine",i*0.004);
  slab(part,[point(a-0.025,0.035),point(a-0.012,length*0.96),point(a+0.012,length*0.96),point(a+0.025,0.035)],
    0.044,"pearl","spine",i*0.004);
}
jewel(part,[[0.005,0.1],[0.04,0.139],[0.082,0.099],[0.045,0.059]],0.052,"pearl","flame");
export default art;
