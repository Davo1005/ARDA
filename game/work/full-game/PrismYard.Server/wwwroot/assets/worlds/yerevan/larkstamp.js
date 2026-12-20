import {box} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// Two stamps from one kiln. The bird takes a seed past the mechanical eye.
// Use the same glazes on the end grain, the low tiles and the tall panel.
const night="lkNight", blue="lkCobalt", deep="lkLake", jade="lkAqua", ice="lkGlass";
const gold="lkSun", clay="lkClay", red="lkRed", white="lkSlip", wine="lkShade";
export const stampGlazes=Object.fromEntries(Object.entries({
  [night]:"#141735",[blue]:"#243467",[deep]:"#126877",[jade]:"#27d2c3",[ice]:"#9ff5ed",
  [gold]:"#ffbf42",[clay]:"#f67938",[red]:"#e53432",[white]:"#fff7d6",[wine]:"#832241"
}).map(([name,color])=>[name,{color}]));

// Millimetres as seen from outside. Only remove the plaster inside the
// printed rectangles. The original edge, stamped jar and sill stay in place.
function inlay(m,width,height,world,tiles,depth=14){
  const skin=panel(m,([u,v])=>world(u,v,0),-1);
  let cursor=-width/2;
  function stone(a,b,y,h){
    if(b>a && h>0)skin.rect("districtRose",(a+b)/2,y+h/2,0,b-a,h);
  }
  for(const [x,y,w,h,draw] of tiles.sort((a,b)=>a[0]-b[0])){
    const l=x-w/2,r=x+w/2;
    stone(cursor,l,0,height);
    stone(l,r,0,y-h/2);
    stone(l,r,y+h/2,height-y-h/2);
    cursor=r;
    const rim=panel(m,([u,v,d])=>world(x+u,y+v,d),-1);
    const corners=[[-1,-1],[-1,1],[1,1],[1,-1]];
    const ring=(k,d)=>corners.map(([u,v])=>[u*(w/2-k),v*(h/2-k),d]);
    const outer=ring(0,0),inner=ring(17,-depth);
    for(let i=0;i<4;i++){
      const j=(i+1)%4;
      rim.patch(i<2?gold:clay,[outer[i],outer[j],inner[j],inner[i]]);
    }
    rim.patch(night,inner);
    const p=panel(m,([u,v,k])=>world(x+u,y+v,depth*(k/20-1)),-1);
    draw(p);
  }
  stone(cursor,width/2,0,height);
}

function star(p,x,y,r,h){
  for(const k of [-1,1])p.patch(white,[[x-r,y,h],[x,y+k*r*1.45,h],[x+r,y,h]]);
}

function flight(p,x,y,s,dir){
  const point=([u,v],k)=>[x+dir*s*u,y+s*v,k];
  const cut=(mat,k,...pts)=>p.patch(mat,pts.map(pt=>point(pt,k)));
  const dot=(mat,k,u,v,r)=>p.disk(mat,x+dir*s*u,y+s*v,k,r*s,12);
  // Forked tail and two different faces of a folded wing.
  cut(ice,5,[-73,-31],[-227,-80],[-119,23]);
  cut(jade,6,[-81,-45],[-215,-157],[-139,-21]);
  cut(deep,7,[-119,22],[-182,204],[-4,34]);
  cut(white,8,[-142,-29],[42,68],[138,53],[62,-45],[-18,-77]);
  cut(jade,9,[-140,-30],[49,18],[-26,218],[-101,132]);
  cut(ice,10,[-125,-10],[-85,134],[-26,218],[-57,70]);
  cut(blue,11,[-135,-26],[-8,61],[39,12]);
  cut(gold,10,[-104,-41],[3,-34],[76,-21],[-17,-74]);
  cut(clay,9,[75,110],[132,167],[118,98]);
  cut(gold,10,[134,94],[223,64],[127,46]);
  dot(jade,11,97,73,61);
  dot(white,12,113,83,23);
  dot(night,13,119,84,14);
  cut(red,13,[23,51],[45,68],[102,11],[83,-9]);
  cut(red,13,[78,10],[184,-38],[123,-63],[81,-6]);
  cut(white,14,[48,52],[56,58],[68,45],[61,38]);
  cut(white,14,[62,34],[69,41],[81,29],[75,20]);
  cut(gold,12,[187,58],[189,6],[199,6],[198,60]);
  dot(red,13,194,-8,24);
  dot(white,14,201,0,7);
}

function eye(p,x,y,s){
  for(const k of [-1,1]){
    p.brace(ice,x-119*s,y,x,y+53*s*k,12*s,3);
    p.brace(ice,x,y+53*s*k,x+119*s,y,12*s,3);
  }
  p.disk(blue,x,y,4,45*s,12);
  p.disk(jade,x,y,5,32*s,12);
  p.rect(night,x,y,6,14*s,47*s);
  p.brace(red,x-55*s,y-68*s,x+55*s,y+68*s,16*s,7);
}

