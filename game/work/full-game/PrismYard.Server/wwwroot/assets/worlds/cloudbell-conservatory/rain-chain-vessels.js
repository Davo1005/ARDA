import {box,face,mesh,strut} from "../../depot/geometry.js";

export const rainVesselMaterials={
  rainCopper:{color:"#b7774f"},rainCopperShade:{color:"#975f43"},rainCopperLip:{color:"#dfab75"},
  rainOxide:{color:"#64877a"},rainInterior:{color:"#755743"},rainDropLight:{color:"#c1dbd0"},
  rainWater:{color:"#5e8987"},rainWaterShade:{color:"#496d70"},rainStone:{color:"#697f7c"},
  rainStoneShade:{color:"#526b69"},rainCap:{color:"#a2afa2"},rainChisel:{color:"#82948a"}
};

const tau=2*Math.PI,cupX=16.6,cupZ=19.1,bowlLevel=.618;
const cups=[
  {bottom:2.520,top:2.926,radius:.278},
  {bottom:1.828,top:2.238,radius:.292},
  {bottom:1.105,top:1.540,radius:.290}
];
// Free space between the flared rims and necks. The animated drops share the
// physical outlets and the final impact falls on the actual bowl water.
export const rainChainDrops=cups.map((cup,i)=>({
  x:cupX,z:cupZ,top:cup.bottom,bottom:cups[i+1]?.top??bowlLevel
}));

function vessel(m,x,z,profile,metals,spout=false) {
  const n=48;
  const rings=profile.map(([r,y])=>Array.from({length:n},(_,i)=>{
    const a=tau*i/n,k=1-.034*(1+Math.cos(12*a));
    // Lower the two rim sections in line with the bowl's copper outlet.
    const level=spout&&(i===5||i===6)?(y>.58?.58+(y-.58)*.10:y):y;
    return [x+r*k*Math.cos(a),level,z+r*k*Math.sin(a)];
  }));
  for(let j=1;j<rings.length;j++)for(let i=0;i<n;i++){
    const k=(i+1)%n;
    face(m,metals[j-1],[rings[j-1][i],rings[j][i],rings[j][k],rings[j-1][k]]);
  }
}

function disc(m,mat,x,y,z,r) {
  face(m,mat,Array.from({length:48},(_,i)=>[x+r*Math.cos(-tau*i/48),y,z+r*Math.sin(-tau*i/48)]));
}

function link(m,x,y,z,angle,rx,ry) {
  const pos=t=>[x+rx*Math.cos(angle)*Math.cos(t),y+ry*Math.sin(t),z+rx*Math.sin(angle)*Math.cos(t)];
  for(let i=0;i<12;i++)
    strut(m,i<5?"rainCopperLip":"rainOxide",pos(tau*i/12),pos(tau*(i+1)/12),.014);
}

