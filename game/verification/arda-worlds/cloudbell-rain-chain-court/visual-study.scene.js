// Playtest scene for Cloudbell's rain-chain court. Serve in place of the world's scene.js to preview it.
import {box,face,mesh,strut,instance} from '/assets/depot/geometry.js';
import {worldScene as hall} from '/assets/worlds/cloudbell-conservatory/art.js';
import {withLandmark} from '/assets/worlds/cloudbell-conservatory/scenic-detail.js';
const m=mesh('cloudbell-rain-chain-study'), tau=Math.PI*2;
const copper='chainCopper', inside='chainInterior', lip='chainCopperLip';
const floor=(mat,x,z,w,d,y)=>box(m,mat,x,y-.012,z,w,.024,d);
function turned(x,z,profile,metals,ribs=false) {
  const rings=profile.map(([r,y])=>Array.from({length:36},(_,i)=>{
    const a=tau*i/36,k=ribs && i%3===0?.949:1;return [x+r*k*Math.cos(a),y,z+r*k*Math.sin(a)];
  }));
  for(let j=1;j<rings.length;j++)for(let i=0;i<36;i++){
    const n=(i+1)%36;
    face(m,metals[j-1],[rings[j-1][i],rings[j][i],rings[j][n],rings[j-1][n]]);
  }
}
const disc=(mat,x,y,z,r,ry=1)=>face(m,mat,Array.from({length:32},(_,i)=>[x+r*Math.cos(-i*tau/32),y,z+r*ry*Math.sin(-i*tau/32)]));
const hoop=(mat,x,y,z,r,w,alongX)=>{
  const p=(r,a)=>alongX?[x+r*Math.sin(a),y+r*Math.cos(a),z]:[x,y+r*Math.cos(a),z+r*Math.sin(a)];
  for(let i=0;i<16;i++){const a=i*tau/16,b=(i+1)*tau/16;face(m,mat,[p(r-w,a),p(r,a),p(r,b),p(r-w,b)]);}
};
const x=16.6,z=19.1;
turned(x,z,[[.68,.025],[.78,.15],[.98,.63],[1,.715],[.932,.742],[.872,.677],[.68,.46],[.48,.41]],
  ['wetBasalt','patinaDeep',copper,lip,inside,'patinaDeep','wetBasalt'],true);
disc('deepWater',x,.522,z,.738);
for(const r of [.10,.21,.32]){
  const rim=Array.from({length:32},(_,i)=>{const a=tau*i/32;return [x+Math.cos(a)*r,.527,z+Math.sin(a)*r];});
  for(let i=1;i<26;i++){const a=rim[i-1],b=rim[i];strut(m,'skyGlint',a,b,.008);}
}
const px=15.82,pz=19.58;
box(m,'wetBasalt',px,.17,pz,.35,.34,.35);
box(m,'darkFrame',px,1.77,pz,.104,3.24,.104);
strut(m,'patinaDeep',[px,3.30,pz],[x+.17,3.30,z-.08],.088);
strut(m,'patinaDeep',[px,2.63,pz],[x-.12,3.29,z+.07],.044);
for(const [bottom,top,r] of [[1.105,1.543,.29],[1.828,2.240,.292],[2.52,2.926,.278]]){
  turned(x,z,[[.052,bottom],[.084,bottom+.05],[r*.57,bottom+.15],[r*.89,top-.105],[r,top-.024],[r*1.02,top],[r*.89,top-.005],[r*.79,top-.086],[.046,bottom+.027]],
    [lip,copper,copper,copper,lip,lip,inside,inside],true);
  for(const a of [.18,2.27,4.37])strut(m,lip,[x+Math.cos(a)*r*.92,top-.036,z+Math.sin(a)*r*.92],[x,top+.10,z],.015);
}
for(let j=0;j<24;j++){
  const y=.62+j*.113;
  if([[1.10,1.54],[1.83,2.24],[2.52,2.93]].some(([l,h])=>l<y&&y<h))continue;
  hoop(j%2?lip:'patinaDeep',x,y,z,.071,.014,j%2===0);
}
function tank(x,z,w,d,h){
  box(m,'wetBasalt',x,.086,z,w-.06,.172,d-.06);
  const b=.14;
  for(const sign of [-1,1]){
    const xx=x+sign*(w/2-b/2),zz=z+sign*(d/2-b/2);
    box(m,'basalt',xx,h/2,z,b,h,d);
    box(m,'basalt',x,h/2,zz,w-2*b,h,b);
    box(m,'patina',xx+sign*b*.50,h*.65,z,.012,.025,d-.12);
    box(m,'patina',x,h*.65,zz+sign*b*.50,w-.13,.025,.012);
    const n=Math.ceil(d/.64),k=Math.ceil((w-2*b)/.64);
    for(let i=0;i<n;i++)box(m,i%3?'chainCap':'mortar',xx,h-.036,z-d/2+(i+.5)*d/n,b+.028,.074,d/n-.009);
    for(let i=0;i<k;i++)box(m,i%2?'chainCap':'mortar',x-(w-2*b)/2+(i+.5)*(w-2*b)/k,h-.036,zz,(w-2*b)/k-.009,.074,b+.028);
  }
  floor('chainWater',x,z,w-b*2,d-b*2,h-.079);
  for(let j=0;j<5;j++){
    const a=x-w*.32+j*w*.136,c=z-d*.21+Math.cos(j*2)*d*.17;
    face(m,'skyGlint',[[a-.085,h-.062,c],[a+.033,h-.062,c+.032],[a+.22,h-.062,c+.038],[a+.124,h-.062,c+.014]]);
  }
}
tank(21.3,23.3,2.1,2.7,.90);
tank(17.8,27,4.2,1.15,.47);
// Glazed rills are flush with the walking court. The exposed lips indicate the flow.
for(const [a,b] of [[[17.32,19.73],[20.64,21.94]],[[20.83,24.67],[18.75,26.48]]]){
  strut(m,'wetBasalt',[a[0],-.001,a[1]],[b[0],-.001,b[1]],.255,.024);
  strut(m,'skyGlint',[a[0],.011,a[1]],[b[0],.011,b[1]],.125,.007);
}
for(const [u,v,h,dx,dz] of [[17.27,19.71,.665,.22,.19],[20.82,24.56,.776,-.04,.147],[16.12,27.48,.356,0,.14]]){
  strut(m,'patinaDeep',[u,h,v],[u+dx,h-.018,v+dz],.164,.064);
  strut(m,'skyGlint',[u+dx,h-.035,v+dz],[u+dx*1.38,.05,v+dz*1.38],.044,.019);
}
const materials={...hall.materials,chainWater:{color:'#668f8c'},chainCap:{color:'#91a39a'},chainCopper:{color:'#ad7150'},chainInterior:{color:'#654c3d'},chainCopperLip:{color:'#d29b69'}};
export const worldScene=withLandmark({...hall,materials,meshes:[...hall.meshes,m],instances:[...hall.instances,instance(m.id,0,0,0)]});
