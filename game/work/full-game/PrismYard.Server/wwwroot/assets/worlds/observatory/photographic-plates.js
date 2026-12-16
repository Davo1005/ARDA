import {box,face,mesh} from "../../depot/geometry.js";

const palette={
  plateIron:"#405661",plateRim:"#83989d",plateChamfer:"#b5c3bf",plateDark:"#273941",
  plateLeather:"#4e504b",plateNickel:"#d5d6c6",plateBrass:"#c6a26b",plateRule:"#e8c38a",
  plateGlass:"#1d3243",plateHalation:"#6b8190",plateFaint:"#c6d3d5",plateSilver:"#ffefcf",
  plateCard:"#e2d4b2",plateLegend:"#344950",plateOxblood:"#a15e4e"
};
export const photographicPlateMaterials=Object.freeze(Object.fromEntries(
  Object.entries(palette).map(([key,color])=>[key,Object.freeze({color})])
));
const opticalY=1.55,leftX=-7.27,rightX=-5.23;
const guideStars=[
  [-.75,.67,.021],[-.36,.82,.013],[-.15,.38,.028],[.27,.66,.017],[.74,.77,.025],
  [-.83,.14,.032],[-.48,.22,.016],[-.30,-.14,.025],[.12,.25,.015],[.74,.14,.022],
  [-.76,-.58,.018],[-.40,-.70,.029],[.00,-.47,.016],[.38,-.62,.023],[.81,-.38,.013]
];
const targetPositions=[[.27,-.03],[.52,-.15]];
const tau=2*Math.PI;

function disc(m,mat,x,y,z,r,sides=16){
  face(m,mat,Array.from({length:sides},(_,i)=>[x+r*Math.cos(-i*tau/sides),y+r*Math.sin(-i*tau/sides),z]));
}
function mark(m,cx,u,v,r){
  const x=cx+u*.71,y=opticalY+v*.71;
  // A faint outer photographic halo and a brighter emulsion core share a single optical centre.
  disc(m,"plateHalation",x,y,6.037,r*1.36);
  disc(m,r<.019?"plateFaint":"plateSilver",x,y,6.035,r);
}
function rect(m,mat,x,y,z,w,h){
  face(m,mat,[[x-w/2,y-h/2,z],[x-w/2,y+h/2,z],[x+w/2,y+h/2,z],[x+w/2,y-h/2,z]]);
}
function screw(m,x,y,z,r){
  disc(m,"plateDark",x,y,z,r*1.12,10);
  disc(m,"plateNickel",x,y,z-.0015,r,10);
  const u=r*.65,v=r*.32,d=r*.10;
  face(m,"plateIron",[[x-u,y-v+d,z-.0026],[x+u,y+v+d,z-.0026],[x+u,y+v-d,z-.0026],[x-u,y-v-d,z-.0026]]);
}

// The die-cast edge and recessed glass gasket have bevels all around their clipped corners.
function bezel(m,cx){
  const outline=(half,cut,z)=>[
    [-half+cut,-half],[-half,-half+cut],[-half,half-cut],[-half+cut,half],
    [half-cut,half],[half,half-cut],[half,-half+cut],[half-cut,-half]
  ].map(([u,v])=>[cx+u,opticalY+v,z]);
  const sections=[
    [.880,.064,6.250],[.880,.064,6.099],[.857,.054,6.071],[.790,.033,6.071],
    [.766,.021,6.033],[.752,.021,6.033],[.738,.013,6.045]
  ];
  const bands=sections.map(([w,c,z])=>outline(w,c,z));
  const mats=["plateIron","plateChamfer","plateRim","plateIron","plateNickel","plateDark"];
  for(let i=1;i<bands.length;i++){
    const a=bands[i-1],b=bands[i];
    for(let j=0;j<a.length;j++){
      const k=(j+1)%a.length;
      face(m,mats[i-1],[a[j],a[k],b[k],b[j]]);
    }
  }
  face(m,"plateIron",[...bands[0]].reverse());face(m,"plateGlass",bands.at(-1));
  for(const s of [-1,1])for(const t of [-1,1])screw(m,cx+s*.820,opticalY+t*.808,6.068,.020);
}

