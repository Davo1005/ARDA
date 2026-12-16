import {box,face,mesh} from "../../depot/geometry.js";
import {coreGalleryOutline} from "./core-gallery-outline.js";

const colours={cgJoint:"#8f837b",cgCut:"#c1b7a8",cgPale:"#cbbfaf",cgWarm:"#bdab99",
  cgBand:"#a18e7f",cgIron:"#645c55",cgBronze:"#b49167",cgRust:"#a8654e",
  cgSlip:"#ebd9b6",cgDark:"#535656",cgChalk:"#d6caba"};
export const coreGalleryMaterials=Object.fromEntries(Object.entries(colours).map(([id,color])=>[id,{color}]));

function pave(m,mat,points,y){
  face(m,mat,points.map(([x,z])=>[x,y,z]));
}
function rectangle(m,mat,x,z,w,d,y){
  pave(m,mat,[[x-w/2,z-d/2],[x-w/2,z+d/2],[x+w/2,z+d/2],[x+w/2,z-d/2]],y);
}
function disc(m,color,x,z,r,y,n=12){
  pave(m,color,Array.from({length:n},(_,i)=>[x+r*Math.cos(-2*Math.PI*i/n),z+r*Math.sin(-2*Math.PI*i/n)]),y);
}

// Running-bond limestone courses are trimmed to the eight surveyed edges of the apron.
function trim(polygon){
  for(let i=0;i<coreGalleryOutline.length&&polygon.length;i++){
    const a=coreGalleryOutline[i],b=coreGalleryOutline[(i+1)%coreGalleryOutline.length];
    const distance=([x,z])=>(b[1]-a[1])*(x-a[0])-(b[0]-a[0])*(z-a[1]);
    const kept=[];
    for(let j=0;j<polygon.length;j++){
      const p=polygon[j],q=polygon[(j+1)%polygon.length],d=distance(p),e=distance(q);
      if(d>=0)kept.push(p);
      if((d>0&&e<0)||(d<0&&e>0)){
        const t=d/(d-e);kept.push([p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t]);
      }
    }
    polygon=kept;
  }
  return polygon;
}

function apron(m){
  pave(m,"cgJoint",coreGalleryOutline,-.040);
  const tones=["cgCut","cgCut","cgPale","cgWarm","cgPale"];
  for(let row=0;row<10;row++)for(let col=0;col<9;col++){
    const x=-1.27+(row%2)*.96+col*1.92,z=19.61+row*.94;
    const l=x+.013,r=x+1.907,n=z+.012,f=z+.928;
    const stone=trim([[l,n],[l,f],[r,f],[r,n]]);
    if(stone.length>=3)pave(m,tones[(row*7+col*3)%5],stone,-.020);
  }
  // Flat plinth stones lead visitors off the old rose seam and back to the north flats.
  const walk=(a,b,width,count)=>{
    const dx=b[0]-a[0],dz=b[1]-a[1],s=width/(2*Math.hypot(dx,dz));
    const point=(t,side)=>[a[0]+t*dx+side*dz*s,a[1]+t*dz-side*dx*s];
    for(let j=0;j<count;j++){
      const l=(j+.014)/count,r=(j+.986)/count;
      pave(m,j%3?"cgCut":"cgWarm",[point(l,-1),point(r,-1),point(r,1),point(l,1)],-.012);
    }
  };
  walk([12.98,17.43],[11.26,20.40],2.10,6);
  walk([10.55,28.24],[10.61,30.16],1.95,4);
}