function cupAssembly(m) {
  const x=cupX,z=cupZ;
  // The bearing post and its cantilevered rain arm stay within the square solid
  // under the receiving bowl. The rolled gutter feeds the chain at the tip.
  const px=15.82,pz=19.58;
  box(m,"wetBasalt",px,.15,pz,.34,.30,.34);
  box(m,"patinaDeep",px,1.80,pz,.116,3.00,.116);
  for(const y of [.38,2.51,3.19])box(m,"brass",px,y,pz,.143,.063,.143);
  strut(m,"darkFrame",[px,3.27,pz],[x+.085,3.32,z-.052],.102);
  strut(m,"patina",[px,2.64,pz],[x-.11,3.26,z+.069],.055);
  for(const side of [-1,1])
    strut(m,"rainCopperLip",[px+.030*side,3.311,pz+.049*side],[x+.032*side,3.355,z+.050*side],.025);
  box(m,"rainCopper",x,3.26,z,.091,.12,.109);

  // Alternating oval links are three-dimensional so they don't disappear
  // when the player rounds the bowl. The cup's open neck lets runoff through.
  for(const {bottom,top,radius:r} of cups){
    const profile=[[.046,bottom],[.064,bottom+.031],[.074,bottom+.064],[r*.57,bottom+.143],
      [r*.80,top-.137],[r*.95,top-.056],[r,top-.023],[r,top],[r*.930,top-.004],
      [r*.882,top-.045],[r*.68,top-.11],[.044,bottom+.033]];
    vessel(m,x,z,profile,["rainCopperLip","rainOxide","rainCopperShade","rainCopper","rainCopper",
      "rainOxide","rainCopperLip","rainCopperLip","rainInterior","rainInterior","rainCopperShade"]);
    for(let i=0;i<6;i++){
      const a=tau*(i+.5)/6,at=(u,y)=>[x+u*Math.cos(a),y,z+u*Math.sin(a)];
      strut(m,"rainCopperLip",at(r*.54,bottom+.145),at(r*.904,top-.050),.009);
      if(i%2===0)strut(m,"rainCopperShade",at(r*.935,top-.024),[x,top+.084,z],.013);
    }
  }
  let index=0;
  for(let y=bowlLevel+.094;y<3.26;y+=.105,index++){
    if(cups.some(c=>c.bottom-.030<y&&y<c.top+.068))continue;
    link(m,x,y,z,index%2?.38:Math.PI/2+.38,.044,.066);
  }
  const profile=[[.61,.013],[.68,.044],[.72,.13],[.85,.23],[.942,.45],[.977,.633],
    [1,.689],[1,.731],[.966,.740],[.925,.708],[.892,.627],[.728,.46]];
  vessel(m,x,z,profile,["wetBasalt","wetBasalt","rainOxide","patinaDeep","rainOxide",
    "rainCopper","rainCopperLip","rainCopperLip","rainInterior","rainCopperShade","rainOxide"],true);
  disc(m,"rainWater",x,bowlLevel,z,.879);
  for(let i=0;i<12;i++){
    const a=(i+.5)*tau/12,p=(r,y)=>[x+Math.cos(a)*r,y,z+Math.sin(a)*r];
    strut(m,"patinaLight",p(.753,.163),p(.936,.423),.015);
    strut(m,"patina",p(.936,.423),p(.963,.599),.014);
  }
}

function slab(m,mat,alongX,cross,from,to,bottom,top,width) {
  if(to<=from||top<=bottom)return;
  if(alongX)box(m,mat,(from+to)/2,(bottom+top)/2,cross,to-from,top-bottom,width);
  else box(m,mat,cross,(bottom+top)/2,(from+to)/2,width,top-bottom,to-from);
}