function registration(m,cx){
  for(const s of [-1,1])for(const t of [-1,1]){
    const u=cx+s*.667,v=opticalY+t*.667;
    rect(m,"plateRule",u-s*.042,v,6.038,.096,.010);
    rect(m,"plateRule",u,v-t*.042,6.038,.010,.096);
  }
  // The same four edge indices and two graduated metal rules register both plate holders.
  for(const sign of [-1,1]){
    rect(m,"plateNickel",cx+sign*.718,opticalY,6.038,.033,.009);
    rect(m,"plateNickel",cx,opticalY+sign*.718,6.038,.009,.033);
  }
  for(let i=-12;i<=12;i++){
    const major=i%4===0,len=major?.046:.019;
    rect(m,"plateDark",cx+i*.054,opticalY+.796+len/2,6.069,.006,len);
    rect(m,"plateDark",cx-.796-len/2,opticalY+i*.054,6.069,len,.006);
  }
}
const letters={
  B:["110","101","110","101","110"],E:["111","100","110","100","111"],F:["111","100","110","100","100"],
  I:["111","010","010","010","111"],K:["101","101","110","101","101"],L:["100","100","100","100","111"],
  N:["1001","1101","1011","1001","1001"],R:["110","101","110","101","101"]
};
function ink(m,text,x,y,z,pitch){
  const forms=[...text].map(c=>letters[c]);
  let u=x-(forms.reduce((n,g)=>n+g[0].length+1,0)-1)*pitch/2;
  for(const glyph of forms){
    glyph.forEach((row,i)=>{
      for(const run of row.matchAll(/1+/g)){
        const width=run[0].length*pitch;
        rect(m,"plateLegend",u+run.index*pitch+width/2,y+(2-i)*pitch,z,width,pitch);
      }
    });
    u+=(glyph[0].length+1)*pitch;
  }
}
function legend(m,cx,comparator){
  for(const s of [-1,1])box(m,"plateIron",cx+s*.473,.650,6.112,.048,.151,.178);
  box(m,"plateBrass",cx,.552,6.068,1.227,.202,.081);
  box(m,"plateCard",cx,.552,6.018,1.185,.164,.025);
  const z=6.003;
  for(const s of [-1,1])screw(m,cx+s*.550,.552,z,.014);
  ink(m,comparator?"BLINK":"REF",cx-.150,.552,z,.019);
  rect(m,"plateBrass",cx+.126,.552,z,.008,.111);
  function tally(u,count){
    for(let i=0;i<count;i++)rect(m,"plateLegend",cx+u+(i-(count-1)/2)*.047,.552,z,.020,.094);
  }
  if(comparator){
    tally(.228,1);tally(.426,2);
    face(m,"plateLegend",[[cx+.291,.505,z],[cx+.331,.599,z],[cx+.341,.599,z],[cx+.301,.505,z]]);
  }else tally(.324,2);
}
function holders(m){
  for(const [i,cx] of [leftX,rightX].entries()){
    bezel(m,cx);registration(m,cx);legend(m,cx,i===0);
    for(const side of [-1,1]){
      // Insulating clips and their slotted thumb screws sit outside the image aperture.
      box(m,"plateIron",cx+side*.842,opticalY,6.060,.072,.216,.054);
      box(m,"plateLeather",cx+side*.842,opticalY,6.026,.051,.172,.019);
      screw(m,cx+side*.842,opticalY+.035,6.014,.019);
      for(const v of [-.061,-.039,-.017])rect(m,"plateNickel",cx+side*.842,opticalY+v,6.015,.033,.004);
    }
    for(const [u,v,r] of guideStars)mark(m,cx,u,v,r);
  }
}
function buildVariants(){
  const first=mesh("observatory-photographic-plates");
  holders(first);
  mark(first,rightX,...targetPositions[1],.026);
  const movingStart=first.vertices.length;
  mark(first,leftX,...targetPositions[0],.026);
  first.faces.forEach(f=>{Object.freeze(f.indices);Object.freeze(f);});
  first.vertices.forEach(Object.freeze);
  Object.freeze(first.faces);Object.freeze(first.vertices);Object.freeze(first);
  const dx=(targetPositions[1][0]-targetPositions[0][0])*.71,dy=(targetPositions[1][1]-targetPositions[0][1])*.71;
  // All fixed points and all faces are reference-identical across exposures.
  const switched=first.vertices.map((p,i)=>i<movingStart?p:Object.freeze([p[0]+dx,p[1]+dy,p[2]]));
  return Object.freeze([first,Object.freeze({...first,vertices:Object.freeze(switched)})]);
}
const variants=buildVariants();
export function buildPhotographicPlates(exposure=1){
  if(exposure!==1 && exposure!==2)throw new RangeError("Photographic exposure must be 1 or 2.");
  return variants[exposure-1];
}

