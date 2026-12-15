import {furnishRehearsal} from "./rehearsal-details.js";
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import map from "../../maps/rio-de-janeiro.json" with {type:"json"};

const originX=-22.4, originZ=-1.45;
const tone = key => "bairro-"+key;
const block=(m,colour,x,y,z,w,h,d)=>box(m,tone(colour),x,y,z,w,h,d);
const panel=(m,colour,pts)=>face(m,tone(colour),pts);
const rod=(m,colour,a,b,width,depth=width)=>strut(m,tone(colour),a,b,width,depth);
const tau=2*Math.PI;

function paving(m) {
  // The dry terra-cotta is almost level with the public lane.
  block(m,"grout",0,.008,0,6,.016,8);
  const colours=["clay","red","roofLight","clay","roof","red","clay"];
  for (let row=0;row<12;row++) {
    for(let col=0;col<8;col++) {
      const x=-3+(col+.5)*.75, z=-4+(row+.5)*2/3;
      block(m,colours[(row*row+col*3)%colours.length],x,.019,z,.738,.008,.650);
    }
  }
  // Thin lozenges in the ecru threshold are visible from the south crossing.
  for(const z of [-4.18,-3.9,-3.62]) {
    block(m,"cream",0,.027,z,2.06,.018,.275);
    for(let i=-2;i<=2;i++){
      const x=i*.40;
      panel(m,"tile",[[x-.16,.039,z],[x,.039,z+.095],[x+.16,.039,z],[x,.039,z-.095]]);
    }
  }
}

function paintedWall(m,b) {
  const x=b.x-originX,z=b.z-originZ;
  if(b.id==="choro-back") {
    block(m,"green",x,b.h/2,z,b.w,b.h,b.d);
    block(m,"bottle",x,1.44,z-.078,5.32,2.25,.042);
    for(let i=0;i<15;i++)block(m,"verdigris",-2.58+i*.368,1.44,z-.104,.019,2.25,.019);
    for(const y of [.32,1.05,2.56])block(m,"oakDark",x,y,z-.10,5.42,.09,.075);
  } else if(b.id==="choro-east") {
    block(m,"green",x,b.h/2,z,b.w,b.h,b.d);
    block(m,"tileLight",x-.075,.46,0,.042,.83,b.d);
    for (const position of [-2.3,.1,2.5]){
      block(m,"oakDark",x-.088,1.99,position,.065,1.21,1.52);
      for(let i=0;i<9;i++)
        block(m,i%3?"green":"sage",x-.13,1.49+i*.119,position,.072,.073,1.43);
    }
  } else {
    const front=b.id.startsWith("choro-front");
    const span=front?b.w:b.d, count=Math.ceil(span/.39);
    const strip=(colour,h,y,along,offset,size,depth)=>{
      block(m,colour,x+(front?along:offset),y,z+(front?offset:along),
        front?size:depth,h,front?depth:size);
    };
    strip("green",.73,.365,0,0,span,.16);
    // Open rectangular cobogó bays throw a pattern and admit views into the court.
    for(const y of [.78,1.16,1.54,1.92,2.30])strip("clay",.09,y,0,0,span,.24);
    for(let i=0;i<=count;i++) {
      const along=-span/2+i*span/count;
      strip("roofLight",1.51,1.54,along,0,.082,.23);
    }
    strip("green",b.h-2.35,(b.h+2.35)/2,0,0,span,.17);
    strip("tile",.09,.72,0,-.015,span,.225);
  }
}

function canopy(m) {
  // A gap between two shallow green canvas roofs lights the middle of the court.
  for(const x of [-2.92,2.92])for(const z of [-3.93,3.9])
    block(m,"oakDark",x,1.70,z,.17,3.4,.19);
  for(const z of [-3.94,-1.93,.17,2.27,3.91]) {
    block(m,"oakDark",0,3.24,z,6.30,.13,.13);
    for(const side of [-1,1])rod(m,"timber",[side*2.92,2.71,z],[side*2.29,3.24,z],.09);
  }
  for(const [left,right] of [[-3.18,-.63],[.71,3.18]]) {
    for(let i=0;i<8;i++){
      const a=left+(right-left)*i/8,b=left+(right-left)*(i+1)/8;
      const roofY=x=>3.46+.075*(3.18-Math.abs(x));
      const sail=[[a,roofY(a),-4.40],[a,roofY(a),4.15],[b,roofY(b),4.15],[b,roofY(b),-4.40]];
      panel(m,i%4===0?"sunTile":"tile",sail);
      panel(m,i%4===0?"sage":"tileLight",[...sail].reverse());
      block(m,i%4===0?"sunTile":"tile",(a+b)/2,roofY((a+b)/2)-.085,-4.405,b-a,.17,.033);
    }
  }
  // Backlit triangular fan over the street entrance, picked out in brass.
  block(m,"bottle",0,2.94,-3.94,2.24,.53,.17);
  for(let i=-2;i<=2;i++)rod(m,"brass",[0,2.72,-4.042],[i*.39,3.14,-4.042],.032);
  // Sparse blue and cream bands follow the heads of the two openings.
  block(m,"cream",0,2.64,-3.94,2.24,.11,.24);
  block(m,"cream",-2.94,2.79,1.30,.24,.11,1.94);
  for(let i=0;i<5;i++)block(m,"tileLight",-2.94,2.99,.58+i*.36,.22,.28,.25);
}