function fruit(p,x,y,s){
  const cut=(mat,k,...pts)=>p.patch(mat,pts.map(([u,v])=>[x+s*u,y+s*v,k]));
  cut(clay,5,[-31,79],[0,143],[31,79]);
  for(const k of [-1,1])cut(clay,5,[k*45,57],[k*59,128],[0,75]);
  p.disk(wine,x,y,6,99*s,16);
  p.disk(red,x,y+8*s,7,94*s,16);
  cut(clay,8,[-92,29],[-63,75],[-23,95],[-56,39],[-67,-24]);
  for(const v of [-1,0,1])for(const u of (v?[-1,1]:[-2,0,2])){
    const a=u*22,b=9+v*36;
    cut(v?white:gold,9,[a,b+17],[a-13,b],[a,b-16],[a+13,b]);
  }
  for(const k of [-1,1])cut(jade,5,[k*80,43],[k*155,94],[k*136,47],[k*84,11]);
}

function relief(p){
  p.rect(blue,0,13,1,856,1478);
  p.disk(gold,-55,134,2,329,36);
  p.disk(clay,-55,134,3,305,36);
  for(const k of [-1,1]){
    p.rect(gold,k*410,0,2,7,1450);
    p.rect(gold,0,k*718,2,816,8);
    for(const u of [-1,1])star(p,k*369,660*u,24,3);
  }
  eye(p,0,587,1.38);
  for(const k of [-1,1]){
    p.brace(jade,k*195,584,k*278,584,9,3);
    star(p,k*309,584,17,4);
  }
  flight(p,-6,72,1.61,1);
  // A seed lands in the gap between two terraced roofs.
  for(const k of [-1,1]){
    p.patch(deep,[[k*398,-352,3],[k*249,-237,3],[k*83,-352,3]]);
    p.rect(night,k*275,-457,3,240,181);
    for(let j=-1;j<=1;j++)p.rect(j?ice:gold,k*275+j*64,-426,4,27,65);
    p.brace(gold,k*398,-568,k*148,-568,14,4);
  }
  fruit(p,0,-483,1.02);
  for(let j=-3;j<=3;j++)star(p,j*82,-656,j===0?23:13,4);
}

function badge(p,shelf,dir){
  p.rect(blue,0,0,1,507,789);
  p.disk(gold,0,117,2,193,24);
  if(shelf)fruit(p,0,98,1.37);
  else flight(p,-dir*3,103,.96,dir);
  for(const k of [-1,1])p.brace(ice,-dir*90,-218+68*k,dir*61,-218,23,6);
  for(let i=-2;i<=2;i++)star(p,i*72,-321,i===0?20:11,5);
}

function column(p,shelf){
  for(const k of [-1,1]){
    p.rect(gold,k*146,0,1,7,1500);
    star(p,k*111,709,19,2);
    star(p,k*111,-709,19,2);
  }
  eye(p,0,556,.92);
  p.disk(gold,0,259,2,121,20);
  flight(p,0,242,.56,shelf?-1:1);
  for(let i=0;i<3;i++)p.disk(i===1?gold:red,0,78-i*67,5,14,8);
  fruit(p,0,-303,.82);
  for(const y of [-564,-648]){
    for(const k of [-1,1])p.brace(ice,k*83,y+50,0,y,16,4);
  }
}

// These are the two short masonry runs adjoining the open gates. The
// shelf's original recess, vessels and supporting struts are independent.
export function stampWall(m,b,shelf){
  const {x,z,w,h,d}=b;
  const start=m.faces.length;
  box(m,"districtRose",x,h/2,z,w,h,d);
  // Keep the top, bottom and far end. Assemble the other three faces below.
  const farEnd=m.faces[start+(shelf?1:3)];
  m.faces.splice(start,4,farEnd);
  const span=1000*(shelf?d:w),thickness=1000*(shelf?w:d);
  for(const side of [-1,1]){
    const dir=shelf?side:-side;
    const at=(u,v,r)=>shelf?[x+side*(w/2+r*.001),v*.001,z+side*u*.001]:
                              [x-side*u*.001,v*.001,z+side*(d/2+r*.001)];
    const tiles=[[dir*(512-span/2),840,580,856,p=>badge(p,shelf,-dir)]];
    if(!shelf)tiles.push([dir*(1320-span/2),1220,935,1620,relief]);
    inlay(m,span,h*1000,at,tiles);
  }
  const end=(u,v,r)=>shelf?[x+.001*u,.001*v,z-d/2-.001*r]:
                             [x-w/2-.001*r,.001*v,z-.001*u];
  // A matching gate post starts 4.5 mm behind the jamb. Keep this print
  // entirely in front of it while preserving the original corner plane.
  inlay(m,thickness,h*1000,end,[[0,1250,thickness-42,1640,p=>column(p,shelf)]],3.6);
}
