import {box, face, mesh} from "../../depot/geometry.js";
import {glazeYardOutline} from "./glaze-yard-outline.js";

const tones={
  gaGrout:"#877c69",gaAsh:"#c8bda6",gaBuff:"#cdb99a",gaSalt:"#d3c5ad",gaFire:"#b57f60",
  gaBiscuit:"#dbbd91",gaBottle:"#557f73",gaHoney:"#c48c47",gaCobalt:"#40586b",
  gaSlip:"#f1debb",gaIron:"#534b40",gaBronze:"#ba9d74"
};
export const glazeYardMaterials=Object.fromEntries(Object.entries(tones).map(([id,color])=>[id,{color}]));

function floor(m,mat,points,y){
  face(m,mat,points.map(([x,z])=>[x,y,z]));
}
function cutTile(polygon){
  for(let i=0;i<glazeYardOutline.length&&polygon.length;i++){
    const a=glazeYardOutline[i],b=glazeYardOutline[(i+1)%glazeYardOutline.length];
    const signed=([x,z])=>(b[1]-a[1])*(x-a[0])-(b[0]-a[0])*(z-a[1]);
    const next=[];
    for(let j=0;j<polygon.length;j++){
      const p=polygon[j],q=polygon[(j+1)%polygon.length],u=signed(p),v=signed(q);
      if(u>=0)next.push(p);
      if((u>0&&v<0)||(u<0&&v>0)){
        const t=u/(u-v);next.push([p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])]);
      }
    }
    polygon=next;
  }
  return polygon;
}

function paving(m){
  floor(m,"gaGrout",glazeYardOutline,-.026);
  // Hexagonal quarry tiles form an uninterrupted level yard across both public entrances.
  const radius=.49,step=Math.sqrt(3)*radius,tones=["gaAsh","gaBuff","gaAsh","gaSalt","gaBuff","gaAsh","gaSalt"];
  for(let row=0;row<15;row++)for(let col=0;col<14;col++){
    const x=10.8+step*(col+(row%2)*.5),z=18.85+row*radius*1.5;
    const points=Array.from({length:6},(_,i)=>{
      const a=Math.PI/6-i*Math.PI/3;
      return [x+radius*.975*Math.cos(a),z+radius*.975*Math.sin(a)];
    });
    const piece=cutTile(points);
    if(piece.length>=3)floor(m,tones[(row*3+col*5+Math.floor(col/3))%tones.length],piece,-.012);
  }
  function border(a,b){
    const dx=b[0]-a[0],dz=b[1]-a[1],len=Math.hypot(dx,dz),n=Math.ceil(len/.47);
    const at=(t,inset)=>[a[0]+t*dx+inset*dz/len,a[1]+t*dz-inset*dx/len];
    for(let i=0;i<n;i++){
      const l=(i+.021)/n,r=(i+.979)/n;
      floor(m,i%6===0?"gaBiscuit":"gaFire",[at(l,0),at(r,0),at(r,.19),at(l,.19)],-.003);
    }
  }
  for(let i=0;i<glazeYardOutline.length;i++){
    const a=glazeYardOutline[i],b=glazeYardOutline[(i+1)%glazeYardOutline.length];
    if(i===3){border(a,[16.35,28.64]);border([18.95,28.64],b);}
    else if(i===8){border(a,[15.38,19.14]);border([12.83,19.14],b);}
    else border(a,b);
  }
}

// Slab courses follow the change in direction from the existing enamelled cooling walk.
function approach(m){
  function course(a,b){
    const dx=b[0]-a[0],dz=b[1]-a[1],length=Math.hypot(dx,dz),count=Math.ceil(length/.55);
    const at=(t,across)=>[a[0]+t*dx+dz*across/length,a[1]+t*dz-dx*across/length];
    for(let i=0;i<count;i++)for(let j=0;j<3;j++){
      const l=(i+.014)/count,r=(i+.986)/count,n=-.98+j*.66+.015,f=n+.63;
      floor(m,(i+j)%3?"gaBuff":"gaBiscuit",[at(l,n),at(r,n),at(r,f),at(l,f)],-.008);
    }
  }
  course([11.38,17.02],[13.53,19.48]);
  course([17.68,28.51],[17.68,30.42]);

  // An oxide thumbprint and two slip stripes point from the door toward the test pieces.
  function waymark(x,z,yaw){
    const at=(u,v)=>[x+u*Math.cos(yaw)+v*Math.sin(yaw),z-u*Math.sin(yaw)+v*Math.cos(yaw)];
    for(const [v,mat] of [[-.165,"gaHoney"],[.14,"gaBottle"]]){
      floor(m,mat,[at(-.26,v-.12),at(-.26,v),at(0,v+.16),at(0,v+.04)],.039);
      floor(m,mat,[at(0,v+.04),at(0,v+.16),at(.26,v),at(.26,v-.12)],.039);
    }
  }
  waymark(2.25,16,Math.PI/2);waymark(10.75,16.35,.70);waymark(13.58,19.69,.55);
}

const letters={G:["0111","1000","1011","1001","0111"],L:["100","100","100","100","111"],
 A:["010","101","111","101","101"],Z:["111","001","010","100","111"],E:["111","100","110","100","111"],
 Y:["101","101","010","010","010"],R:["110","101","110","101","101"],D:["110","101","101","101","110"]};
function label(m,word,cx,y,z,pitch){
  const glyphs=[...word].map(c=>letters[c]);let x=cx-(glyphs.reduce((n,g)=>n+g[0].length+1,0)-1)*pitch/2;
  for(const glyph of glyphs){
    glyph.forEach((row,i)=>{
      for(const segment of row.matchAll(/1+/g)){
        const l=x+segment.index*pitch,r=l+segment[0].length*pitch,t=y+(2.5-i)*pitch;
        face(m,"gaSlip",[[l,t,z],[r,t,z],[r,t-pitch,z],[l,t-pitch,z]]);
      }
    });
    x+=(glyph[0].length+1)*pitch;
  }
}
function hallMarker(m){
  // A sample of each glaze sits in the inscription beside the north cooling door.
  const x=-2.68,y=1.72;
  box(m,"gaIron",x,y,11.769,1.99,.83,.072);
  box(m,"gaBiscuit",x,y,11.718,1.92,.763,.036);
  box(m,"gaCobalt",x,y,11.691,1.84,.685,.02);
  label(m,"GLAZE",x-.13,y+.15,11.676,.049);
  label(m,"YARD",x-.13,y-.15,11.676,.045);
  for(const [i,mat] of ["gaHoney","gaBottle","gaSlip"].entries()){
    box(m,mat,x-.775,y+.173-i*.167,11.672,.136,.136,.025);
  }
  box(m,"gaSlip",x+.57,y,11.678,.20,.072,.012);
  face(m,"gaSlip",[[x+.67,y+.128,11.674],[x+.824,y,11.674],[x+.67,y-.128,11.674]]);
  for(const u of [-.9,.9])for(const v of [-.343,.343])box(m,"gaBronze",x+u,y+v,11.696,.031,.031,.018);
}

export function buildGlazeYard(){
  const yard=mesh("kiln-glaze-test-yard");
  paving(yard);approach(yard);hallMarker(yard);
  return yard;
}