function roundFace(m,colour,x,y,z,rx,ry,n=20) {
  const points=Array.from({length:n},(_,i)=>[x+rx*Math.cos(-tau*i/n),y+ry*Math.sin(-tau*i/n),z]);
  panel(m,colour,points);
}

function strings(m,x,base,z,scale,style) {
  const outline=style==="bandolim" ? [[.00,.07],[.035,.15],[.13,.205],[.24,.215],[.335,.18],[.44,.11],[.54,.045]]
    : [[0,.07],[.035,.145],[.105,.202],[.207,.215],[.30,.185],[.365,.128],[.415,.122],[.48,.164],[.556,.161],[.611,.116],[.65,.052]];
  const bodyHeight=outline.at(-1)[0], neckTop=bodyHeight+.43;
  const timber=style==="cavaquinho"?"clay":style==="bandolim"?"oakWear":"sunOak";
  const p=(a,b,c)=>[x+a*scale,base+b*scale,z+c*scale];
  for(let i=1;i<outline.length;i++){
    const [lo,r0]=outline[i-1],[hi,r1]=outline[i];
    panel(m,timber,[p(-r0,lo,-.103),p(-r1,hi,-.103),p(r1,hi,-.103),p(r0,lo,-.103)]);
    for(const side of [-1,1]){
      const a=p(side*r0,lo,-.103),b=p(side*r1,hi,-.103);
      rod(m,"cream",a,b,.010*scale);
      const sideFace=[a,b,p(side*r1,hi,.008),p(side*r0,lo,.008)];
      panel(m,"oakDark",side===1?sideFace:[...sideFace].reverse());
    }
  }
  roundFace(m,"cream",x,base+bodyHeight*.60*scale,z-.108*scale,.069*scale,.069*scale);
  roundFace(m,"oakDark",x,base+bodyHeight*.60*scale,z-.112*scale,.054*scale,.054*scale);
  roundFace(m,"bronze",x,base+bodyHeight*.60*scale,z-.115*scale,.044*scale,.044*scale);
  roundFace(m,"oakDark",x,base+bodyHeight*.60*scale,z-.118*scale,.039*scale,.039*scale);
  const neckY=base+scale*((bodyHeight-.1+neckTop)/2);
  block(m,"oakDark",x,neckY,z-.091*scale,.074*scale,(neckTop-bodyHeight+.1)*scale,.050*scale);
  block(m,"oakMid",x,base+(neckTop+.075)*scale,z-.086*scale,.116*scale,.153*scale,.060*scale);
  block(m,"oakDark",x,base+.177*scale,z-.111*scale,.173*scale,.034*scale,.041*scale);
  for(let f=0;f<9;f++)block(m,"bronze",x,base+(bodyHeight-.04+f*.048)*scale,z-.122*scale,.073*scale,.006*scale,.005*scale);
  for(let string=0;string<4;string++){
    const side=(string-1.5)*.015;
    rod(m,"cream",p(side,.178,-.137),p(side*.86,neckTop+.03,-.130),.003*scale);
  }
  for(const side of [-1,1])for(let i=0;i<2;i++)
    block(m,"brass",x+side*.065*scale,base+(neckTop+.035+.082*i)*scale,z-.087*scale,.037*scale,.029*scale,.025*scale);
}

