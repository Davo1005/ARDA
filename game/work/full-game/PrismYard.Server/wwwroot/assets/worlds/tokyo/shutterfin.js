import {box,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="postShadow", sea="postBlue", gold="postGold", paper="postIvory",
  brass="wagasaBamboo", cedar="wagasaWood", rust="wagasaRim", coral="wagasaFlame",
  red="wagasaPaper", ice="postClear", teal="kasaTile", black="wagasaIron";

// Coordinates on the two lacquer prints are millimetres from the centre,
// as seen from the dining room or the cook's side of the counter.
function print(m,b,side){
  const p=panel(m,([x,y,d])=>[b.x-side*x*.001,1.365+y*.001,b.z-.31+side*(.039+d*.0003)],side);
  p.paint=(mat,d,...pts)=>p.patch(mat,pts.map(([x,y])=>[x,y,d]));
  return p;
}

function wake(p,x,y,r){
  for(let j=0;j<3;j++){
    const at=i=>[x+Math.sin(i*.32)*(r-17*j),y+Math.cos(i*.32)*(r-17*j)];
    for(let i=-4;i<4;i++){
      p.brace(j===0?brass:teal,...at(i),...at(i+1),j===0?7:10,2);
    }
  }
}

function letter(p,x,y){
  const q=(c,d,...points)=>p.paint(c,d,...points.map(([u,v])=>[x+u,y+v]));
  p.rect(ink,x,y,11,266,174);
  p.rect(brass,x,y,12,246,155);
  q(paper,13,[-122,-77],[0,17],[122,-77]);
  q(ink,14,[-123,77],[123,77],[0,-18]);
  q(paper,15,[-112,77],[112,77],[0,-5]);
  for(const [colour,r,d] of [[rust,44,16],[gold,35,17]])p.disk(colour,x,y-10,d,r,14);
  for(const k of [-1,1])p.brace(rust,x,y-21,x+17*k,y-6,10,18);
}

function parasol(p,x){
  p.brace(brass,x,-116,x,195,18,3);
  p.brace(gold,x,-113,x+25,-136,16,4);
  p.brace(gold,x+25,-136,x+51,-108,15,4);
  const tip=[x,163], hem=[[-271,-6],[-206,22],[-103,-4],[0,24],[103,-4],[206,22],[271,-6]];
  for(let i=1;i<hem.length;i++){
    const points=hem.slice(i-1,i+1).map(([u,v])=>[x+u,14+v]);
    p.paint(i===5?teal:i%2?coral:red,5,tip,...points);
    p.brace(rust,...tip,...points[1],8,6);
    p.brace(brass,...points[0],...points[1],7,7);
  }
  for(const s of [-1,1]){
    p.paint(red,5,tip,[x+155*s,124],[x+271*s,8]);
    p.brace(rust,...tip,x+271*s,8,7,6);
  }
  for(let n=0;n<4;n++)p.brace(paper,x+61+22*n,115-n*20,x+73+22*n,106-n*20,6,8);
  p.disk(gold,x,175,9,13,10);
}

// Red and white courier carp. The dorsal fin and tail break the ring of sunlight.
function carp(p,x){
  const q=(c,d,...points)=>p.paint(c,d,...points.map(([u,v])=>[x+u,v]));
  p.disk(rust,x+20,21,3,193,36);
  p.disk(coral,x+20,27,4,177,36);
  for(const sign of [-1,1]){
    p.rect(gold,x+sign*365,67,4,109,8);
    p.rect(brass,x+sign*335,49,4,81,6);
  }
  q(ink,5,[-169,78],[69,198],[41,103]);
  q(brass,6,[-110,99],[50,180],[16,101]);
  q(paper,5,[280,-13],[468,169],[426,23],[337,-46]);
  q(brass,5,[298,1],[380,-38],[451,-183],[332,-102]);
  q(red,6,[343,26],[442,128],[411,31]);
  q(coral,6,[354,-51],[420,-140],[370,-75]);
  q(paper,7,[-391,-7],[-298,74],[-147,112],[15,111],[188,70],[344,-18],
    [-38,-91],[-208,-106],[-332,-67]);
  q(red,8,[-292,70],[-144,107],[-99,36],[-167,-33],[-252,7]);
  q(coral,8,[37,104],[167,68],[227,28],[103,-9],[31,44]);
  q(red,8,[228,43],[318,-10],[227,-26],[189,2]);
  q(brass,9,[-159,-31],[-33,-47],[73,-167],[-78,-118]);
  q(coral,10,[-101,-50],[-37,-72],[36,-143],[-62,-102]);
  p.disk(ink,x-286,6,10,26,14);
  p.disk(gold,x-293,9,11,13,10);
  for(let j=0;j<4;j++){
    const u=x-79+48*j;
    p.brace(rust,u,25,u+19,3,6,10);
    p.brace(rust,u+19,3,u,-16,6,10);
  }
  p.brace(ink,x-372,-16,x-325,-21,8,10);
  p.brace(gold,x-385,-21,x-424,-62,6,10);
  p.brace(gold,x-424,-62,x-476,-54,6,10);
}

function scanner(p,x){
  for(const s of [-1,1]){
    p.paint(black,4,[x-328,0],[x-111,s*139],[x+111,s*139],[x+328,0]);
    p.brace(ice,x-328,0,x-111,s*139,11,6);
    p.brace(ice,x+328,0,x+111,s*139,11,6);
    for(let j=0;j<4;j++)p.rect(j===0?ice:teal,x+s*(366+j*32),0,6,11,99-j*19);
    p.rect(ice,x,139*s,6,222,11);
  }
  p.disk(ink,x,0,7,133,24);
  p.disk(ice,x,0,8,89,20);
  p.disk(sea,x,0,9,65,20);
  p.rect(ice,x,0,10,24,81);
}

function dining(p){
  for(const u of [-2470,-1720,-790,790,1720,2470])wake(p,u,-183,137);
  // The patron faces south, so the side passage is to the left.
  for(const x of [-2365,-1290]){
    p.rect(gold,x,51,4,216,44);
    p.rect(gold,x+93,-8,4,44,159);
    p.paint(gold,5,[x-88,-44],[x-210,51],[x-88,146]);
    p.paint(ink,6,[x-132,32],[x-159,51],[x-132,70]);
  }
  parasol(p,-1800);
  parasol(p,-880);
  carp(p,108);
  letter(p,-435,12);
  scanner(p,2060);
  for(let j=0;j<4;j++)p.rect(j===2?coral:ice,1250-j*92,24-j*30,4,280-j*43,10);
  for(const s of [-1,1])p.brace(coral,760,0,835,119*s,19,8);
}

function kitchen(p){
  scanner(p,0);
  for(const s of [-1,1]){
    for(const u of [740,1460,2490])wake(p,u*s,-183,138);
    for(let j=0;j<3;j++)p.rect(ice,s*(684+j*87),54-j*54,3,309+j*65,10);
    p.brace(coral,1210*s,-110,1110*s,110,23,6);
    p.brace(coral,1290*s,-110,1190*s,110,23,6);
    parasol(p,1860*s);
    letter(p,2350*s,4);
  }
}

export function serviceRail(counter){
  const m=mesh("shutterfin-counter");
  m.decoration=true;
  // Fit the solid shutter behind the bowls and chopstick pot. The brass
  // uprights end inside the existing counter footprint, clear of the aisle.
  // Leave the eastern end open to oblique views past the post.
  const gap=.31,w=counter.w-gap,x=counter.x-gap/2,z=counter.z-.31;
  box(m,cedar,x,1.36,z,w-.04,.612,.066);
  for(const s of [-1,1]){
    box(m,ink,x,1.365,z+s*.035,w-.10,.502,.008);
    const p=print(m,counter,s);
    const centre=s*gap*500;
    p.rect(sea,centre,0,1,w*1000-180,448);
    for(const j of [-1,1]){
      p.rect(brass,centre,232*j,2,w*1000-170,9);
      p.rect(gold,centre,210*j,2,w*1000-276,4);
      for(let k=0;k<6;k++)p.disk(brass,centre+j*(2310+k*74),171,3,k%2?7:10,6);
    }
    if(s===1)dining(p);else kitchen(p);
  }
  for(const k of [-1,1]){
    box(m,rust,x,1.365+k*.281,z,w,.049,.102);
    box(m,brass,x,1.365+k*.268,z,w,.009,.106);
    box(m,black,x+k*(w/2-.052),1.36,z,.104,.612,.134);
    box(m,brass,x+k*(w/2-.052),1.647,z,.102,.052,.142);
    for(const u of [537,1100,1530,2810]){
      box(m,cedar,x+k*u*.001,1.077,z,.039,.046,.157);
    }
  }
  box(m,cedar,x,1.686,z,w,.038,.101);
  box(m,brass,x,1.707,z,w,.016,.11);
  return m;
}