function surveyLine(m){
  // The three brass sockets mark the centres of the core stations on one measured baseline.
  const z=20.63;
  rectangle(m,"cgBand",6.6,z,7.92,.31,-.009);
  rectangle(m,"cgBronze",6.6,z,7.84,.033,-.004);
  for(let i=-12;i<=12;i++){
    const x=6.6+i*3.10/10;
    rectangle(m,"cgIron",x,z,i%5===0?.036:.021,i%5===0?.188:.088,.001);
  }
  for(const [i,x] of [3.5,6.6,9.7].entries()){
    disc(m,"cgIron",x,z,.163,.004);disc(m,"cgBronze",x,z,.124,.007);
    for(let j=0;j<=i;j++)rectangle(m,"cgDark",x+(j-i/2)*.055,z,.022,.111,.010);
    rectangle(m,"cgBronze",x,21.17,.032,.72,-.003);
  }
  // Crosshair plugs repeat at the corners, just inside the masonry bevels.
  for(const [x,z] of [[2.33,21.30],[11.81,21.30],[2.70,27.55],[11.46,27.40]]){
    disc(m,"cgIron",x,z,.114,-.007);disc(m,"cgBronze",x,z,.086,-.004);
    rectangle(m,"cgDark",x,z,.113,.013,-.001);rectangle(m,"cgDark",x,z,.013,.113,.0005);
  }
}

function traverseMarks(m){
  // At the fork in the existing salt-bed loop these brass arrows follow the gallery approach.
  function mark(x,z,heading){
    const at=(u,v)=>[x+u*Math.cos(heading)+v*Math.sin(heading),z-u*Math.sin(heading)+v*Math.cos(heading)];
    const layer=(c,w,y)=>pave(m,c,[at(-w,0),at(0,w),at(w,0),at(0,-w)],y);
    layer("cgIron",.53,.031);layer("cgBronze",.468,.034);layer("cgDark",.424,.037);
    pave(m,"cgSlip",[at(-.043,-.232),at(-.043,.087),at(.043,.087),at(.043,-.232)],.040);
    pave(m,"cgSlip",[at(-.14,.065),at(0,.246),at(.14,.065)],.042);
  }
  mark(18,7.44,0);mark(16.09,16,-Math.PI/2);mark(12.41,18.41,-.51);
}

const glyphs={C:["111","100","100","100","111"],O:["111","101","101","101","111"],
  R:["110","101","110","101","101"],E:["111","100","110","100","111"],
  G:["0111","1000","1011","1001","0111"],A:["010","101","111","101","101"],
  L:["100","100","100","100","111"],Y:["101","101","010","010","010"]};
function hallSign(m){
  // Mounted inside the imprint hall. Looking east, the arched exit is to the right.
  const x=11.643,z=7.85,y=1.75;
  const at=(u,v,d)=>[x-d,y+v,z-u];
  const part=(mat,u,v,d,w,h,t)=>box(m,mat,...at(u,v,d),t,h,w);
  part("cgIron",0,0,0,2.10,.90,.128);part("cgBronze",0,0,.076,2.03,.833,.027);
  part("cgDark",0,0,.096,1.96,.766,.019);
  function word(text,offset,pitch){
    const letters=[...text].map(c=>glyphs[c]);let left=-.115-(letters.reduce((a,g)=>a+g[0].length+1,0)-1)*pitch/2;
    for(const letter of letters){
      letter.forEach((row,i)=>{
        for(const run of row.matchAll(/1+/g)){
          const l=left+run.index*pitch,r=l+run[0].length*pitch,t=offset+(2.5-i)*pitch;
          face(m,"cgSlip",[at(l,t,.110),at(r,t,.110),at(r,t-pitch,.110),at(l,t-pitch,.110)]);
        }
      });
      left+=(letter[0].length+1)*pitch;
    }
  }
  word("CORE",.156,.050);word("GALLERY",-.150,.044);
  for(let i=0;i<3;i++){
    const u=-.88+i*.064;
    part("cgChalk",u,.155,.111,.048,.204,.012);
    part("cgRust",u,.110+i*.039,.122,.048,.032,.008);
  }
  part("cgSlip",.654,.070,.111,.263,.045,.008);
  face(m,"cgSlip",[at(.77,.186,.121),at(.913,.069,.121),at(.77,-.047,.121)]);
}

export function buildCoreGallery(){
  const m=mesh("salt-archive-core-gallery");
  apron(m);surveyLine(m);traverseMarks(m);hallSign(m);
  return m;
}