function stool(m,x,z,r,y){
  for(const [dx,dz] of [[-.66,-.54],[.66,-.54],[0,.74]])
    rod(m,"oakDark",[x+dx*r,.035,z+dz*r],[x+.76*dx*r,y-.055,z+.76*dz*r],.060);
  const rim=i=>[x+r*Math.cos(tau*i/14),y,z+r*Math.sin(tau*i/14)];
  for(let i=0;i<14;i++) {
    const a=rim(i),b=rim(i+1);
    panel(m,"oakMid",[a,b,[b[0],y-.069,b[2]],[a[0],y-.069,a[2]]]);
  }
  panel(m,"oakWear",Array.from({length:14},(_,i)=>rim(13-i)));
}

function musiciansCorner(m) {
  for(const x of [-1.77,1.77])for(const z of [3.13,3.65])
    block(m,"oakDark",x,.406,z,.12,.78,.12);
  block(m,"oakMid",0,.796,3.40,3.80,.088,.66);
  block(m,"sunOak",0,.76,3.061,3.73,.05,.026);
  // The full-bodied violão, little cavaquinho and teardrop bandolim hang above the bench.
  for (const [x,base,scale,style] of [[-1.29,1.00,1.31,"violao"],[.00,1.22,.95,"cavaquinho"],[1.27,1.23,1.19,"bandolim"]]){
    block(m,"bronze",x,base+.95*scale,3.69,.16,.063,.22);
    strings(m,x,base,3.57,scale,style);
  }
  // One open songbook and a closed binding share the working bench.
  block(m,"red",-1.29,.875,3.39,.63,.066,.42);
  block(m,"cream",-1.29,.913,3.39,.59,.020,.39);
  block(m,"tileLight",-.63,.863,3.37,.24,.045,.31);
  for(const sign of [-1,1]){
    const fold=-.02,edgeX=fold+sign*.27;
    const leaf=[[fold,.858,3.17],[fold,.858,3.58],[edgeX,.91,3.58],[edgeX,.91,3.17]];
    panel(m,"white",sign>0?leaf:[...leaf].reverse());
    for(let row=0;row<4;row++) {
      const z=3.25+row*.063;
      rod(m,"copper",[fold+sign*.037,.868,z],[fold+sign*.228,.905,z],.006);
    }
  }
  stool(m,.73,1.35,.31,.50);
  stool(m,1.91,1.72,.25,.52);
  const x=.73,z=1.35,y=.51, radius=.265;
  const edge=(i,h)=>[x+radius*Math.cos(tau*i/20),y+h,z+radius*Math.sin(tau*i/20)];
  for(let i=0;i<20;i++){
    const a=edge(i,0),b=edge(i+1,0),c=edge(i+1,.127),d=edge(i,.127);
    panel(m,"red",[a,d,c,b]);
    rod(m,"bronze",d,c,.013);
    if(i%4===0) {
      block(m,"steel",d[0],y+.068,d[2],.085,.05,.055);
      for(const height of [.055,.082])block(m,"brass",d[0],y+height,d[2],.072,.008,.063);
    }
  }
  panel(m,"cream",Array.from({length:20},(_,i)=>edge(19-i,.129)));
  const cx=1.90,cz=-.37;
  for(const dx of [-.205,.205])for(const dz of [-.20,.20])
    block(m,"sage",cx+dx,.25,cz+dz,.056,.48,.056);
  block(m,"oakMid",cx,.49,cz,.52,.073,.5);
  for(const dx of [-.195,.195])block(m,"sage",cx+dx,.716,cz+.236,.058,.45,.06);
  for(const y of [.78,.92])block(m,"green",cx,y,cz+.24,.44,.076,.064);
}

// Shadows follow the courtyard’s open central roof and slatted clay fronts.
function shade(m){
  const patch=(x,z,dx,dz,colour)=>panel(m,colour,[[x,.026,z],[x+dx,.026,z+.14],
    [x+dx+.23,.026,z+dz+.14],[x+.23,.026,z+dz]]);
  for(let i=0;i<7;i++)patch(-2.68+i*.73,-3.73,.16,.34,"roof");
  for(let i=0;i<4;i++)patch(-.50,-3.28+i*1.64,.84,.96,"roofLight");
}

export function withChoroCourtyard(scene) {
  const courtyard=mesh("rio-patio-do-choro");
  paving(courtyard);
  for(const b of map.blocks.filter(b=>b.id.startsWith("choro-")&&b.kind==="wall"))paintedWall(courtyard,b);
  canopy(courtyard);
  musiciansCorner(courtyard);
  shade(courtyard);
  return furnishRehearsal({...scene,meshes:[...scene.meshes,courtyard],
    instances:[...scene.instances,instance(courtyard.id,originX,0,originZ)],
    explorePlace:{name:"Pátio do Choro",x:-25.6,z:-12.5,yaw:.33}},map);
}