function stoneTank(m,x,z,w,d,height,water,intake,outlet){
  // The low slots are real gaps down to the drain bed. The top courses bridge
  // each slot and both water surfaces lie below their own upstream rill.
  const base=-.100,t=.153;
  function side(alongX,sign,hole) {
    const center=alongX?x:z,span=alongX?w:d,edge=(alongX?z:x)+sign*(alongX?d:w)/2;
    const lo=center-span/2+(alongX?t:0),hi=center+span/2-(alongX?t:0),cross=edge-sign*t/2;
    const run=(mat,a,b,y0,y1,width=t,offset=0)=>slab(m,mat,alongX,cross+sign*offset,a,b,y0,y1,width);
    if(hole===null)run("rainStoneShade",lo,hi,base,height-.085);
    else{
      const half=.148;
      run("rainStoneShade",lo,hole-half,base,height-.085);
      run("rainStoneShade",hole+half,hi,base,height-.085);
      run("rainStoneShade",hole-half,hole+half,.16,height-.085);
      for(const u of [-.085,0,.085])run("patinaDeep",hole+u-.009,hole+u+.009,base,.16,.025,.018);
      run("brass",hole-half-.028,hole+half+.028,.156,.180,t+.006);
    }
    const count=Math.ceil((hi-lo)/.70);
    for(let i=0;i<count;i++){
      const a=lo+i*(hi-lo)/count,b=lo+(i+1)*(hi-lo)/count;
      run(i%3===1?"rainStone":"rainCap",a+.004,b-.004,height-.093,height,t);
      // Split faces show the darker bedding mortar between dressed blocks.
      run(i%2?"rainStone":"rainStoneShade",a+.008,b-.008,.199,height-.104,.011,t*.5-.004);
      run("rainChisel",a+.009,b-.009,height-.143,height-.124,.014,t*.5-.004);
      for(let j=0;j<3;j++){
        const u=a+.15*(j+1)*(b-a),yt=.24+.052*((i+j)%3);
        if(yt<height-.15)run("feldspar",u,u+.030+.007*j,yt,yt+.009,.014,t*.5-.004);
      }
    }
  }
  side(false,-1,null);side(false,1,null);side(true,-1,intake);side(true,1,outlet);
  face(m,"rainWater",[[x-w/2+t,water,z-d/2+t],[x-w/2+t,water,z+d/2-t],
    [x+w/2-t,water,z+d/2-t],[x+w/2-t,water,z-d/2+t]]);
  for(let i=0;i<8;i++){
    const cx=x+(Math.sin(i*2.46)*.32)*w,cz=z+(Math.cos(i*1.71)*.31)*d,s=(i%3+2)*.05;
    face(m,i%3?"wetEdge":"skyGlint",[[cx-s,water+.001,cz],[cx-s*.34,water+.001,cz+.025],
      [cx+s,water+.001,cz+.04],[cx+s*.69,water+.001,cz+.022]]);
  }
  // The pale staff on the inside wall makes the depth of the sunken vessel visible.
  if(d>w){
    const xx=x+w/2-t-.013,cz=z+.41;
    box(m,"seedTile",xx,.39,cz,.022,.83,.138);
    for(let i=0;i<13;i++)box(m,"darkFrame",xx-.015,.046+i*.054,cz-.022,.011,.009,i%3?.045:.089);
  }
}

function outlet(m,a,b,landing,mat) {
  const dx=b[0]-a[0],dz=b[2]-a[2],len=Math.hypot(dx,dz),ux=-dz/len,uz=dx/len;
  const point=(p,across,up)=>[p[0]+ux*across,p[1]+up,p[2]+uz*across];
  const width=.085;
  face(m,mat,[point(a,-width,0),point(a,width,0),point(b,width,0),point(b,-width,0)]);
  for(const sign of [-1,1])strut(m,"rainCopperLip",point(a,sign*width,.016),point(b,sign*width,.016),.024);
  face(m,"wetEdge",[point(a,-.043,.005),point(a,.049,.005),point(b,.042,.006),point(b,-.041,.006)]);
  if(b[1]-landing[1]>.06){
    const curve=t=>[b[0]+(landing[0]-b[0])*t,b[1]+(landing[1]-b[1])*t*t,b[2]+(landing[2]-b[2])*t];
    for(let i=0;i<8;i++){
      const t=i/8,n=(i+1)/8,l=curve(t),r=curve(n),w=.045-.023*t,wn=.045-.023*n;
      face(m,"rainWater",[point(l,-w,0),point(l,w,0),point(r,wn,0),point(r,-wn,0)]);
      strut(m,"rainDropLight",point(l,-w*.43,0),point(r,-wn*.43,0),.007);
    }
  }
}

export function buildRainChainVessels() {
  const m=mesh("cloudbell-rain-chain-vessels");
  cupAssembly(m);
  stoneTank(m,21.3,23.3,2.1,2.7,.90,-.046,20.65,20.78);
  stoneTank(m,17.8,27,4.2,1.15,.47,-.087,18.75,16.12);
  outlet(m,[17.189,.602,19.656],[17.407,.584,19.833],[17.49,-.018,19.90],"rainOxide");
  outlet(m,[20.78,-.046,24.44],[20.78,-.049,24.674],[20.78,-.052,24.70],"patinaDeep");
  return m;
}
