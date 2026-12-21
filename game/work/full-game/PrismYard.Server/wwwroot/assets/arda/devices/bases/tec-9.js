import { grip, shape } from "./exterior.js";
import { satin, shell, cylinder, blued, matte, guard, paint, pin } from "./rifle-detail.js";

const art=satin("tec-9",{skinPanel:"#383e40",skinTrim:"#535b60",skinFront:"#3c4345",
  bright:"#929a9b",brick:"#a05141"});

// Rounded upper with a shallow pressed recess above the polymer waist.
shell(art,[[-11.76,7.19,13.44,2.74],[-10.95,6.54,14.09,3.14],
  [7.64,6.54,14.09,3.14],[9.7,6.93,13.55,2.81]],"skinPanel","skinTrim","graphite","inset");
cylinder(art,10.28,[[-12.24,3.15],[-11.94,3.75],[-10.33,3.75]],blued,"inset",12);
cylinder(art,10.28,[[-12.49,2.44],[-12.1,2.44]],"rubber","graphite");
paint(art,3.18,[[-4.1,10.21],[-3.28,11.96],[3.93,11.96],[4.76,11.23],
  [4.57,9.71],[-3.22,9.71]],"recess");
paint(art,3.21,[[-3.14,10.17],[-2.5,11.42],[1.49,11.42],[1.51,10.17]],"metal");
paint(art,3.25,[[-2.5,11.18],[-2.34,11.44],[1.33,11.44],[1.42,11.18]],"bright");
for(const z of [-8.7,-7.61,-6.52])
  paint(art,3.21,[[z,9.62],[z+.55,9.62],[z+1.23,11.97],[z+.68,11.97]],"inset");
pin(art,-9.22,8.19,.66,3.21);
pin(art,6.55,8.24,.6,3.21);
shape(art,[[-6.66,12.03],[-5.53,14.11],[-4.31,14.1],[-4.59,12.29]],3.08,"graphite","metal",-3.36);
cylinder(art,13.46,[[-6.31,1.05],[-4.31,1.05]],matte,"inset",10,-4.8);
shape(art,[[-10.12,13.32],[-9.98,15.73],[-8.79,15.73],[-7.51,13.76]],4.25,"oxide","metal");
for(const x of [-1.43,1.43])
  shape(art,[[-9.96,15.55],[-9.9,16.37],[-8.69,16.37],[-8.73,15.37]],1.02,"inset","graphite",x);

shape(art,[[-11.92,6.68],[-11.82,5.52],[-7.02,3.75],[-5.58,2.54],[-.14,3.28],
  [5.44,3.48],[10.45,4.66],[10.46,7.3],[-10.86,7.46]],5.41,"polymer","rubber");
paint(art,2.79,[[-8.61,6.14],[-7.97,5.65],[8.72,5.73],[9.57,6.25]],"graphite");
pin(art,-4.97,5.09,.53,2.83);
pin(art,2.89,5.01,.55,2.8);
paint(art,2.84,[[.89,4.59],[1.55,4.59],[1.55,5.09],[.89,5.09]],"brick");

// The offset palm and straight forward magazine leave an open guard.
grip(art,[[-13.92,-6.12,3.37,2.4],[-13.12,-6.23,3.88,2.66,"rubber"],
  [-11.72,-5.94,3.41,2.45],[-2.17,-3.05,3.12,2.25],[2.9,-2.5,3.65,2.44],
  [4.79,-3.02,4.33,2.65]]);
for(const x of [-2.35,2.35])
  shape(art,[[-8.7,-12],[-3.58,-12],[-.52,-1.34],[-5.27,-1.34]],.43,"inset","rubber",x);
for(let n=0;n<9;n++){
  const z=-7.98+.31*n,y=-11.11+1.05*n;
  paint(art,2.59,[[z,y],[z+3.78,y],[z+3.98,y+.45],[z+.16,y+.45]],"graphite");
}
guard(art,-.57,3.71,6.16);
shape(art,[[4.92,5.69],[10.02,5.51],[12.58,-18.74],[7.67,-18.28]],
  3.92,"graphite","inset");
shape(art,[[7.21,-17.86],[13,-18.32],[12.94,-19.68],[7.18,-19.33]],4.55,"oxide","metal");
shape(art,[[4.19,.24],[11.16,-.32],[10.96,6.16],[4.05,6.31]],5.22,"polymer","oxide");
shape(art,[[3.98,-.38],[11.63,-.73],[11.52,.48],[3.96,.92]],5.59,"inset","graphite");
for(const z of [5.74,8.8]){
  paint(art,2.01,[[z,-1.13],[z+.42,-1.13],[z+2.22,-17.86],[z+1.8,-17.86]],"metal");
}
for(let i=0;i<6;i++)pin(art,8.07+i*.28,-2.17-i*2.57,.39,2.04);

// The elliptical windows have a dark return behind each opening. The inner
// silhouette is visible through them when the artwork turns in the player's view.
const h=10.31;
cylinder(art,h,[[8.44,1.72],[23.92,1.72]],"seam","graphite");
cylinder(art,h,[[8.34,3.82],[9.09,4.09],[10.09,4.09]],matte);
cylinder(art,h,[[21.54,3.81],[22.1,3.81],[22.76,3.2]],blued,"skinFront");
cylinder(art,h,[[22.6,2.12],[23.95,2.12]],"oxide","graphite");
cylinder(art,h,[[23.82,1.34],[24.05,1.34]],"oxide","recess");
const corners=[[-.5,-.5],[0,-.5],[.5,-.5],[.5,0],[.5,.5],[0,.5],[-.5,.5],[-.5,0]];
const sleeve=["graphite","metal","bevel","metal","graphite","oxide","inset","oxide"];
for(let i=0;i<8;i++){
  for(let j=0;j<4;j++){
    const point=(u,v,r)=>{
      const angle=(i+u)*Math.PI/4;
      return art.mesh.vertices.push([.008*r*Math.cos(angle),.008*(h+r*Math.sin(angle)),
        .008*(10.02+2.9*(j+.5+v))])-1;
    };
    const border=corners.map(([u,v])=>point(u,v,3.67));
    const aperture=r=>corners.map(([u,v])=>{
      const length=Math.hypot(u,v);
      return point(.339*u/length,.352*v/length,r);
    });
    const edge=aperture(3.67), shadow=aperture(3.19);
    for(let a=0;a<8;a++){
      const b=(a+1)%8;
      art.mesh.faces.push({material:sleeve[i],indices:[border[a],border[b],edge[b],edge[a]]},
        {material:a===0||a===1?"metal":"recess",indices:[edge[a],edge[b],shadow[b],shadow[a]]});
    }
  }
}
shape(art,[[19.49,13.46],[20.52,15.81],[21.48,15.84],[21.94,13.56]],1.34,"inset","metal");
export default art;
