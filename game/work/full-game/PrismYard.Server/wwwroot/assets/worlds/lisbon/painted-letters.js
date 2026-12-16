import {face} from "../../depot/geometry.js";

const glyphs={
  L:["05 00 40"],M:["00 05 23 45 40"],Z:["05 45 00 40"],
  A:["00 25 40","13 33"],B:["00 05 25 44 43 22 02","22 41 40 00"],
  C:["44 35 15 04 01 10 30 41"],D:["00 05 25 44 41 20 00"],
  G:["44 35 15 04 01 10 40 42 22"],
  E:["45 05 00 40","03 33"],F:["00 05 45","03 33"],I:["05 45","25 20","00 40"],
  J:["15 45","35 31 20 10 01"],N:["00 05 40 45"],O:["10 01 04 15 35 44 41 30 10"],
  P:["00 05 35 44 43 32 02"],R:["00 05 35 44 43 32 02","22 40"],
  S:["44 35 15 04 03 42 41 30 10 01"],T:["05 45","25 20"],
  U:["05 01 10 30 41 45"]," ":[],
  X:["05 40","45 00"],0:["10 01 04 15 35 44 41 30 10"],1:["13 25 20","10 30"],
  2:["04 15 35 44 43 00 40"],4:["45 02 42","35 30"],
  5:["45 05 03 33 42 41 30 10 01"],8:["10 01 02 34 35 15 04 03 41 40 10"],
  ",":["11 10 00"], ":":["23 24","21 22"]
};
// Each brush mark is a flat tapered quad on the painted panel, readable in both renderers.
export function paintLetters(model,text,center,y,z,height,color,back=false){
  const cell=height/5,spacing=cell*5.7,start=center-(text.length*spacing-cell*1.7)/2;
  for(const [i,ch] of [...text].entries())for(const stroke of glyphs[ch]){
    const pts=stroke.split(" ").map(pair=>[start+i*spacing+Number(pair[0])*cell,y+Number(pair[1])*cell]);
    for(let n=1;n<pts.length;n++){
      const [a,b]=[pts[n-1],pts[n]],dx=b[0]-a[0],dy=b[1]-a[1];
      const size=cell*.30/Math.hypot(dx,dy),sx=-dy*size,sy=dx*size;
      const points=[[a[0]-sx,a[1]-sy,z],[a[0]+sx,a[1]+sy,z],[b[0]+sx,b[1]+sy,z],[b[0]-sx,b[1]-sy,z]];
      face(model,color,back?points.map(([x,y,z])=>[2*center-x,y,z]):points);
    }
  }
}
